# api/main.py
import os
import shutil
import uuid
import torch
import pandas as pd
import numpy as np
from typing import Dict, Any
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware

# ===============================
# Services
# ===============================
from services.yolo_service import YOLOService
from services.structure_service import StructureService
from services.prediction_service import PredictionService
from services.decision_engine import decision_engine

# ===============================
# Model Definition
# ===============================
from models.predictor.transformer import TransformerModel

# ===============================
# App Init
# ===============================
app = FastAPI(title="AI Trading Decision Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = "temp"
os.makedirs(TEMP_DIR, exist_ok=True)

# ===============================
# Utility: Convert numpy types to Python types
# ===============================
def convert_numpy_types(obj):
    """Recursively convert numpy types to native Python types for JSON serialization"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    elif isinstance(obj, pd.Series):
        return obj.tolist()
    return obj

# ===============================
# Device
# ===============================
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
print(f"Using device: {DEVICE}")

# ===============================
# Load YOLO
# ===============================
try:
    yolo_service = YOLOService("models/yolo/best.pt")
except Exception as e:
    print(f"Warning: Could not load YOLO model: {e}")
    yolo_service = None

# ===============================
# Load Market Structure
# ===============================
structure_service = StructureService()

# ===============================
# Load Prediction Model
# ===============================
try:
    model = TransformerModel(
        input_dim=23,       # Match checkpoint (was trained with 23 features)
        d_model=128,
        nhead=8,            # Match checkpoint default
        num_layers=2,       # Match checkpoint (has 2 layers, indices 0 and 1)
        num_classes=3       # SELL, WAIT, BUY
    ).to(DEVICE)

    model.load_state_dict(
        torch.load("models/predictor/crypto_model.pth", map_location=DEVICE)
    )
    model.eval()
    
    prediction_service = PredictionService(
        model=model,
        scaler_path="models/predictor/scaler.pkl",
        device=DEVICE
    )
except FileNotFoundError as e:
    print(f"Warning: Model file not found: {e}")
    prediction_service = None
except Exception as e:
    print(f"Error loading prediction model: {e}")
    prediction_service = None

# ===============================
# API Endpoints
# ===============================
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "AI Trading Decision Engine API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "root": "/",
            "docs": "/docs",
            "health": "/health",
            "analyze": "/analyze (POST)"
        },
        "note": "Visit /docs for interactive API documentation"
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "device": DEVICE,
        "yolo_loaded": yolo_service is not None,
        "prediction_loaded": prediction_service is not None
    }

@app.post("/analyze")
async def analyze(
    chart_image: UploadFile = File(...),
    ohlcv_csv: UploadFile = File(...)
) -> Dict[str, Any]:
    img_path = None
    csv_path = None
    
    try:
        # -------------------------------
        # Validate file types
        # -------------------------------
        if not chart_image.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
            raise HTTPException(status_code=400, detail="Chart image must be a valid image file")
        
        if not ohlcv_csv.filename.lower().endswith('.csv'):
            raise HTTPException(status_code=400, detail="OHLCV data must be a CSV file")
        
        # -------------------------------
        # Save files
        # -------------------------------
        unique_id = str(uuid.uuid4())
        img_path = os.path.join(TEMP_DIR, f"{unique_id}_{chart_image.filename}")
        csv_path = os.path.join(TEMP_DIR, f"{unique_id}_{ohlcv_csv.filename}")

        with open(img_path, "wb") as f:
            shutil.copyfileobj(chart_image.file, f)

        with open(csv_path, "wb") as f:
            shutil.copyfileobj(ohlcv_csv.file, f)

        # -------------------------------
        # 1️⃣ YOLO Pattern Detection
        # -------------------------------
        try:
            if yolo_service is None:
                yolo_results = []
            else:
                yolo_results = yolo_service.detect(img_path)
        except Exception as e:
            print(f"YOLO detection error: {e}")
            yolo_results = []

        # -------------------------------
        # 2️⃣ Load and Validate CSV Data
        # -------------------------------
        try:
            df = pd.read_csv(csv_path)
            df.columns = [c.lower() for c in df.columns]
            
            # Validate required columns
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise HTTPException(
                    status_code=400,
                    detail=f"CSV missing required columns: {', '.join(missing_cols)}"
                )
        except pd.errors.EmptyDataError:
            raise HTTPException(status_code=400, detail="CSV file is empty")
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Error reading CSV: {str(e)}")

        # -------------------------------
        # 3️⃣ Market Structure Detection
        # -------------------------------
        try:
            structure_results = structure_service.analyze(csv_path)
        except Exception as e:
            print(f"Market structure analysis error: {e}")
            structure_results = {
                "fvg": [],
                "order_blocks": [],
                "equal_highs": [],
                "equal_lows": [],
                "liquidity_sweeps": {"high_swept": False, "low_swept": False},
                "volatility": {"atr": 0.0, "volatility_ratio": 0.0, "is_choppy": True}
            }

        # -------------------------------
        # 4️⃣ Price Prediction
        # -------------------------------
        try:
            if prediction_service is None:
                print("WARNING: Prediction service is None - model not loaded")
                prediction = {
                    "signal": "WAIT",
                    "confidence": 0.5,
                    "probabilities": {"SELL": 0.33, "WAIT": 0.34, "BUY": 0.33},
                    "note": "Prediction model not loaded"
                }
            else:
                print(f"Making prediction with {len(df)} rows...")
                prediction = prediction_service.predict_from_dataframe(df)
                print(f"Prediction result: {prediction['signal']} (confidence: {prediction['confidence']:.2f})")
                print(f"Probabilities: BUY={prediction['probabilities']['BUY']:.2f}, SELL={prediction['probabilities']['SELL']:.2f}, WAIT={prediction['probabilities']['WAIT']:.2f}")
        except ValueError as e:
            # Handle case where CSV has insufficient rows
            error_msg = str(e)
            print(f"Prediction ValueError: {error_msg}")
            print(f"DataFrame length: {len(df)}")
            prediction = {
                "signal": "WAIT",
                "confidence": 0.3,
                "probabilities": {"SELL": 0.33, "WAIT": 0.34, "BUY": 0.33},
                "note": f"Prediction unavailable: {error_msg}. CSV needs at least 100 rows for accurate predictions."
            }
        except Exception as e:
            import traceback
            print(f"Prediction Exception: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            prediction = {
                "signal": "WAIT",
                "confidence": 0.5,
                "probabilities": {"SELL": 0.33, "WAIT": 0.34, "BUY": 0.33},
                "note": f"Prediction error: {str(e)}"
            }

        # -------------------------------
        # 5️⃣ Decision Engine
        # -------------------------------
        try:
            print("Running decision engine...")
            print(f"YOLO results: {len(yolo_results)} patterns")
            print(f"Structure - Order blocks: {len(structure_results.get('order_blocks', []))}, FVGs: {len(structure_results.get('fvg', []))}")
            print(f"Liquidity sweeps: high={structure_results.get('liquidity_sweeps', {}).get('high_swept', False)}, low={structure_results.get('liquidity_sweeps', {}).get('low_swept', False)}")
            final_decision = decision_engine(
                yolo=yolo_results,
                structure=structure_results,
                prediction=prediction,
                df=df
            )
            print(f"Final decision: {final_decision.get('decision', 'UNKNOWN')} (confidence: {final_decision.get('confidence', 0):.2f})")
        except Exception as e:
            import traceback
            print(f"Decision engine error: {e}")
            print(f"Traceback: {traceback.format_exc()}")
            final_decision = {
                "decision": "WAIT",
                "confidence": prediction.get("confidence", 0.5),
                "reasons": [f"Error in decision engine: {str(e)}"]
            }

        # -------------------------------
        # Response
        # -------------------------------
        response_data = {
            "patterns": yolo_results,
            "market_structure": structure_results,
            "prediction": prediction,
            "decision": final_decision
        }
        
        # Convert all numpy types to Python native types for JSON serialization
        return convert_numpy_types(response_data)
    
    finally:
        # -------------------------------
        # Cleanup temp files
        # -------------------------------
        if img_path and os.path.exists(img_path):
            try:
                os.remove(img_path)
            except Exception as e:
                print(f"Error removing temp image file: {e}")
        
        if csv_path and os.path.exists(csv_path):
            try:
                os.remove(csv_path)
            except Exception as e:
                print(f"Error removing temp CSV file: {e}")
