# Stock Price Prediction Web Application

A full-stack web application that predicts stock price movements using machine learning models trained on OHLC data.

## 🚀 Features

- **Real-time Stock Data**: Fetches last 2 years of OHLC data
- **ML Predictions**: Multiple models (Linear Regression, Random Forest, XGBoost)
- **Technical Indicators**: RSI, EMA, MACD, Bollinger Bands
- **Interactive Charts**: Candlestick charts with prediction overlays
- **Risk Management**: Clear educational disclaimers

## 🛠️ Tech Stack

### Frontend
- Next.js 14
- Tailwind CSS
- Recharts for visualization
- TypeScript

### Backend
- FastAPI (Python)
- pandas, numpy
- scikit-learn, XGBoost
- yfinance for data

## 📦 Installation

### Quick Start
```bash
# Make setup script executable and run it
chmod +x start.sh
./start.sh
```

### Manual Setup

#### Backend Setup
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Test the backend
cd ..
python3 test_backend.py

# Start the API server
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Access the Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## ⚠️ Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**
This application is designed for learning and demonstration purposes. 
Do not use predictions for actual trading decisions.

## 🏗️ Project Structure

```
stock-predictor/
├── backend/                 # FastAPI Python backend
│   ├── data/               # Data fetching and processing
│   ├── ml_models/          # Machine learning models
│   ├── utils/              # Technical indicators and utilities
│   ├── main.py             # FastAPI application
│   └── requirements.txt    # Python dependencies
├── frontend/               # Next.js React frontend
│   ├── app/                # Next.js App Router
│   │   ├── components/     # React components
│   │   └── types/          # TypeScript type definitions
│   ├── package.json        # Node.js dependencies
│   └── tailwind.config.js  # Tailwind CSS configuration
├── docker-compose.yml      # Docker orchestration
├── start.sh               # Quick setup script
└── test_backend.py        # Backend testing script
```

## 🔮 API Response Format

```json
{
  "symbol": "AAPL",
  "prediction_type": "Next Day",
  "direction": "UP",
  "predicted_price": 150.25,
  "confidence": 0.73,
  "current_price": 148.50,
  "technical_indicators": {
    "RSI": 65.2,
    "MACD": 1.2,
    "EMA_20": 148.5,
    "EMA_50": 145.8,
    "Volatility": 2.1
  },
  "chart_data": {
    "ohlc": [...],
    "indicators": [...]
  }
}
```

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
```

## 🧪 Testing

```bash
# Test backend functionality
python3 test_backend.py

# Test API endpoints
curl http://localhost:8000/health
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "model_type": "random_forest"}'
```