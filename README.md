## AI Trading Decision Engine

Full-stack project for an **AI-powered trading decision engine**.  
It combines a FastAPI backend (models, market structure logic, decision engine) with a React + Vite frontend for uploading chart images / OHLCV CSVs and viewing the final trading decision.

### Project Structure

- **`api/`**: FastAPI application entrypoint (`main.py`) exposing:
  - `GET /` – basic API info
  - `GET /health` – health and model status
  - `POST /analyze` – main endpoint taking a chart image + OHLCV CSV and returning:
    - Detected patterns (YOLO)
    - Market structure analysis
    - Transformer-based prediction
    - Final decision from the decision engine
- **`services/`**:
  - `prediction_service.py` – builds features from OHLCV data, runs the Transformer model, and produces BUY/SELL/WAIT signals with probabilities.
  - `decision_engine.py` – combines model output, market structure, and liquidity signals into a final trading decision with detailed reasoning.
  - Other services (e.g. YOLO / structure) used by the API.
- **`market_structure/`**:
  - `liquidity.py` – detection of equal highs/lows, liquidity sweeps, and volatility metrics (ATR, choppy-market detection).
- **`models/`** (if present in your local project): Trained model weights and supporting artifacts:
  - `models/yolo/best.pt` – YOLO pattern detector checkpoint.
  - `models/predictor/crypto_model.pth` – Transformer model checkpoint.
  - `models/predictor/scaler.pkl` – feature scaler used at training time.
- **`frontend/`**: React + Vite single-page app that:
  - Lets the user upload chart screenshots and OHLCV CSV files.
  - Sends them to the backend `/analyze` endpoint.
  - Displays detected patterns, market structure, prediction, and final decision.
  - See `frontend/README.md` for detailed frontend usage.
- **`temp/`**: Temporary files (e.g. uploaded CSVs and images) created by the API while handling requests. Files are cleaned up after each request, but this folder itself should remain.

> **Note:** All folders and files are kept as-is; this structure is already appropriate for a GitHub repository. You generally *do not* want to commit large model files or generated temp data.

---

### Backend – FastAPI Service

- **Tech stack**: FastAPI, PyTorch, pandas, NumPy, joblib and related scientific Python tooling.
- **Main entrypoint**: `api/main.py` (FastAPI app instance named `app`).
- **Key behaviour**:
  - Loads YOLO and Transformer models (if their checkpoints are present).
  - Accepts a chart image + OHLCV CSV, validates inputs, and saves them into `temp/`.
  - Runs pattern detection, market structure, predictions, and a decision engine.
  - Cleans up temp files after each request.

#### Running the backend locally

Create and activate a virtual environment (recommended) and install your Python dependencies (for example, via `requirements.txt` if you have one):

```bash
python -m venv .venv
.\.venv\Scripts\activate    # On Windows PowerShell
pip install -r requirements.txt
```

Then start the FastAPI app with Uvicorn from the project root:

```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Once running, you can open interactive API docs at:

- **Swagger UI**: `http://localhost:8000/docs`

---

### Frontend – React + Vite App

The frontend lives in the `frontend/` folder and already has its own README with details.

Basic usage from the `frontend` directory:

```bash
cd frontend
npm install
npm run dev
```

By default it expects the backend at `http://localhost:8000` and typically runs at `http://localhost:3000`.  
You can adjust the backend URL via `VITE_API_URL` in a `.env` file inside `frontend/` (see `frontend/README.md`).

---

### Recommended .gitignore

To keep your GitHub repository clean and avoid committing large or generated files, create a `.gitignore` in the project root (if you don’t already have one) with entries such as:

```gitignore
frontend/node_modules/
frontend/dist/
temp/
*.csv
*.png
*.jpg
*.jpeg
*.bmp
*.gif
models/yolo/best.pt
models/predictor/crypto_model.pth
models/predictor/scaler.pkl
.venv/
__pycache__/
*.pyc
```

You can adjust this list based on what you want to keep private or out of version control.

---

### How to Upload This Project to GitHub

From the project root (`c:\Users\psych\OneDrive\Desktop\Project - interfacedev`):

1. **Initialize git (first time only):**
   ```bash
   git init
   ```
2. **Add the project files (including this README):**
   ```bash
   git add .
   git commit -m "Initial commit: AI Trading Decision Engine"
   ```
3. **Create a new empty repository on GitHub** (via the GitHub website), e.g. named `ai-trading-decision-engine`.
4. **Connect your local repo to GitHub and push:**
   ```bash
   git remote add origin https://github.com/<your-username>/ai-trading-decision-engine.git
   git branch -M main
   git push -u origin main
   ```

After pushing, GitHub will automatically show this top-level `README.md` on the repository homepage.

