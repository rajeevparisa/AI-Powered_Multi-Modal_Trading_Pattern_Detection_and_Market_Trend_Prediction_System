import pandas as pd
from typing import Optional

def detect_swings(df: pd.DataFrame, left: int = 2, right: int = 2) -> pd.DataFrame:
    """
    Detect swing highs and swing lows.
    
    Args:
        df: DataFrame with 'high' and 'low' columns
        left: Number of candles to look left
        right: Number of candles to look right
    
    Returns:
        DataFrame with 'swing_high' and 'swing_low' boolean columns
    """
    if len(df) < left + right + 1:
        df['swing_high'] = False
        df['swing_low'] = False
        return df
    
    df = df.copy()
    df['swing_high'] = False
    df['swing_low'] = False
    
    for i in range(left, len(df) - right):
        high_range = df['high'].iloc[i-left:i+right+1]
        low_range = df['low'].iloc[i-left:i+right+1]
        
        if df['high'].iloc[i] == high_range.max():
            df.at[df.index[i], 'swing_high'] = True

        if df['low'].iloc[i] == low_range.min():
            df.at[df.index[i], 'swing_low'] = True

    return df
