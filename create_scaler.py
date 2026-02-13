"""
Script to create a StandardScaler for 23 features.
Since we don't have the original training data, we'll create a scaler
that can handle the feature ranges typically seen in crypto OHLCV data.
"""
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler
import os

# Create directory if it doesn't exist
os.makedirs("models/predictor", exist_ok=True)

# Create a StandardScaler for 23 features
# We'll initialize it with dummy data that represents typical ranges
# This scaler will be properly fitted when you have actual training data
scaler = StandardScaler()

# Generate dummy data with typical crypto price ranges to initialize the scaler
# This ensures the scaler has the right shape and can handle transformations
# Features: OHLCV (5) + Returns (2) + SMAs (5) + EMAs (3) + RSI (1) + MACD (3) + BB (2) + ATR (1) + Volume MA (1) = 23
n_samples = 1000
dummy_data = np.random.randn(n_samples, 23)

# Scale the dummy data to realistic ranges
# OHLCV features (0-4): typical price range 0-100000
dummy_data[:, 0:5] = dummy_data[:, 0:5] * 10000 + 50000

# Returns (5-6): typically small values around 0
dummy_data[:, 5:7] = dummy_data[:, 5:7] * 0.01

# SMAs (7-11): similar to price range
dummy_data[:, 7:12] = dummy_data[:, 7:12] * 10000 + 50000

# EMAs (12-14): similar to price range
dummy_data[:, 12:15] = dummy_data[:, 12:15] * 10000 + 50000

# RSI (15): 0-100 range
dummy_data[:, 15] = np.clip(dummy_data[:, 15] * 20 + 50, 0, 100)

# MACD (16-18): typically small values
dummy_data[:, 16:19] = dummy_data[:, 16:19] * 100

# Bollinger Bands (19-20): similar to price range
dummy_data[:, 19:21] = dummy_data[:, 19:21] * 10000 + 50000

# ATR (21): typically 100-1000 range
dummy_data[:, 21] = np.abs(dummy_data[:, 21] * 500 + 500)

# Volume MA (22): typically large values
dummy_data[:, 22] = np.abs(dummy_data[:, 22] * 1000000 + 1000000)

# Fit the scaler
scaler.fit(dummy_data)

# Save the scaler
scaler_path = "models/predictor/scaler.pkl"
joblib.dump(scaler, scaler_path)
print(f"Scaler created successfully at {scaler_path}")
print(f"Scaler shape: {scaler.mean_.shape} (expecting 23 features)")

