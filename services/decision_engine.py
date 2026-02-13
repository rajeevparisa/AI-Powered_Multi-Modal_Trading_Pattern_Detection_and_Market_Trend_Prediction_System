from typing import Dict, Any, List, Optional
import pandas as pd


def decision_engine(
    yolo: List[Dict[str, Any]],
    structure: Dict[str, Any],
    prediction: Dict[str, Any],
    df: Optional[pd.DataFrame] = None
) -> Dict[str, Any]:
    """
    Professional Decision Engine - Phase 6.5
    
    Final decision = Structure Bias × Pattern Confirmation × Model Probability × Risk Filters
    
    Args:
        yolo: List of YOLO pattern detections
        structure: Market structure analysis results (includes dataframe)
        prediction: Transformer model prediction with probabilities
        df: Optional dataframe (if not in structure)
    
    Returns:
        Decision with signal, confidence, and detailed reasoning
    """
    reasons = []
    filter_violations = []
    
    # Require dataframe to be provided
    if df is None or len(df) == 0:
        return {
            "decision": "WAIT",
            "confidence": 0.0,
            "reasons": ["No price data available"]
        }
    
    current_price = float(df['close'].iloc[-1])
    current_high = float(df['high'].iloc[-1])
    current_low = float(df['low'].iloc[-1])
    
    # =============================
    # 1️⃣ MARKET FILTERS (WARNINGS, NOT HARD BLOCKERS)
    # =============================
    
    # Filter 1: Active Order Block near price
    order_blocks = structure.get("order_blocks", [])
    active_ob_near_price = False
    price_tolerance_pct = 0.05  # Increased to 5% tolerance for more flexibility
    
    for ob in order_blocks:
        if not isinstance(ob, dict):
            continue
        ob_high = max(ob.get("high", 0), ob.get("open", 0), ob.get("close", 0))
        ob_low = min(ob.get("low", 0), ob.get("open", 0), ob.get("close", 0))
        
        # Check if current price is near this OB
        if ob_low <= current_price * (1 + price_tolerance_pct) and \
           ob_high >= current_price * (1 - price_tolerance_pct):
            active_ob_near_price = True
            break
    
    if not active_ob_near_price:
        filter_violations.append("No active order block near current price (within 5%)")
    
    # Filter 2: Recent liquidity sweep
    liquidity_sweeps = structure.get("liquidity_sweeps", {})
    high_swept = liquidity_sweeps.get("high_swept", False)
    low_swept = liquidity_sweeps.get("low_swept", False)
    
    if not high_swept and not low_swept:
        filter_violations.append("No recent liquidity sweep detected")
    
    # Filter 3: Price inside FVG against bias (checked later with bias)
    # Filter 4: Low volatility / choppy market
    volatility = structure.get("volatility", {})
    is_choppy = volatility.get("is_choppy", True)
    
    if is_choppy:
        filter_violations.append("Market is choppy (low volatility)")
    
    # Note: Filters are now warnings, not hard blockers
    # We'll proceed with prediction-based decision but note the warnings
    
    # =============================
    # 2️⃣ DIRECTIONAL BIAS (STRUCTURE-BASED)
    # =============================
    
    bias = None  # "bullish", "bearish", or None
    
    # Bullish Bias conditions
    bullish_signals = 0
    if low_swept:
        bullish_signals += 1
        reasons.append("Liquidity low swept")
    
    # Check for bullish OB below price
    bullish_ob_below = False
    for ob in order_blocks:
        if isinstance(ob, dict) and ob.get("type") == "bullish":
            ob_high = max(ob.get("high", 0), ob.get("open", 0), ob.get("close", 0))
            if ob_high < current_price:
                bullish_ob_below = True
                bullish_signals += 1
                reasons.append("Bullish order block below price")
                break
    
    # Check for bullish FVG unfilled (recent, within reasonable distance)
    fvg_list = structure.get("fvg", [])
    bullish_fvg_unfilled = False
    recent_lookback = min(50, len(df))  # Check last 50 candles for recent FVGs
    
    for fvg in fvg_list:
        if not isinstance(fvg, dict) or fvg.get("type") != "bullish":
            continue
        
        fvg_index = fvg.get("index", len(df))
        # Only consider recent FVGs
        if fvg_index < len(df) - recent_lookback:
            continue
            
        gap_top = fvg.get("gap_top", 0)
        gap_bottom = fvg.get("gap_bottom", 0)
        
        # FVG is unfilled if price hasn't filled the gap (price is above or below the gap)
        # And price is reasonably close to the gap (within 5%)
        if gap_bottom > 0:
            distance_to_gap = min(abs(current_price - gap_top), abs(current_price - gap_bottom))
            if (current_price > gap_top or current_price < gap_bottom) and \
               distance_to_gap < current_price * 0.05:
                bullish_fvg_unfilled = True
                bullish_signals += 1
                reasons.append("Bullish FVG unfilled nearby")
                break
    
    # Bearish Bias conditions
    bearish_signals = 0
    if high_swept:
        bearish_signals += 1
        reasons.append("Liquidity high swept")
    
    # Check for bearish OB above price
    bearish_ob_above = False
    for ob in order_blocks:
        if isinstance(ob, dict) and ob.get("type") == "bearish":
            ob_low = min(ob.get("low", 0), ob.get("open", 0), ob.get("close", 0))
            if ob_low > current_price:
                bearish_ob_above = True
                bearish_signals += 1
                reasons.append("Bearish order block above price")
                break
    
    # Check for bearish FVG unfilled (recent, within reasonable distance)
    bearish_fvg_unfilled = False
    
    for fvg in fvg_list:
        if not isinstance(fvg, dict) or fvg.get("type") != "bearish":
            continue
        
        fvg_index = fvg.get("index", len(df))
        # Only consider recent FVGs
        if fvg_index < len(df) - recent_lookback:
            continue
            
        gap_top = fvg.get("gap_top", 0)
        gap_bottom = fvg.get("gap_bottom", 0)
        
        # FVG is unfilled if price hasn't filled the gap (price is above or below the gap)
        # And price is reasonably close to the gap (within 5%)
        if gap_bottom > 0:
            distance_to_gap = min(abs(current_price - gap_top), abs(current_price - gap_bottom))
            if (current_price < gap_bottom or current_price > gap_top) and \
               distance_to_gap < current_price * 0.05:
                bearish_fvg_unfilled = True
                bearish_signals += 1
                reasons.append("Bearish FVG unfilled nearby")
                break
    
    # Determine bias
    if bullish_signals >= 2:
        bias = "bullish"
    elif bearish_signals >= 2:
        bias = "bearish"
    
    # Filter 3: Price inside FVG against bias
    if bias == "bullish":
        # Check if price is inside a bearish FVG (conflict)
        for fvg in fvg_list:
            if isinstance(fvg, dict) and fvg.get("type") == "bearish":
                gap_top = fvg.get("gap_top", 0)
                gap_bottom = fvg.get("gap_bottom", 0)
                if gap_bottom <= current_price <= gap_top:
                    return {
                        "decision": "WAIT",
                        "confidence": 0.3,
                        "reasons": ["Price inside bearish FVG against bullish bias"]
                    }
    
    if bias == "bearish":
        # Check if price is inside a bullish FVG (conflict)
        for fvg in fvg_list:
            if isinstance(fvg, dict) and fvg.get("type") == "bullish":
                gap_top = fvg.get("gap_top", 0)
                gap_bottom = fvg.get("gap_bottom", 0)
                if gap_bottom <= current_price <= gap_top:
                    return {
                        "decision": "WAIT",
                        "confidence": 0.3,
                        "reasons": ["Price inside bullish FVG against bearish bias"]
                    }
    
    # =============================
    # 3️⃣ MODEL CONFIRMATION
    # =============================
    
    probabilities = prediction.get("probabilities", {})
    prob_buy = probabilities.get("BUY", 0.0)
    prob_sell = probabilities.get("SELL", 0.0)
    prob_wait = probabilities.get("WAIT", 0.0)
    
    model_signal = None
    model_confidence = max(prob_buy, prob_sell, prob_wait)
    
    # Use the model's prediction directly - even if probabilities are close to uniform
    # The model's argmax choice is what matters, not just the absolute probability
    predicted_signal = prediction.get("signal", "WAIT")
    
    # If model predicts BUY or SELL, use it (even if confidence is low)
    # Only use WAIT if model explicitly predicts WAIT or if probabilities are truly uniform
    if predicted_signal == "BUY" and prob_buy > prob_wait and prob_buy > prob_sell:
        model_signal = "BUY"
        if prob_buy > 0.70:
            reasons.append(f"Strong BUY signal (probability = {prob_buy:.2f})")
        elif prob_buy > 0.40:
            reasons.append(f"BUY probability = {prob_buy:.2f}")
        else:
            reasons.append(f"BUY signal (probability = {prob_buy:.2f}, using model prediction)")
    elif predicted_signal == "SELL" and prob_sell > prob_wait and prob_sell > prob_buy:
        model_signal = "SELL"
        if prob_sell > 0.70:
            reasons.append(f"Strong SELL signal (probability = {prob_sell:.2f})")
        elif prob_sell > 0.40:
            reasons.append(f"SELL probability = {prob_sell:.2f}")
        else:
            reasons.append(f"SELL signal (probability = {prob_sell:.2f}, using model prediction)")
    else:
        model_signal = "WAIT"
        reasons.append(f"Model predicts WAIT (BUY: {prob_buy:.2f}, SELL: {prob_sell:.2f}, WAIT: {prob_wait:.2f})")
    
    # =============================
    # 4️⃣ FINAL DECISION LOGIC
    # =============================
    
    # Simplified decision logic: Trust the model's prediction
    # If model predicts BUY or SELL, use it (with confidence adjustments based on structure)
    
    if model_signal == "BUY":
        # BUY decision
        if bias == "bullish":
            # Perfect match: structure confirms model
            final_decision = "BUY"
            confidence = min(0.95, model_confidence + 0.15)
            reasons.insert(0, "✅ BUY: Structure bias + Model confirmation")
        elif bias == "bearish":
            # Conflict: but trust model if it's confident
            if model_confidence > 0.45:
                final_decision = "BUY"
                confidence = max(0.40, model_confidence * 0.75)
                reasons.insert(0, f"⚠️ BUY: Model override (Bias: bearish, Model confidence: {model_confidence:.2f})")
            else:
                final_decision = "WAIT"
                confidence = 0.3
                reasons.insert(0, f"⏸ WAIT: Model BUY too weak (confidence: {model_confidence:.2f}) vs bearish bias")
        else:
            # No bias: use model prediction
            final_decision = "BUY"
            confidence = max(0.40, model_confidence * 0.80)
            reasons.insert(0, f"✅ BUY: Model prediction (confidence: {model_confidence:.2f})")
            if filter_violations:
                reasons.append(f"Note: {len(filter_violations)} market filter warnings")
    
    elif model_signal == "SELL":
        # SELL decision
        if bias == "bearish":
            # Perfect match: structure confirms model
            final_decision = "SELL"
            confidence = min(0.95, model_confidence + 0.15)
            reasons.insert(0, "✅ SELL: Structure bias + Model confirmation")
        elif bias == "bullish":
            # Conflict: but trust model if it's confident
            if model_confidence > 0.45:
                final_decision = "SELL"
                confidence = max(0.40, model_confidence * 0.75)
                reasons.insert(0, f"⚠️ SELL: Model override (Bias: bullish, Model confidence: {model_confidence:.2f})")
            else:
                final_decision = "WAIT"
                confidence = 0.3
                reasons.insert(0, f"⏸ WAIT: Model SELL too weak (confidence: {model_confidence:.2f}) vs bullish bias")
        else:
            # No bias: use model prediction
            final_decision = "SELL"
            confidence = max(0.40, model_confidence * 0.80)
            reasons.insert(0, f"✅ SELL: Model prediction (confidence: {model_confidence:.2f})")
            if filter_violations:
                reasons.append(f"Note: {len(filter_violations)} market filter warnings")
    
    else:
        # Model predicts WAIT
        final_decision = "WAIT"
        confidence = 0.3
        reasons.insert(0, f"⏸ WAIT: Model predicts WAIT (BUY: {prob_buy:.2f}, SELL: {prob_sell:.2f}, WAIT: {prob_wait:.2f})")
        if bias:
            reasons.append(f"Note: Structure bias ({bias}) but model confidence too low")
    
    # Add filter violations to reasons if any
    if filter_violations and final_decision != "WAIT":
        reasons.append(f"Market filter warnings: {', '.join(filter_violations)}")
    
    return {
        "decision": final_decision,
        "confidence": round(confidence, 2),
        "reasons": reasons,
        "bias": bias,
        "model_signal": model_signal,
        "model_confidence": round(model_confidence, 2),
        "probabilities": {
            "BUY": round(prob_buy, 2),
            "SELL": round(prob_sell, 2),
            "WAIT": round(prob_wait, 2)
        },
        "filter_warnings": filter_violations if filter_violations else []
    }
