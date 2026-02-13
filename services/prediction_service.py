import torch
import numpy as np
import joblib
import os
from typing import Dict, Any
import pandas as pd

class PredictionService:
    def __init__(self,
                 model,
                 scaler_path="models/predictor/scaler.pkl",
                 device=None):
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.model = model.to(self.device)
        self.model.eval()
        
        # Load scaler with error handling
        if os.path.exists(scaler_path):
            try:
                self.scaler = joblib.load(scaler_path)
            except Exception as e:
                print(f"Warning: Could not load scaler from {scaler_path}: {e}")
                self.scaler = None
        else:
            print(f"Warning: Scaler file not found: {scaler_path}")
            self.scaler = None

        self.labels = ["SELL", "WAIT", "BUY"]

    def _calculate_features(self, df: pd.DataFrame) -> np.ndarray:
        """
        Calculate 23 features from OHLCV data.
        Features: OHLCV (5) + Returns (2) + SMAs (5) + EMAs (3) + RSI (1) + MACD (3) + BB (2) + ATR (1) + Volume MA (1) = 23
        """
        df = df.copy()
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values
        open_price = df['open'].values
        volume = df['volume'].values
        
        features_list = []
        
        # 1-5: OHLCV (5 features)
        features_list.append(open_price)
        features_list.append(high)
        features_list.append(low)
        features_list.append(close)
        features_list.append(volume)
        
        # 6-7: Returns (2 features)
        returns = np.diff(close, prepend=close[0]) / (close + 1e-8)
        log_returns = np.log(close / (np.roll(close, 1) + 1e-8))
        log_returns[0] = 0
        features_list.append(returns)
        features_list.append(log_returns)
        
        # 8-12: Simple Moving Averages (5 features)
        for period in [5, 10, 20, 50, 100]:
            sma = pd.Series(close).rolling(window=period, min_periods=1).mean().values
            features_list.append(sma)
        
        # 13-15: Exponential Moving Averages (3 features)
        for period in [12, 26, 50]:
            ema = pd.Series(close).ewm(span=period, adjust=False).mean().values
            features_list.append(ema)
        
        # 16: RSI (1 feature)
        delta = pd.Series(close).diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14, min_periods=1).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14, min_periods=1).mean()
        rs = gain / (loss + 1e-8)
        rsi = 100 - (100 / (1 + rs))
        features_list.append(rsi.values)
        
        # 17-19: MACD (3 features)
        ema12 = pd.Series(close).ewm(span=12, adjust=False).mean()
        ema26 = pd.Series(close).ewm(span=26, adjust=False).mean()
        macd = ema12 - ema26
        signal = macd.ewm(span=9, adjust=False).mean()
        histogram = macd - signal
        features_list.append(macd.values)
        features_list.append(signal.values)
        features_list.append(histogram.values)
        
        # 20-21: Bollinger Bands (2 features)
        sma20 = pd.Series(close).rolling(window=20, min_periods=1).mean()
        std20 = pd.Series(close).rolling(window=20, min_periods=1).std()
        bb_upper = sma20 + (std20 * 2)
        bb_lower = sma20 - (std20 * 2)
        features_list.append(bb_upper.values)
        features_list.append(bb_lower.values)
        
        # 22: ATR (1 feature)
        tr1 = high - low
        tr2 = np.abs(high - np.roll(close, 1))
        tr2[0] = 0
        tr3 = np.abs(low - np.roll(close, 1))
        tr3[0] = 0
        tr = np.maximum(tr1, np.maximum(tr2, tr3))
        atr = pd.Series(tr).rolling(window=14, min_periods=1).mean().values
        features_list.append(atr)
        
        # 23: Volume Moving Average (1 feature)
        volume_ma = pd.Series(volume).rolling(window=20, min_periods=1).mean().values
        features_list.append(volume_ma)
        
        # Stack all features
        X = np.column_stack(features_list).astype(np.float32)
        
        # Replace any inf/nan values
        X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
        
        return X

    def predict_from_dataframe(self, df: pd.DataFrame, seq_len: int = 100) -> Dict[str, Any]:
        """
        df must contain at least last `seq_len` candles
        If df has fewer rows, use all available rows (minimum 10 required)
        """
        base_features = ["open", "high", "low", "close", "volume"]
        
        # Validate dataframe has required columns
        missing_features = [f for f in base_features if f not in df.columns]
        if missing_features:
            raise ValueError(f"DataFrame missing required features: {missing_features}")
        
        # Use available rows if less than seq_len, but require at least 10 rows
        if len(df) < 10:
            raise ValueError(f"DataFrame must have at least 10 rows, got {len(df)}")
        
        # Adjust seq_len to available data if needed
        actual_seq_len = min(seq_len, len(df))
        if actual_seq_len < seq_len:
            print(f"Warning: Using {actual_seq_len} rows instead of {seq_len} (dataframe has {len(df)} rows)")

        # Calculate 23 features
        X = self._calculate_features(df)
        
        # Apply scaler if available, otherwise use raw values
        if self.scaler is not None:
            try:
                X = self.scaler.transform(X)
            except Exception as e:
                print(f"Warning: Scaler transformation failed: {e}, using raw values")
        else:
            # Simple normalization as fallback
            X = (X - X.mean(axis=0)) / (X.std(axis=0) + 1e-8)

        # last sequence (use actual_seq_len if it was adjusted)
        X_seq = X[-actual_seq_len:]
        X_seq = torch.tensor(X_seq).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(X_seq)
            probs = torch.softmax(logits, dim=1).cpu().numpy()[0]
        
        # Debug: Print raw logits and probabilities
        print(f"DEBUG - Raw logits: {logits.cpu().numpy()[0]}")
        print(f"DEBUG - Probabilities: SELL={probs[0]:.4f}, WAIT={probs[1]:.4f}, BUY={probs[2]:.4f}")
        print(f"DEBUG - Max probability: {np.max(probs):.4f}, Argmax: {np.argmax(probs)}")

        return {
            "signal": self.labels[int(np.argmax(probs))],
            "confidence": float(np.max(probs)),
            "probabilities": {
                "SELL": float(probs[0]),
                "WAIT": float(probs[1]),
                "BUY":  float(probs[2])
            }
        }
