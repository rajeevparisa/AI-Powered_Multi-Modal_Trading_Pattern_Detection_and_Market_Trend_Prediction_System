import pandas as pd
from typing import Dict, Any
from market_structure.swings import detect_swings
from market_structure.fvg import detect_fvg
from market_structure.order_block import detect_order_blocks
from market_structure.liquidity import detect_liquidity_zones, detect_liquidity_sweeps, calculate_volatility

class StructureService:
    def analyze(self, csv_path: str) -> Dict[str, Any]:
        try:
            df = pd.read_csv(csv_path)
            df.columns = [c.lower() for c in df.columns]
            
            # Validate required columns
            required_cols = ['open', 'high', 'low', 'close']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise ValueError(f"CSV missing required columns: {missing_cols}")
            
            if len(df) < 5:
                raise ValueError("CSV must have at least 5 rows for structure analysis")

            df = detect_swings(df, left=3, right=3)
            fvg = detect_fvg(df)
            obs = detect_order_blocks(df)
            eh, el = detect_liquidity_zones(df)
            
            # Detect liquidity sweeps
            liquidity_sweeps = detect_liquidity_sweeps(df, eh, el)
            
            # Calculate volatility
            volatility = calculate_volatility(df)

            return {
                "fvg": fvg,
                "order_blocks": obs,
                "equal_highs": eh,
                "equal_lows": el,
                "liquidity_sweeps": liquidity_sweeps,
                "volatility": volatility
            }
        except pd.errors.EmptyDataError:
            raise ValueError("CSV file is empty")
        except Exception as e:
            print(f"Structure analysis error: {e}")
            return {
                "fvg": [],
                "order_blocks": [],
                "equal_highs": [],
                "equal_lows": [],
                "liquidity_sweeps": {"high_swept": False, "low_swept": False},
                "volatility": {"atr": 0.0, "volatility_ratio": 0.0, "is_choppy": True}
            }
