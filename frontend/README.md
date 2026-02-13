# AI Trading Decision Engine - Frontend

React + Vite frontend for the AI Trading Decision Engine.

## Features

- 📊 Upload chart images and OHLCV CSV data
- 🤖 Get AI-powered trading analysis
- 📈 View market structure patterns
- 🎯 See final trading decisions with confidence scores

## Setup

1. Install dependencies:
```bash
npm install
```

2. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Configuration

The frontend connects to the backend API at `http://localhost:8000` by default. To change this, create a `.env` file:

```
VITE_API_URL=http://your-api-url:port
```

## Build for Production

```bash
npm run build
```

The built files will be in the `dist` directory.

## Project Structure

```
src/
  ├── components/       # React components
  │   ├── FileUpload.jsx
  │   └── ResultsDisplay.jsx
  ├── services/        # API services
  │   └── api.js
  ├── App.jsx          # Main app component
  ├── main.jsx         # Entry point
  └── index.css        # Global styles
```

