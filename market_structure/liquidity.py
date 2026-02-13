import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple

def detect_liquidity_zones(df: pd.DataFrame, threshold: float = 3) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Detect equal highs and equal lows (liquidity zones).
    
    Args:
        df: DataFrame with 'high' and 'low' columns
        threshold: Multiplier for price tolerance (default 3 means 0.0003% tolerance)
    
    Returns:
        Tuple of (equal_highs, equal_lows) lists
    """
    if len(df) < 2:
        return [], []
    
    equal_highs = []
    equal_lows = []
    
    # Calculate price tolerance as percentage of average price
    avg_price = (df['high'].mean() + df['low'].mean()) / 2
    price_tolerance = threshold * 0.0001 * avg_price if avg_price > 0 else threshold * 0.0001

    for i in range(1, len(df)):
        # Equal Highs
        if abs(df['high'].iloc[i] - df['high'].iloc[i-1]) <= price_tolerance:
            equal_highs.append({
                "index": int(i),
                "type": "equal_high",
                "level": float(df['high'].iloc[i])
            })

        # Equal Lows
        if abs(df['low'].iloc[i] - df['low'].iloc[i-1]) <= price_tolerance:
            equal_lows.append({
                "index": int(i),
                "type": "equal_low",
                "level": float(df['low'].iloc[i])
            })

    return equal_highs, equal_lows


def detect_liquidity_sweeps(df: pd.DataFrame, equal_highs: List[Dict[str, Any]], 
                           equal_lows: List[Dict[str, Any]], 
                           lookback_periods: int = 20) -> Dict[str, Any]:
    """
    Detect liquidity sweeps - when price breaks through equal highs/lows and reverses.
    
    A sweep occurs when:
    - Price breaks above equal high, then reverses down (bearish liquidity sweep)
    - Price breaks below equal low, then reverses up (bullish liquidity sweep)
    
    Args:
        df: DataFrame with OHLC columns
        equal_highs: List of equal high zones
        equal_lows: List of equal low zones
        lookback_periods: How many recent candles to check for sweeps
    
    Returns:
        Dict with 'high_swept' and 'low_swept' boolean flags
    """
    if len(df) < lookback_periods:
        return {"high_swept": False, "low_swept": False}
    
    recent_df = df.tail(lookback_periods).copy()
    current_price = float(df['close'].iloc[-1])
    tolerance_pct = 0.001  # 0.1% tolerance
    
    # Check if price swept through any equal high (bearish liquidity sweep)
    # Sweep = price went above level, then reversed down
    high_swept = False
    for eh in equal_highs:
        level = eh['level']
        # Find if price broke above this level in recent candles
        broke_above = False
        reversal_after = False
        
        for idx in range(len(recent_df)):
            candle_high = float(recent_df['high'].iloc[idx])
            candle_low = float(recent_df['low'].iloc[idx])
            
            # Check if price broke above the level
            if candle_high > level * (1 + tolerance_pct):
                broke_above = True
                # Check if price reversed after breaking (closed below or significantly lower)
                if idx < len(recent_df) - 1:
                    next_close = float(recent_df['close'].iloc[idx + 1])
                    if next_close < level or (candle_high - next_close) > (level * tolerance_pct * 2):
                        reversal_after = True
                        break
        
        if broke_above and reversal_after:
            high_swept = True
            break
    
    # Check if price swept through any equal low (bullish liquidity sweep)
    # Sweep = price went below level, then reversed up
    low_swept = False
    for el in equal_lows:
        level = el['level']
        # Find if price broke below this level in recent candles
        broke_below = False
        reversal_after = False
        
        for idx in range(len(recent_df)):
            candle_high = float(recent_df['high'].iloc[idx])
            candle_low = float(recent_df['low'].iloc[idx])
            
            # Check if price broke below the level
            if candle_low < level * (1 - tolerance_pct):
                broke_below = True
                # Check if price reversed after breaking (closed above or significantly higher)
                if idx < len(recent_df) - 1:
                    next_close = float(recent_df['close'].iloc[idx + 1])
                    if next_close > level or (next_close - candle_low) > (level * tolerance_pct * 2):
                        reversal_after = True
                        break
        
        if broke_below and reversal_after:
            low_swept = True
            break
    
    return {
        "high_swept": high_swept,
        "low_swept": low_swept
    }


def calculate_volatility(df: pd.DataFrame, period: int = 14) -> Dict[str, Any]:
    """
    Calculate market volatility using ATR (Average True Range).
    
    Args:
        df: DataFrame with OHLC columns
        period: Period for ATR calculation
    
    Returns:
        Dict with 'atr', 'volatility_ratio', and 'is_choppy' flag
    """
    if len(df) < period + 1:
        return {
            "atr": 0.0,
            "volatility_ratio": 0.0,
            "is_choppy": True
        }
    
    # Calculate True Range
    df = df.copy()
    df['prev_close'] = df['close'].shift(1)
    df['tr1'] = df['high'] - df['low']
    df['tr2'] = abs(df['high'] - df['prev_close'])
    df['tr3'] = abs(df['low'] - df['prev_close'])
    df['tr'] = df[['tr1', 'tr2', 'tr3']].max(axis=1)
    
    # Calculate ATR
    atr = df['tr'].tail(period).mean()
    
    # Calculate volatility ratio (ATR / Average Price)
    avg_price = df['close'].tail(period).mean()
    volatility_ratio = (atr / avg_price) * 100 if avg_price > 0 else 0
    
    # Market is choppy if volatility is very low (< 0.5% of price)
    is_choppy = bool(volatility_ratio < 0.5)
    
    return {
        "atr": float(atr),
        "volatility_ratio": float(volatility_ratio),
        "is_choppy": is_choppy
    }
