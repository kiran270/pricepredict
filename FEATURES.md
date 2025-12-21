# Stock Price Predictor - Features

## 🎯 Core Features

### Data Processing
- ✅ **Real-time Stock Data**: Fetches 2 years of OHLC data from Yahoo Finance
- ✅ **Multi-market Support**: US stocks (AAPL, GOOGL) and Indian stocks (.NS, .BO suffixes)
- ✅ **Data Caching**: 15-minute cache to reduce API calls
- ✅ **Fallback Handling**: Graceful error handling for missing data

### Machine Learning Models
- ✅ **Linear Regression**: Baseline price prediction model
- ✅ **Random Forest**: Both price prediction and direction classification
- ✅ **XGBoost**: Advanced gradient boosting for direction prediction
- ✅ **Feature Engineering**: 12+ technical indicators and lag features

### Technical Analysis
- ✅ **RSI (Relative Strength Index)**: Momentum oscillator
- ✅ **EMA (Exponential Moving Averages)**: 20 and 50 period
- ✅ **MACD**: Moving Average Convergence Divergence
- ✅ **Bollinger Bands**: Volatility indicators
- ✅ **Volume Analysis**: Volume SMA and changes
- ✅ **Price Ratios**: High/Low, Close/Open ratios
- ✅ **Volatility Measures**: Rolling standard deviation

### User Interface
- ✅ **Modern Design**: Clean, responsive UI with Tailwind CSS
- ✅ **Stock Search**: Autocomplete search with popular stocks
- ✅ **Interactive Charts**: Candlestick charts with Recharts
- ✅ **Indicator Toggles**: Show/hide technical indicators
- ✅ **Prediction Visualization**: Clear prediction points on charts
- ✅ **Confidence Scoring**: Visual confidence indicators

### API Features
- ✅ **RESTful API**: FastAPI with automatic documentation
- ✅ **CORS Support**: Cross-origin requests enabled
- ✅ **Error Handling**: Comprehensive error responses
- ✅ **Health Checks**: API health monitoring endpoints
- ✅ **Request Validation**: Pydantic models for data validation

## 🔮 Prediction Output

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
    "EMA_50": 145.8
  },
  "chart_data": {
    "ohlc": [...],
    "indicators": [...]
  }
}
```

## 📊 Supported Charts

### Main Price Chart
- Candlestick/Line chart with OHLC data
- Prediction point visualization
- Multiple technical indicator overlays
- Interactive tooltips and legends

### Technical Indicator Charts
- **RSI Chart**: With overbought/oversold levels (70/30)
- **MACD Chart**: MACD line, signal line, and histogram
- **Volume Chart**: Volume bars with moving average
- **Bollinger Bands**: Upper, middle, and lower bands

## 🛡️ Risk Management

### Educational Disclaimers
- ✅ **Prominent Warning Banner**: Clear educational purpose notice
- ✅ **Risk Disclaimers**: Multiple warnings about trading risks
- ✅ **No Financial Advice**: Clear statements about limitations

### Data Quality
- ✅ **Data Validation**: Comprehensive input validation
- ✅ **Error Handling**: Graceful degradation on failures
- ✅ **Fallback Predictions**: Safe defaults when models fail

## 🚀 Deployment Options

### Development
- ✅ **Local Development**: Easy setup with start.sh script
- ✅ **Hot Reload**: Both frontend and backend support hot reload
- ✅ **Testing**: Backend test script included

### Production
- ✅ **Docker Support**: Containerized deployment
- ✅ **Docker Compose**: Multi-service orchestration
- ✅ **Environment Variables**: Configurable settings

## 🔧 Technical Stack

### Backend
- **FastAPI**: Modern Python web framework
- **pandas**: Data manipulation and analysis
- **scikit-learn**: Machine learning models
- **XGBoost**: Gradient boosting framework
- **yfinance**: Yahoo Finance data fetching
- **ta**: Technical analysis library

### Frontend
- **Next.js 14**: React framework with App Router
- **TypeScript**: Type-safe JavaScript
- **Tailwind CSS**: Utility-first CSS framework
- **Recharts**: React charting library
- **Axios**: HTTP client for API calls

## 🎓 Learning Outcomes

This application demonstrates:
- **Full-stack Development**: Complete web application architecture
- **Machine Learning Pipeline**: Data → Features → Model → Prediction
- **Financial Data Processing**: OHLC data handling and technical analysis
- **Real-time Visualization**: Interactive charts and dashboards
- **API Design**: RESTful API with proper documentation
- **Modern Web Technologies**: Latest React, Python, and ML frameworks