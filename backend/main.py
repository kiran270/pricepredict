from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import time
import asyncio
from datetime import datetime

from data.stock_fetcher import StockDataFetcher
from utils.technical_indicators import TechnicalIndicators
from utils.order_flow_analyzer import OrderFlowAnalyzer
from utils.binary_trade_analyzer import BinaryTradeAnalyzer
from ml_models.predictor import StockPredictor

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
predictor = StockPredictor()


class PredictionRequest(BaseModel):
    symbol: str
    interval: Optional[str] = "1d"  # 1d, 1h, 2h, 5h, 1wk, 1mo

class PredictionResponse(BaseModel):
    symbol: str
    prediction_type: str
    direction: str
    predicted_price: float
    confidence: float
    current_price: float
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
        if request.interval == "1h":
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
        
        # Calculate target prices based on technical analysis only
        logger.info(f"Calculating target prices for interval: {request.interval}")
        from utils.target_price_calculator import TargetPriceCalculator
        # Use the ML predictor to get comprehensive prediction with trading metrics
        prediction_result = predictor.predict(stock_data, indicators, "xgboost", request.interval, request.symbol)
        
        # The predictor already calculates target prices with disagreement detection
        # No need to recalculate here
        logger.info(f"Prediction result target time: {prediction_result.get('prediction_target_time')}")
        
        # The predictor already calculates accurate candle close times based on last data timestamp
        # No need to override here - let the predictor's calculation stand
        
        # Get order flow analysis
        order_flow_analysis = order_flow_analyzer.analyze_order_flow(stock_data)
        
        # Get binary trade analysis
        logger.info(f"Generating binary trade analysis for {request.symbol}")
        binary_trade_analysis = binary_trade_analyzer.analyze_binary_trade(
            stock_data, indicators, prediction_result["direction"], 
            prediction_result["confidence"], request.interval
        )
        logger.info(f"Binary trade analysis generated: {binary_trade_analysis is not None}")
        if binary_trade_analysis:
            logger.info(f"Binary trade recommendation: {binary_trade_analysis.get('recommendation')}")
        
        # Prepare optimized chart data - show last 20 candles for clean view
        chart_limit = 20
        chart_data = {
            "ohlc": stock_data.tail(chart_limit).to_dict('records'),
            "indicators": indicators.tail(chart_limit).to_dict('records')
        }
        
        total_time = time.time() - start_time
        logger.info(f"Prediction completed in {total_time:.2f}s")
        
        # Determine prediction type based on interval and market status
        region = 'IN' if (request.symbol.endswith('.NS') or request.symbol.endswith('.BO')) else 'US'
        is_market_open = stock_fetcher._is_market_hours(request.symbol)
        
        # Set prediction type based on selected interval
        if request.interval == "1h":
            prediction_type = "Next Hour" if is_market_open else "Next Trading Hour"
        elif request.interval == "1d":
            prediction_type = "Next Trading Day" if is_market_open else "Next Day"
        elif request.interval == "1wk":
            prediction_type = "Next Week"
        else:
            prediction_type = "Next Period"
        
        # Prepare response focused on target prices
        current_price = float(stock_data['Close'].iloc[-1])
        predicted_price = prediction_result.get("predicted_price", current_price)
        price_change_pct = ((predicted_price - current_price) / current_price) * 100
        
        # CONSISTENCY CHECK: Ensure direction matches target prices
        target_prices = prediction_result.get("target_prices", {})
        direction = prediction_result["direction"]
        
        logger.info(f"MAIN.PY CONSISTENCY CHECK: Starting with direction={direction}, target_prices keys={list(target_prices.keys()) if isinstance(target_prices, dict) else 'not dict'}")
        
        # Check for technical disagreement first - it's nested inside target_prices['target_prices']
        if isinstance(target_prices, dict) and 'target_prices' in target_prices:
            inner_targets = target_prices['target_prices']
            logger.info(f"MAIN.PY: Found inner targets with keys: {list(inner_targets.keys()) if isinstance(inner_targets, dict) else 'not dict'}")
            if isinstance(inner_targets, dict) and 'technical_disagreement' in inner_targets:
                disagreement_info = inner_targets['technical_disagreement']
                disagreement_ratio = disagreement_info.get('disagreement_ratio', 0)
                technical_direction = disagreement_info.get('technical_direction', direction)
                
                logger.warning(f"TECHNICAL DISAGREEMENT DETECTED: {disagreement_ratio:.1%} of indicators suggest {technical_direction}")
                
                # If disagreement is very strong (>90%), trust technical analysis over ML
                if disagreement_ratio > 0.9:
                    logger.warning(f"Very strong disagreement ({disagreement_ratio:.1%}) - switching to technical direction: {technical_direction}")
                    direction = technical_direction
                    
                    # Recalculate target prices for the corrected direction
                    from utils.target_price_calculator import TargetPriceCalculator
                    target_calc = TargetPriceCalculator()
                    corrected_targets = target_calc._get_default_targets(current_price, technical_direction)
                    prediction_result["target_prices"]["target_prices"] = corrected_targets
                    
                    # Update predicted price to match corrected direction
                    if technical_direction == "UP":
                        predicted_price = max(predicted_price, corrected_targets['conservative']['price'])
                    else:
                        predicted_price = min(predicted_price, corrected_targets['conservative']['price'])
                    price_change_pct = ((predicted_price - current_price) / current_price) * 100
        
        if isinstance(target_prices, dict) and 'target_prices' in target_prices:
            targets = target_prices['target_prices']
            if 'conservative' in targets:
                conservative_price = targets['conservative'].get('price', current_price)
                
                # ENHANCED CONSISTENCY CHECK - Check ALL targets, not just conservative
                all_targets_consistent = True
                inconsistent_targets = []
                
                for target_type, target_data in targets.items():
                    if target_type != 'technical_disagreement':
                        target_price = target_data.get('price', current_price)
                        
                        # Check if this target is inconsistent with the direction
                        if direction == "UP" and target_price < current_price:
                            all_targets_consistent = False
                            inconsistent_targets.append(f"{target_type}: {target_price:.2f} (should be > {current_price:.2f})")
                        elif direction == "DOWN" and target_price > current_price:
                            all_targets_consistent = False
                            inconsistent_targets.append(f"{target_type}: {target_price:.2f} (should be < {current_price:.2f})")
                
                # If ANY target is inconsistent, fix ALL targets
                if not all_targets_consistent:
                    logger.warning(f"INCONSISTENCY DETECTED: {direction} direction but some targets are inconsistent:")
                    for inconsistent in inconsistent_targets:
                        logger.warning(f"  - {inconsistent}")
                    logger.warning(f"Fixing ALL target prices to match {direction} direction")
                    
                    # Fix target prices to be consistent with direction
                    from utils.target_price_calculator import TargetPriceCalculator
                    target_calc = TargetPriceCalculator()
                    corrected_targets = target_calc._get_default_targets(current_price, direction)
                    
                    # Update the target prices in the prediction result
                    prediction_result["target_prices"]["target_prices"] = corrected_targets
                    
                    # Update conservative price for further checks
                    conservative_price = corrected_targets['conservative']['price']
                    logger.warning(f"Corrected targets: conservative={conservative_price:.2f}, direction={direction}")
                
                # LEGACY CHECK - Keep the original logic as backup
                elif direction == "UP" and conservative_price < current_price:
                    logger.warning(f"LEGACY INCONSISTENCY DETECTED: UP direction but conservative target ({conservative_price:.2f}) < current ({current_price:.2f})")
                    logger.warning(f"Fixing target prices to match UP direction")
                    
                    # Fix target prices to be consistent with UP direction
                    from utils.target_price_calculator import TargetPriceCalculator
                    target_calc = TargetPriceCalculator()
                    corrected_targets = target_calc._get_default_targets(current_price, "UP")
                    
                    # Update the target prices in the prediction result
                    prediction_result["target_prices"]["target_prices"] = corrected_targets
                    
                    # Update conservative price for further checks
                    conservative_price = corrected_targets['conservative']['price']
                        
                elif direction == "DOWN" and conservative_price > current_price:
                    logger.warning(f"LEGACY INCONSISTENCY DETECTED: DOWN direction but conservative target ({conservative_price:.2f}) > current ({current_price:.2f})")
                    logger.warning(f"Fixing target prices to match DOWN direction")
                    
                    # Fix target prices to be consistent with DOWN direction
                    from utils.target_price_calculator import TargetPriceCalculator
                    target_calc = TargetPriceCalculator()
                    corrected_targets = target_calc._get_default_targets(current_price, "DOWN")
                    
                    # Update the target prices in the prediction result
                    prediction_result["target_prices"]["target_prices"] = corrected_targets
                    
                    # Update conservative price for further checks
                    conservative_price = corrected_targets['conservative']['price']
                
                # Ensure predicted price is also consistent with direction
                if direction == "UP" and predicted_price < current_price:
                    logger.warning(f"Adjusting predicted price to match UP direction")
                    predicted_price = conservative_price
                    price_change_pct = ((predicted_price - current_price) / current_price) * 100
                elif direction == "DOWN" and predicted_price > current_price:
                    logger.warning(f"Adjusting predicted price to match DOWN direction")
                    predicted_price = conservative_price
                    price_change_pct = ((predicted_price - current_price) / current_price) * 100
        
        response_data = {
            "symbol": request.symbol.upper(),
            "analysis_type": "Technical Analysis",
            "direction": direction,  # Use the potentially corrected direction
            "confidence": prediction_result["confidence"],
            "current_price": current_price,
            "predicted_price": predicted_price,
            "price_change_pct": round(price_change_pct, 2),  # Add price change percentage
            "technical_indicators": indicators.iloc[-1].to_dict(),
            "chart_data": chart_data,
            "order_flow_analysis": order_flow_analysis,
            "binary_trade_analysis": binary_trade_analysis,  # Add binary trade analysis
            "target_prices": prediction_result["target_prices"],
            "trading_metrics": prediction_result.get("trading_metrics"),  # Include trading metrics
            "interval": prediction_result.get("interval", request.interval),
            # Add required fields for compatibility
            "prediction_type": "Technical Analysis",
            # Add timing fields
            "prediction_target_date": prediction_result.get("prediction_target_date"),
            "prediction_target_time": prediction_result.get("prediction_target_time"),
            "prediction_target_datetime": prediction_result.get("prediction_target_datetime"),
            "hours_remaining": prediction_result.get("hours_remaining"),
            "minutes_remaining": prediction_result.get("minutes_remaining")
        }
        
        # FINAL VALIDATION - Last chance to catch any inconsistencies before sending response
        final_targets = response_data["target_prices"].get("target_prices", {})
        final_direction = response_data["direction"]
        final_current = response_data["current_price"]
        
        final_inconsistency_found = False
        for target_type, target_data in final_targets.items():
            if target_type != 'technical_disagreement':
                target_price = target_data.get('price', final_current)
                
                if final_direction == "UP" and target_price < final_current:
                    final_inconsistency_found = True
                    logger.error(f"FINAL VALIDATION FAILED: UP direction but {target_type} target ({target_price:.2f}) < current ({final_current:.2f})")
                elif final_direction == "DOWN" and target_price > final_current:
                    final_inconsistency_found = True
                    logger.error(f"FINAL VALIDATION FAILED: DOWN direction but {target_type} target ({target_price:.2f}) > current ({final_current:.2f})")
        
        if final_inconsistency_found:
            logger.error(f"EMERGENCY FIX: Applying default targets for {final_direction} direction")
            from utils.target_price_calculator import TargetPriceCalculator
            target_calc = TargetPriceCalculator()
            emergency_targets = target_calc._get_default_targets(final_current, final_direction)
            response_data["target_prices"]["target_prices"] = emergency_targets
            logger.error(f"Emergency targets applied: {emergency_targets}")
        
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
        
        # Clear predictor caches
        predictor_model_count = len(predictor.models)
        predictor_cache_count = len(predictor.model_cache)
        predictor_prediction_count = len(predictor.prediction_cache)
        
        predictor.models.clear()  # Clear trained models
        predictor.model_cache.clear()  # Clear feature cache
        predictor.prediction_cache.clear()  # Clear prediction cache
        
        logger.info(f"Caches cleared: Stock({stock_cache_count}), Predictor Models({predictor_model_count}), Feature Cache({predictor_cache_count}), Prediction Cache({predictor_prediction_count})")
        
        return {
            "message": "All caches cleared successfully", 
            "status": "success",
            "cleared": {
                "stock_cache": stock_cache_count,
                "predictor_models": predictor_model_count,
                "feature_cache": predictor_cache_count,
                "prediction_cache": predictor_prediction_count
            }
        }
    except Exception as e:
        logger.error(f"Cache clear error: {str(e)}")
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)