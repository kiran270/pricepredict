from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import time
import asyncio
import numpy as np
from datetime import datetime

from data.stock_fetcher import StockDataFetcher
from utils.technical_indicators import TechnicalIndicators
from utils.order_flow_analyzer import OrderFlowAnalyzer
from utils.binary_trade_analyzer import BinaryTradeAnalyzer
from ml_models.predictor import StockPredictor
from ml_models.simple_xgboost_predictor import SimpleXGBoostPredictor
from ml_models.ohlc_predictor import OHLCPredictor

from middleware.performance import PerformanceMiddleware
from config.performance import PerformanceConfig

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Stock Price Prediction API",
    description="ML-powered stock price prediction using OHLC data",
    version="1.0.0"
)

# Performance monitoring middleware
app.add_middleware(PerformanceMiddleware, log_slow_requests=True, slow_threshold=2.0)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Track startup time
start_time = time.time()

# Initialize components
stock_fetcher = StockDataFetcher()
tech_indicators = TechnicalIndicators()
order_flow_analyzer = OrderFlowAnalyzer()
binary_trade_analyzer = BinaryTradeAnalyzer()
predictor = SimpleXGBoostPredictor()
ohlc_predictor = OHLCPredictor()


class OHLCPredictionRequest(BaseModel):
    symbol: str
    interval: Optional[str] = "1d"  # 5m, 15m, 1h, 1d, 1wk, 1mo
    num_candles: Optional[int] = 5  # Number of candles to predict (1-10)

class PredictionRequest(BaseModel):
    symbol: str
    interval: Optional[str] = "1d"  # 5m, 15m, 1h, 1d, 1wk, 1mo

class PredictionResponse(BaseModel):
    symbol: str
    prediction_type: str
    direction: str
    predicted_price: float
    confidence: float
    current_price: float
    last_candle_close: float
    price_change_pct: float  # Add price change percentage field
    technical_indicators: Dict[str, float]
    chart_data: Dict[str, Any]
    order_flow_analysis: Optional[Dict[str, Any]] = None
    binary_trade_analysis: Optional[Dict[str, Any]] = None
    target_prices: Optional[Dict[str, Any]] = None
    interval: Optional[str] = None
    prediction_timeframe: Optional[str] = None
    trading_strategy: Optional[Dict[str, Any]] = None
    trading_metrics: Optional[Dict[str, Any]] = None
    prediction_target_date: Optional[str] = None
    prediction_target_time: Optional[str] = None
    prediction_target_datetime: Optional[str] = None
    hours_remaining: Optional[int] = None
    minutes_remaining: Optional[int] = None

@app.get("/")
async def root():
    return {"message": "Stock Prediction API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}



@app.get("/performance")
async def get_performance_stats():
    """Get API performance statistics"""
    try:
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        
        stats = {
            "memory_usage_mb": round(memory_info.rss / 1024 / 1024, 2),
            "cpu_percent": process.cpu_percent(),
            "threads": process.num_threads(),
            "cache_config": PerformanceConfig.get_cache_config(),
            "ml_config": PerformanceConfig.get_ml_config(),
            "uptime_seconds": time.time() - start_time if 'start_time' in globals() else 0
        }
        
        return stats
    except Exception as e:
        logger.error(f"Performance stats error: {str(e)}")
        return {"error": "Unable to get performance stats"}

@app.get("/debug/1h-test")
async def debug_1h_calculation():
    """Debug endpoint to test 1h calculation"""
    try:
        import pytz
        from datetime import datetime, timedelta
        
        current_time = datetime.now(pytz.UTC)
        
        # Test scenarios
        current_hour = current_time.replace(minute=0, second=0, microsecond=0)
        next_hour = current_hour + timedelta(hours=1)
        expected_minutes = int((next_hour - current_time).total_seconds() / 60)
        
        return {
            "status": "success",
            "current_time": current_time.isoformat(),
            "current_hour": current_hour.isoformat(),
            "next_hour": next_hour.isoformat(),
            "expected_minutes": expected_minutes,
            "current_minute": current_time.minute,
            "message": f"For 1H candle, should show ~{expected_minutes} minutes remaining"
        }
        
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.post("/predict", response_model=PredictionResponse)
async def predict_stock(request: PredictionRequest):
    try:
        start_time = time.time()
        logger.info(f"Prediction request for symbol: {request.symbol}")
        
        # Fetch stock data asynchronously with interval-appropriate period
        if request.interval in ["5m", "15m"]:
            period = "5d"   # 5 days of intraday data for short-term analysis
        elif request.interval == "1h":
            period = "30d"  # 30 days of hourly data for intraday analysis
        elif request.interval == "1d":
            period = "2y"   # 2 years of daily data for swing trading
        elif request.interval == "1wk":
            period = "5y"   # 5 years of weekly data for position trading
        else:
            period = "2y"   # Default
            
        stock_data = await stock_fetcher.get_stock_data(request.symbol, period=period, interval=request.interval)
        if stock_data.empty:
            raise HTTPException(status_code=404, detail="Stock data not found")
        
        # Calculate technical indicators and make prediction concurrently
        import asyncio
        
        # Run CPU-intensive tasks in executor
        loop = asyncio.get_event_loop()
        
        # Calculate indicators and prediction in parallel
        indicators_task = loop.run_in_executor(None, tech_indicators.calculate_all, stock_data)
        
        # Wait for indicators to complete
        indicators = await indicators_task
        
        # Use the simplified XGBoost predictor
        prediction_result = predictor.predict(stock_data, indicators, "xgboost", request.interval, request.symbol)
        
        logger.info(f"Simple XGBoost prediction completed for {request.symbol}")
        
        # Get order flow analysis (optional)
        order_flow_analysis = order_flow_analyzer.analyze_order_flow(stock_data)
        
        # Get binary trade analysis (optional)
        try:
            logger.info(f"Generating binary trade analysis for {request.symbol}")
            binary_trade_analysis = binary_trade_analyzer.analyze_binary_trade(
                stock_data, indicators, prediction_result["direction"], 
                prediction_result["confidence"], request.interval
            )
            logger.info(f"Binary trade analysis generated successfully")
        except Exception as e:
            logger.warning(f"Binary trade analysis failed: {e}")
            binary_trade_analysis = None
        
        # Prepare optimized chart data - show last 20 candles for clean view
        chart_limit = 20
        chart_data = {
            "ohlc": stock_data.tail(chart_limit).to_dict('records'),
            "indicators": indicators.tail(chart_limit).to_dict('records')
        }
        
        total_time = time.time() - start_time
        logger.info(f"Simple XGBoost prediction completed in {total_time:.2f}s")
        
        # Simple response based on XGBoost results
        response_data = {
            "symbol": request.symbol.upper(),
            "prediction_type": "XGBoost ML Model",
            "direction": prediction_result["direction"],
            "confidence": prediction_result["confidence"],
            "current_price": prediction_result["current_price"],
            "last_candle_close": prediction_result["last_candle_close"],
            "predicted_price": prediction_result["predicted_price"],
            "price_change_pct": round(prediction_result["price_change_pct"], 2),
            "technical_indicators": indicators.iloc[-1].to_dict(),
            "chart_data": chart_data,
            "order_flow_analysis": order_flow_analysis,
            "binary_trade_analysis": binary_trade_analysis,
            "target_prices": prediction_result["target_prices"],
            "trading_metrics": prediction_result["trading_metrics"],
            "interval": prediction_result["interval"],
            "prediction_target_date": prediction_result.get("prediction_target_date"),
            "prediction_target_time": prediction_result.get("prediction_target_time"),
            "prediction_target_datetime": prediction_result.get("prediction_target_datetime"),
            "hours_remaining": prediction_result.get("hours_remaining"),
            "minutes_remaining": prediction_result.get("minutes_remaining")
        }
        
        return response_data
        
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/target-prices/{symbol}")
async def get_target_prices(symbol: str, interval: str = "1d"):
    """Get target prices for a symbol"""
    try:
        # Adjust period based on interval
        if interval == "1h":
            period = "30d"
        elif interval == "1d":
            period = "2y"
        elif interval == "1wk":
            period = "5y"
        else:
            period = "2y"
            
        # Fetch stock data and indicators
        stock_data = await stock_fetcher.get_stock_data(symbol, period=period, interval=interval)
        indicators = tech_indicators.calculate_all(stock_data)
        
        # Determine direction based on technical indicators (same logic as main predict)
        current_price = float(stock_data['Close'].iloc[-1])
        rsi = indicators['RSI'].iloc[-1] if 'RSI' in indicators.columns else 50
        macd = indicators['MACD'].iloc[-1] if 'MACD' in indicators.columns else 0
        macd_signal = indicators['MACD_Signal'].iloc[-1] if 'MACD_Signal' in indicators.columns else 0
        
        # Simple technical direction determination
        direction_score = 0
        if rsi < 30: direction_score += 1  # Oversold, bullish
        elif rsi > 70: direction_score -= 1  # Overbought, bearish
        
        if macd > macd_signal: direction_score += 1  # MACD bullish
        else: direction_score -= 1  # MACD bearish
        
        direction = "UP" if direction_score > 0 else "DOWN"
        confidence = min(0.8, 0.5 + abs(direction_score) * 0.15)  # Simple confidence based on signal strength
        
        # Get target prices
        from utils.target_price_calculator import TargetPriceCalculator
        target_calc = TargetPriceCalculator()
        target_prices = target_calc.calculate_target_prices(
            stock_data, indicators, direction, confidence
        )
        
        return {
            "symbol": symbol.upper(),
            "current_price": current_price,
            "direction": direction,
            "confidence": confidence,
            "target_prices": target_prices
        }
        
    except Exception as e:
        logger.error(f"Target prices error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search/{query}")
async def search_stocks(query: str):
    """Search for stock symbols"""
    try:
        results = await stock_fetcher.search_symbols(query)
        return {"results": results}
    except Exception as e:
        logger.error(f"Search error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear-cache")
async def clear_cache():
    """Clear all caches to force fresh data"""
    try:
        # Count cache entries before clearing
        stock_cache_count = len(stock_fetcher.cache)
        
        # Clear stock fetcher cache
        stock_fetcher.cache.clear()
        
        # Clear predictor caches (SimpleXGBoostPredictor only has models and prediction_cache)
        predictor_model_count = len(predictor.models)
        predictor_prediction_count = len(predictor.prediction_cache)
        
        predictor.models.clear()  # Clear trained models
        predictor.prediction_cache.clear()  # Clear prediction cache
        
        logger.info(f"Caches cleared: Stock({stock_cache_count}), Predictor Models({predictor_model_count}), Prediction Cache({predictor_prediction_count})")
        
        return {
            "message": "All caches cleared successfully", 
            "status": "success",
            "cleared": {
                "stock_cache": stock_cache_count,
                "predictor_models": predictor_model_count,
                "prediction_cache": predictor_prediction_count
            }
        }
    except Exception as e:
        logger.error(f"Cache clear error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/debug/data-freshness/{symbol}")
async def check_data_freshness(symbol: str, interval: str = "1d"):
    """Debug endpoint to check data freshness"""
    try:
        # Get fresh data without cache
        stock_fetcher.cache.clear()  # Force fresh fetch
        stock_data = await stock_fetcher.get_stock_data(symbol, period="5d", interval=interval)
        
        if stock_data.empty:
            return {"error": "No data found"}
        
        # Get last few data points
        last_5_candles = stock_data.tail(5)
        
        from datetime import datetime
        import pytz
        current_time = datetime.now(pytz.UTC)
        
        debug_info = {
            "symbol": symbol,
            "interval": interval,
            "current_time_utc": current_time.isoformat(),
            "total_candles": len(stock_data),
            "last_5_candles": [
                {
                    "date": str(row['Date']) if 'Date' in last_5_candles.columns else str(idx),
                    "close": float(row['Close']),
                    "volume": int(row['Volume']) if 'Volume' in row else 0
                }
                for idx, row in last_5_candles.iterrows()
            ],
            "market_status": "open" if stock_fetcher._is_market_hours(symbol) else "closed",
            "cache_entries": len(stock_fetcher.cache)
        }
        
        return debug_info
        
    except Exception as e:
        logger.error(f"Debug error: {str(e)}")
        return {"error": str(e)}

@app.get("/debug/cache-status")
async def check_cache_status():
    """Debug endpoint to check cache status"""
    try:
        return {
            "stock_fetcher_cache": len(stock_fetcher.cache),
            "cache_keys": {
                "stock_fetcher": list(stock_fetcher.cache.keys())
            }
        }
    except Exception as e:
        logger.error(f"Cache status error: {str(e)}")
        return {"error": str(e)}

@app.get("/nifty50")
async def get_nifty50_data():
    """Get bulk Nifty 50 technical analysis data"""
    try:
        NIFTY50_SYMBOLS = [
            'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
            'ICICIBANK.NS', 'KOTAKBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ASIANPAINT.NS',
            'ITC.NS', 'AXISBANK.NS', 'LT.NS', 'DMART.NS', 'SUNPHARMA.NS',
            'ULTRACEMCO.NS', 'TITAN.NS', 'NESTLEIND.NS', 'WIPRO.NS', 'MARUTI.NS',
            'NTPC.NS', 'POWERGRID.NS', 'BAJFINANCE.NS', 'HCLTECH.NS', 'ONGC.NS',
            'COALINDIA.NS', 'TATASTEEL.NS', 'GRASIM.NS', 'ADANIENT.NS', 'JSWSTEEL.NS',
            'HINDALCO.NS', 'INDUSINDBK.NS', 'BAJAJFINSV.NS', 'HEROMOTOCO.NS', 'CIPLA.NS',
            'EICHERMOT.NS', 'TECHM.NS', 'DRREDDY.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS',
            'DIVISLAB.NS', 'TATACONSUM.NS', 'UPL.NS', 'BAJAJ-AUTO.NS', 'HDFCLIFE.NS',
            'SBILIFE.NS', 'BPCL.NS', 'TATAMOTORS.NS', 'ADANIPORTS.NS', 'LTIM.NS'
        ]
        
        results = []
        
        for symbol in NIFTY50_SYMBOLS:
            try:
                # Create a prediction request for each symbol
                request = PredictionRequest(symbol=symbol, interval="1wk")
                
                # Get prediction data (reuse existing logic)
                stock_data = await stock_fetcher.get_stock_data(symbol, period="2y", interval="1d")
                
                if stock_data.empty:
                    continue
                
                # Get current price
                current_price = float(stock_data['Close'].iloc[-1])
                
                # Calculate technical indicators
                indicators = tech_indicators.calculate_all(stock_data)
                
                # Get trading metrics (simplified)
                trading_metrics = predictor.calculate_trading_metrics(indicators)
                
                # Get target prices
                target_prices = predictor.calculate_target_prices(
                    current_price, indicators, stock_data, "UP"
                )
                
                # Extract the specific fields needed
                technical_score = trading_metrics.get('technicalScore', 0)
                direction = "UP"  # Simplified for bulk processing
                conservative_price = 0
                conservative_probability = 0
                
                if target_prices and 'target_prices' in target_prices:
                    conservative_data = target_prices['target_prices'].get('conservative', {})
                    conservative_price = conservative_data.get('price', 0)
                    conservative_probability = conservative_data.get('probability', 0) * 100
                
                results.append({
                    'symbol': symbol.replace('.NS', ''),
                    'technical_score': technical_score,
                    'direction': direction,
                    'current_price': current_price,
                    'conservative_price': conservative_price,
                    'conservative_probability': conservative_probability
                })
                
            except Exception as e:
                logger.error(f"Error processing {symbol}: {str(e)}")
                continue
        
        # Sort by technical score descending
        results.sort(key=lambda x: x['technical_score'], reverse=True)
        
        return {
            'status': 'success',
            'count': len(results),
            'data': results,
            'timestamp': datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Nifty 50 bulk error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/predict-ohlc")
async def predict_ohlc_candles(request: OHLCPredictionRequest):
    """
    Predict the next N candles' OHLC values using statistical analysis
    """
    try:
        start_time = time.time()
        logger.info(f"OHLC prediction request for symbol: {request.symbol}, candles: {request.num_candles}")
        
        # Validate num_candles
        if request.num_candles < 1 or request.num_candles > 10:
            raise HTTPException(status_code=400, detail="num_candles must be between 1 and 10")
        
        # Fetch stock data using same logic as regular prediction
        if request.interval in ["5m", "15m"]:
            period = "5d"   # 5 days of intraday data for short-term analysis
        elif request.interval == "1h":
            period = "30d"  # 30 days of hourly data for intraday analysis
        elif request.interval == "1d":
            period = "2y"   # 2 years of daily data for swing trading
        elif request.interval == "1wk":
            period = "5y"   # 5 years of weekly data for position trading
        else:
            period = "2y"   # Default
            
        stock_data = await stock_fetcher.get_stock_data(request.symbol, period=period, interval=request.interval)
        if stock_data.empty:
            raise HTTPException(status_code=404, detail="Stock data not found")
        
        logger.info(f"Fetched {len(stock_data)} data points for {request.symbol}")
        
        # Calculate technical indicators (same as regular prediction)
        indicators = tech_indicators.calculate_all(stock_data)
        
        # Get current price and analyze stock-specific historical patterns
        current_price = float(stock_data['Close'].iloc[-1])
        
        # Comprehensive historical pattern analysis for this specific stock
        logger.info(f"Analyzing historical patterns for {request.symbol}")
        
        # Analyze different time periods for pattern recognition
        recent_data = stock_data.tail(50)  # Last 50 candles for recent patterns
        medium_data = stock_data.tail(200) if len(stock_data) >= 200 else stock_data  # Medium-term patterns
        
        # 1. Stock-specific volatility analysis
        daily_changes = recent_data['Close'].pct_change().dropna()
        stock_volatility = float(daily_changes.std())
        avg_daily_change = float(daily_changes.mean())
        
        # 2. Candle pattern analysis specific to this stock
        recent_candles = recent_data.copy()
        recent_candles['body_size'] = abs(recent_candles['Close'] - recent_candles['Open'])
        recent_candles['total_range'] = recent_candles['High'] - recent_candles['Low']
        recent_candles['upper_shadow'] = recent_candles['High'] - recent_candles[['Open', 'Close']].max(axis=1)
        recent_candles['lower_shadow'] = recent_candles[['Open', 'Close']].min(axis=1) - recent_candles['Low']
        recent_candles['is_bullish'] = recent_candles['Close'] > recent_candles['Open']
        
        # Stock-specific candle characteristics
        avg_body_size = float(recent_candles['body_size'].mean())
        avg_range = float(recent_candles['total_range'].mean())
        avg_upper_shadow = float(recent_candles['upper_shadow'].mean())
        avg_lower_shadow = float(recent_candles['lower_shadow'].mean())
        bullish_ratio = float(recent_candles['is_bullish'].mean())  # How often this stock is bullish
        
        # 3. Movement pattern analysis
        # Analyze consecutive candle patterns
        consecutive_moves = []
        current_direction = None
        streak_length = 0
        
        for i in range(1, len(recent_data)):
            prev_close = recent_data['Close'].iloc[i-1]
            curr_close = recent_data['Close'].iloc[i]
            direction = 'up' if curr_close > prev_close else 'down'
            
            if direction == current_direction:
                streak_length += 1
            else:
                if current_direction is not None:
                    consecutive_moves.append(streak_length)
                current_direction = direction
                streak_length = 1
        
        avg_streak_length = np.mean(consecutive_moves) if consecutive_moves else 2
        
        # 4. Pullback analysis - how often and how deep
        pullbacks = []
        trend_changes = []
        
        for i in range(2, len(recent_data)):
            prev2 = recent_data['Close'].iloc[i-2]
            prev1 = recent_data['Close'].iloc[i-1]
            curr = recent_data['Close'].iloc[i]
            
            # Detect pullbacks (temporary counter-trend moves)
            if prev2 < prev1 > curr:  # Peak (pullback from up)
                pullback_size = (prev1 - curr) / prev1
                pullbacks.append(pullback_size)
            elif prev2 > prev1 < curr:  # Trough (bounce from down)
                bounce_size = (curr - prev1) / prev1
                pullbacks.append(bounce_size)
        
        avg_pullback_size = np.mean(pullbacks) if pullbacks else 0.02  # Default 2%
        pullback_frequency = len(pullbacks) / len(recent_data) if len(recent_data) > 0 else 0.3
        
        # 5. Volatility clustering analysis
        high_vol_periods = daily_changes[abs(daily_changes) > stock_volatility * 1.5]
        high_vol_frequency = len(high_vol_periods) / len(daily_changes) if len(daily_changes) > 0 else 0.2
        
        # 6. Support/Resistance levels from historical data
        price_levels = np.concatenate([recent_data['High'].values, recent_data['Low'].values, recent_data['Close'].values])
        # Find common price levels (simplified)
        price_clusters = []
        for price in np.linspace(price_levels.min(), price_levels.max(), 20):
            nearby_prices = price_levels[(price_levels >= price * 0.99) & (price_levels <= price * 1.01)]
            if len(nearby_prices) >= 3:  # At least 3 touches
                price_clusters.append(price)
        
        logger.info(f"Stock analysis for {request.symbol}: volatility={stock_volatility:.4f}, bullish_ratio={bullish_ratio:.2f}, avg_streak={avg_streak_length:.1f}, pullback_freq={pullback_frequency:.2f}")
        
        # Create a deterministic seed based on symbol and parameters
        import hashlib
        seed_string = f"{request.symbol}_{request.interval}_{request.num_candles}_{len(stock_data)}"
        seed = int(hashlib.md5(seed_string.encode()).hexdigest()[:8], 16)
        np.random.seed(seed)
        
        # Generate OHLC predictions for each candle using ML model
        predictions = {'open': [], 'high': [], 'low': [], 'close': []}
        predicted_changes = []
        candle_analysis = []
        ml_predictions = []
        
        # Get ML prediction for the overall direction and target
        prediction_result = predictor.predict(stock_data, indicators, "xgboost", request.interval, request.symbol)
        ml_target_price = prediction_result.get("predicted_price", current_price)
        ml_direction = prediction_result.get("direction", "UP")
        ml_predictions.append(prediction_result)
        logger.info(f"ML prediction for {request.symbol}: {ml_target_price} (direction: {ml_direction}, confidence: {prediction_result.get('confidence', 'N/A')})")
        
        # Calculate the total change needed to reach ML target
        total_change_needed = ml_target_price - current_price
        
        # Generate predictions for each future candle using stock-specific patterns
        for i in range(request.num_candles):
            # Determine opening price (realistic candle progression)
            if i == 0:
                open_price = current_price
            else:
                open_price = predictions['close'][i-1]  # Next candle opens where previous closed
            
            # Use stock-specific pattern probabilities instead of generic ones
            if request.num_candles == 1:
                # Single candle: move toward ML target with stock-specific volatility
                progress_factor = 0.7 + np.random.uniform(-0.3, 0.3)
                volatility_adjustment = np.random.normal(0, stock_volatility * 0.5)
                close_price = open_price + (total_change_needed * progress_factor) + (open_price * volatility_adjustment)
            else:
                # Multiple candles: use stock-specific behavior patterns
                remaining_candles = request.num_candles - i
                remaining_change = ml_target_price - open_price
                
                # Determine pattern based on stock's historical behavior
                # Adjust probabilities based on stock characteristics
                trend_prob = 0.5 + (bullish_ratio - 0.5) * 0.3  # Stocks with bullish history trend more
                pullback_prob = pullback_frequency * 1.5  # Use actual pullback frequency
                consolidation_prob = 1 - trend_prob - pullback_prob
                
                # Ensure probabilities are valid and non-negative
                trend_prob = max(0.1, trend_prob)  # Minimum 10%
                pullback_prob = max(0.1, pullback_prob)  # Minimum 10%
                consolidation_prob = max(0.1, consolidation_prob)  # Minimum 10%
                
                # Normalize probabilities to sum to 1
                total_prob = trend_prob + pullback_prob + consolidation_prob
                trend_prob /= total_prob
                pullback_prob /= total_prob
                consolidation_prob /= total_prob
                
                # Ensure all probabilities are positive
                probs = [trend_prob, pullback_prob, consolidation_prob]
                probs = [max(0.01, p) for p in probs]  # Ensure minimum 1% each
                total = sum(probs)
                probs = [p/total for p in probs]  # Renormalize
                
                pattern_type = np.random.choice(['trend', 'pullback', 'consolidation'], p=probs)
                
                if pattern_type == 'trend':
                    # Normal trend movement using stock's typical volatility
                    base_movement = remaining_change / remaining_candles
                    volatility_factor = np.random.normal(1.0, stock_volatility * 0.6)
                    close_price = open_price + (base_movement * volatility_factor)
                    
                elif pattern_type == 'pullback':
                    # Use stock-specific pullback characteristics
                    if ml_direction == "UP":
                        pullback_size = open_price * (avg_pullback_size * np.random.uniform(0.5, 1.5))
                        close_price = open_price - pullback_size
                    else:
                        bounce_size = open_price * (avg_pullback_size * np.random.uniform(0.5, 1.5))
                        close_price = open_price + bounce_size
                        
                else:  # consolidation
                    # Use stock's typical consolidation range
                    consolidation_range = open_price * stock_volatility * np.random.uniform(0.3, 0.8)
                    close_price = open_price + np.random.uniform(-consolidation_range, consolidation_range)
                
                # For the last candle, consider stock's tendency to follow through
                if i == request.num_candles - 1:
                    # Stocks with higher streak lengths tend to continue trends more
                    follow_through_bias = min(0.5, avg_streak_length / 10)  # Max 50% bias
                    target_movement = remaining_change * follow_through_bias
                    current_movement = close_price - open_price
                    blended_movement = (current_movement * (1 - follow_through_bias)) + target_movement
                    close_price = open_price + blended_movement
            
            # Add stock-specific noise based on its historical volatility
            noise_factor = open_price * np.random.normal(0, stock_volatility * 0.15)
            close_price += noise_factor
            
            # Use stock-specific maximum change limits
            max_change_for_stock = open_price * min(0.1, stock_volatility * 8)  # Adaptive to stock's volatility
            if abs(close_price - open_price) > max_change_for_stock:
                if close_price > open_price:
                    close_price = open_price + max_change_for_stock
                else:
                    close_price = open_price - max_change_for_stock
            
            # Generate realistic high and low using stock-specific shadow patterns
            is_bullish = close_price > open_price
            body_size = abs(close_price - open_price)
            
            # Use this stock's typical shadow characteristics
            if body_size < open_price * 0.003:  # Very small body (< 0.3%) - Doji-like
                # This stock's typical doji pattern
                shadow_size = avg_range * np.random.uniform(0.4, 0.8)
                high_price = max(open_price, close_price) + shadow_size * 0.6
                low_price = min(open_price, close_price) - shadow_size * 0.6
                
            elif is_bullish:  # Bullish candle
                # Use stock's historical upper/lower shadow patterns
                upper_shadow = avg_upper_shadow * np.random.uniform(0.5, 1.5)
                lower_shadow = avg_lower_shadow * np.random.uniform(0.5, 1.2)
                high_price = close_price + upper_shadow
                low_price = open_price - lower_shadow
                
            else:  # Bearish candle
                # Use stock's historical shadow patterns for bearish candles
                upper_shadow = avg_upper_shadow * np.random.uniform(0.5, 1.2)
                lower_shadow = avg_lower_shadow * np.random.uniform(0.5, 1.5)
                high_price = open_price + upper_shadow
                low_price = close_price - lower_shadow
            
            # Apply stock-specific volatility to wicks
            wick_volatility = avg_range * stock_volatility * 0.2
            high_price += np.random.uniform(-wick_volatility, wick_volatility)
            low_price += np.random.uniform(-wick_volatility, wick_volatility)
            
            # Ensure OHLC constraints are maintained
            high_price = max(high_price, open_price, close_price)
            low_price = min(low_price, open_price, close_price)
            
            # Ensure prices are positive
            low_price = max(low_price, current_price * 0.5)  # Don't go below 50% of current price
            
            # Store predictions
            predictions['open'].append(round(open_price, 6))
            predictions['high'].append(round(high_price, 6))
            predictions['low'].append(round(low_price, 6))
            predictions['close'].append(round(close_price, 6))
            
            # Calculate change percentage
            if i == 0:
                change_pct = ((close_price - current_price) / current_price) * 100
            else:
                change_pct = ((close_price - predictions['close'][i-1]) / predictions['close'][i-1]) * 100
            predicted_changes.append(round(change_pct, 3))
            
            # Analyze candle pattern
            body_size = abs(close_price - open_price)
            total_range = high_price - low_price
            body_pct = (body_size / total_range * 100) if total_range > 0 else 0
            
            is_bullish = close_price > open_price
            candle_type = 'Bullish' if is_bullish else 'Bearish'
            
            # Determine pattern
            pattern = 'Normal'
            if body_pct < 10:
                pattern = 'Doji'
            elif body_pct > 80:
                pattern = 'Marubozu'
            elif (high_price - max(open_price, close_price)) / total_range > 0.6:
                pattern = 'Shooting Star' if is_bullish else 'Inverted Hammer'
            elif (min(open_price, close_price) - low_price) / total_range > 0.6:
                pattern = 'Hammer' if is_bullish else 'Hanging Man'
            
            candle_analysis.append({
                'candle_number': i + 1,
                'type': candle_type,
                'pattern': pattern,
                'body_size_pct': round(body_pct, 2),
                'upper_shadow_pct': round(((high_price - max(open_price, close_price)) / total_range * 100), 2),
                'lower_shadow_pct': round(((min(open_price, close_price) - low_price) / total_range * 100), 2),
                'range_pct': round((total_range / current_price * 100), 3),
                'change_from_current_pct': round(((close_price - current_price) / current_price * 100), 3)
            })
        
        # Calculate summary statistics
        total_change_pct = ((predictions['close'][-1] - current_price) / current_price) * 100
        trend_direction = 'UP' if predictions['close'][-1] > current_price else 'DOWN'
        avg_volatility = np.mean([predictions['high'][i] - predictions['low'][i] for i in range(request.num_candles)])
        
        # Generate confidence scores based on ML model confidence (if available)
        if ml_predictions and 'confidence' in ml_predictions[0]:
            base_confidence = ml_predictions[0]['confidence']
            logger.info(f"Using ML model confidence: {base_confidence}")
        else:
            # Fallback to volatility-based confidence
            base_confidence = min(0.9, max(0.3, 1.0 - volatility * 10))
            logger.info(f"Using volatility-based confidence: {base_confidence}")
        
        data_quality_factor = min(1.0, len(stock_data) / 50)  # More data = higher confidence
        
        confidence_scores = {
            'open': round(base_confidence * 0.9 * data_quality_factor, 2),
            'high': round(base_confidence * 0.8 * data_quality_factor, 2),
            'low': round(base_confidence * 0.8 * data_quality_factor, 2),
            'close': round(base_confidence * 0.95 * data_quality_factor, 2)
        }
        
        # Get the last candle timestamp for future predictions
        try:
            # Ensure the index is datetime
            if not hasattr(stock_data.index, 'to_pydatetime'):
                # If index is not datetime, try to convert it
                import pandas as pd
                if 'Date' in stock_data.columns:
                    last_date = pd.to_datetime(stock_data['Date'].iloc[-1])
                else:
                    # Use current date as fallback
                    last_date = datetime.now()
            else:
                # Index is already datetime
                last_date = stock_data.index[-1]
            
            # Convert to ISO format
            if hasattr(last_date, 'isoformat'):
                last_candle_timestamp = last_date.isoformat()
            elif hasattr(last_date, 'strftime'):
                last_candle_timestamp = last_date.strftime('%Y-%m-%dT%H:%M:%S')
            else:
                # Fallback to current time
                last_candle_timestamp = datetime.now().isoformat()
                
        except Exception as e:
            logger.warning(f"Could not parse last candle timestamp: {e}")
            last_candle_timestamp = datetime.now().isoformat()
        
        # Helper function to convert numpy types to Python native types
        def convert_numpy_types(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {key: convert_numpy_types(value) for key, value in obj.items()}
            elif isinstance(obj, list):
                return [convert_numpy_types(item) for item in obj]
            else:
                return obj
        
        # Prepare response with numpy conversion
        response = {
            'status': 'success',
            'predictions': convert_numpy_types(predictions),
            'confidence_scores': convert_numpy_types(confidence_scores),
            'predicted_changes_pct': convert_numpy_types(predicted_changes),
            'candle_analysis': convert_numpy_types(candle_analysis),
            'current_price': float(current_price),
            'last_candle_timestamp': last_candle_timestamp,
            'prediction_summary': {
                'trend_direction': trend_direction,
                'total_change_pct': float(total_change_pct),
                'avg_confidence': float(np.mean(list(confidence_scores.values()))),
                'volatility_forecast': float(avg_volatility)
            },
            'symbol': request.symbol.upper(),
            'interval': request.interval,
            'num_candles_requested': request.num_candles,
            'data_points_used': len(stock_data),
            'prediction_time': datetime.now().isoformat(),
            'processing_time_seconds': float(time.time() - start_time),
            'method': 'ml_model_with_ohlc_generation'
        }
        
        total_time = time.time() - start_time
        logger.info(f"OHLC prediction completed successfully in {total_time:.2f}s")
        
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"OHLC prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)