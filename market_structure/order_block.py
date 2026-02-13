import pandas as pd
from typing import List, Dict, Any

def detect_order_blocks(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Detect Order Blocks - last opposite candle before strong move.
    
    Args:
        df: DataFrame with OHLC columns
    
    Returns:
        List of order block dictionaries
    """
    if len(df) < 2:
        return []
    
    order_blocks = []

    for i in range(1, len(df)):
        # Bullish OB = last down candle before strong up move
        if df['close'].iloc[i] > df['high'].iloc[i-1]:
            order_blocks.append({
                "index": int(i-1),
                "type": "bullish",
                "open": float(df['open'].iloc[i-1]),
                "close": float(df['close'].iloc[i-1]),
                "high": float(df['high'].iloc[i-1]),
                "low": float(df['low'].iloc[i-1])
            })

        # Bearish OB = last up candle before strong down move
        if df['close'].iloc[i] < df['low'].iloc[i-1]:
            order_blocks.append({
                "index": int(i-1),
                "type": "bearish",
                "open": float(df['open'].iloc[i-1]),
                "close": float(df['close'].iloc[i-1]),
                "high": float(df['high'].iloc[i-1]),
                "low": float(df['low'].iloc[i-1])
            })
    
    return order_blocks
