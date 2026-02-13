import pandas as pd
from typing import List, Dict, Any

def detect_fvg(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """
    Detect Fair Value Gaps (FVG) - price imbalances.
    
    Args:
        df: DataFrame with 'high' and 'low' columns
    
    Returns:
        List of FVG dictionaries
    """
    if len(df) < 3:
        return []
    
    fvg_list = []

    for i in range(2, len(df)):
        # Bullish FVG: current low is above high from 2 candles ago
        if df['low'].iloc[i] > df['high'].iloc[i-2]:
            fvg_list.append({
                "index": int(i),
                "type": "bullish",
                "gap_top": float(df['low'].iloc[i]),
                "gap_bottom": float(df['high'].iloc[i-2])
            })

        # Bearish FVG: current high is below low from 2 candles ago
        if df['high'].iloc[i] < df['low'].iloc[i-2]:
            fvg_list.append({
                "index": int(i),
                "type": "bearish",
                "gap_top": float(df['low'].iloc[i-2]),
                "gap_bottom": float(df['high'].iloc[i])
            })

    return fvg_list
