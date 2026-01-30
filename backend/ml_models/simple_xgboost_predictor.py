import pandas as pd
import numpy as np
import xgboost as xgb
from typing import Dict, Any
import logging
import hashlib
import time
from datetime import datetime, timedelta
import pytz

logger = logging.getLogger(__name__)

class SimpleXGBoostPredictor:
    """
    Simplified XGBoost predictor focused purely on ML predictions
    """
    
    def __init__(self):
        self.models = {}
        self.prediction_cache = {}
        self.cache_ttl = 300  # 5 minute cache
        
    def predict(self, stock_data: pd.DataFrame, indicators: pd.DataFrame, 
                model_type: str = "xgboost", interval: str = "1d", symbol: str = "unknown") -> Dict[str, Any]:
        """
        Simple XGBoost prediction without complex technical overlays
        """
        try:
            start_time = time.time()
            logger.info(f"Simple XGBoost prediction for {symbol} ({interval})")
            
            # Cache key
            data_hash = hashlib.md5(pd.util.hash_pandas_object(stock_data.tail(5)).values.tobytes()).hexdigest()[:8]
            cache_key = f"{symbol}_{interval}_{data_hash}"
            
            # Check cache
            if cache_key in self.prediction_cache:
                cache_time, cached_result = self.prediction_cache[cache_key]
                if time.time() - cache_time < self.cache_ttl:
                    logger.info(f"Using cached prediction for {symbol}")
                    return cached_result
            
            # Prepare features for XGBoost
            features = self._prepare_xgboost_features(stock_data, indicators)
            
            if features.empty:
                raise ValueError("No features available for XGBoost prediction")
            
            # Train XGBoost models if not available
            if interval not in self.models:
                logger.info(f"Training XGBoost models for {interval}")
                self._train_xgboost_models(features, interval)
            
            # Get current price and make XGBoost predictions
            current_price = float(stock_data['Close'].iloc[-1])
            
            # XGBoost predictions only
            model_info = self.models[interval]
            latest_features = features.iloc[-1:].copy()
            
            # Ensure feature compatibility
            trained_features = model_info['feature_columns']
            
            # Fill any missing features with neutral values
            for col in trained_features:
                if col not in latest_features.columns:
                    if 'RSI' in col:
                        latest_features[col] = 50
                    elif 'Volume' in col:
                        latest_features[col] = features['Volume'].iloc[-1] if 'Volume' in features.columns else 1000
                    else:
                        latest_features[col] = 0
            
            # Reorder features to match training
            latest_features = latest_features[trained_features]
            
            # Make XGBoost predictions
            predicted_price = model_info['price_model'].predict(latest_features)[0]
            direction_prob = model_info['direction_model'].predict_proba(latest_features)[0][1]
            direction = "UP" if direction_prob > 0.5 else "DOWN"
            confidence = max(direction_prob, 1 - direction_prob)
            
            # Ensure reasonable predictions
            predicted_price = float(predicted_price)
            confidence = float(max(0.5, min(0.9, confidence)))  # Clamp confidence
            
            # Simple target price calculation based on XGBoost prediction
            target_prices = self._calculate_simple_targets(current_price, predicted_price, direction, confidence)
            
            # Calculate technical score from XGBoost features
            technical_score, score_breakdown, scenario = self._calculate_xgboost_score(latest_features, indicators.iloc[-1])
            
            # Calculate timing
            prediction_timing = self._calculate_prediction_timing(stock_data, interval)
            
            result = {
                "predicted_price": float(predicted_price),
                "direction": direction,
                "confidence": float(confidence),
                "model_used": "xgboost_simple",
                "current_price": float(current_price),
                "last_candle_close": float(stock_data['Close'].iloc[-2]) if len(stock_data) > 1 else float(current_price),
                "price_change_pct": float(((predicted_price - current_price) / current_price) * 100),
                "interval": interval,
                "target_prices": self._ensure_json_serializable(target_prices),
                "trading_metrics": {
                    "technicalScore": int(technical_score),
                    "scoreBreakdown": score_breakdown,
                    "scenario": scenario,
                    "volumeScore": max(0, min(100, int((score_breakdown.get('volume', 0) + 10) * 5))),  # Scale to 0-100
                    "momentumScore": max(0, min(100, int((score_breakdown.get('momentum', 0) + 10) * 5))),  # Scale to 0-100
                    "rsiScore": max(0, min(100, int((score_breakdown.get('rsi', 0) + 10) * 5))),  # Scale to 0-100
                    "macdScore": max(0, min(100, int((score_breakdown.get('macd', 0) + 10) * 5))),  # Scale to 0-100
                    "volatilityScore": max(0, min(100, int(abs(score_breakdown.get('bollinger', 0)) * 10))),  # Scale to 0-100
                    "riskLevel": "High" if technical_score < 30 else "Medium" if technical_score < 70 else "Low",
                    "positionSize": min(0.1, max(0.02, technical_score / 1000)),
                    "stopLoss": 0.05 if technical_score < 50 else 0.03,
                    "takeProfit": 0.08 if technical_score > 70 else 0.05,
                    "riskReward": 1.6 if technical_score > 70 else 1.0
                },
                **self._ensure_json_serializable(prediction_timing)
            }
            
            # Cache result
            self.prediction_cache[cache_key] = (time.time(), result)
            
            logger.info(f"XGBoost prediction completed in {time.time() - start_time:.3f}s")
            return result
            
        except Exception as e:
            logger.error(f"XGBoost prediction error: {str(e)}")
            raise
    
    def _prepare_xgboost_features(self, stock_data: pd.DataFrame, indicators: pd.DataFrame) -> pd.DataFrame:
        """
        Prepare clean features for XGBoost with robust data handling
        """
        try:
            features = pd.DataFrame(index=stock_data.index)
            
            # Price features (these should always be available)
            features['Close'] = stock_data['Close']
            features['Volume'] = stock_data['Volume']
            features['High_Low_Ratio'] = stock_data['High'] / stock_data['Low']
            features['Close_Open_Ratio'] = stock_data['Close'] / stock_data['Open']
            
            # Price changes
            features['Price_Change_1d'] = stock_data['Close'].pct_change(1)
            features['Price_Change_3d'] = stock_data['Close'].pct_change(3)
            features['Price_Change_5d'] = stock_data['Close'].pct_change(5)
            
            # Volume features
            features['Volume_Change_1d'] = stock_data['Volume'].pct_change(1)
            features['Volume_MA_10'] = stock_data['Volume'].rolling(10).mean()
            features['Volume_Ratio'] = stock_data['Volume'] / features['Volume_MA_10']
            
            # Key technical indicators with robust handling
            key_indicators = ['RSI', 'MACD', 'MACD_Signal', 'EMA_20', 'EMA_50', 
                            'BB_Upper', 'BB_Lower', 'BB_Middle', 'ATR', 'ADX']
            
            for indicator in key_indicators:
                if indicator in indicators.columns:
                    features[indicator] = indicators[indicator]
                else:
                    # Fill missing indicators with neutral values
                    if indicator == 'RSI':
                        features[indicator] = 50
                    elif 'EMA' in indicator or 'BB' in indicator:
                        features[indicator] = stock_data['Close']
                    else:
                        features[indicator] = 0
            
            # Derived features with safe division
            if 'BB_Upper' in features.columns and 'BB_Lower' in features.columns:
                bb_range = features['BB_Upper'] - features['BB_Lower']
                # Avoid division by zero
                bb_range = bb_range.replace(0, 1e-8)
                features['BB_Position'] = (features['Close'] - features['BB_Lower']) / bb_range
                features['BB_Width'] = bb_range / features['Close']
            
            if 'EMA_20' in features.columns and 'EMA_50' in features.columns:
                # Avoid division by zero
                ema_50_safe = features['EMA_50'].replace(0, 1e-8)
                ema_20_safe = features['EMA_20'].replace(0, 1e-8)
                features['EMA_Ratio'] = features['EMA_20'] / ema_50_safe
                features['Price_EMA20_Ratio'] = features['Close'] / ema_20_safe
            
            # More robust data cleaning
            # Replace infinite values with 0
            features = features.replace([np.inf, -np.inf], 0)
            
            # Forward fill then backward fill
            features = features.ffill().bfill()
            
            # Fill any remaining NaN with neutral values
            for col in features.columns:
                if features[col].isna().any():
                    if 'RSI' in col:
                        features[col] = features[col].fillna(50)
                    elif 'Ratio' in col:
                        features[col] = features[col].fillna(1.0)
                    elif 'Change' in col:
                        features[col] = features[col].fillna(0.0)
                    else:
                        features[col] = features[col].fillna(features[col].median())
            
            # Only drop rows where essential price data is missing
            essential_cols = ['Close', 'Volume', 'High_Low_Ratio', 'Close_Open_Ratio']
            features = features.dropna(subset=essential_cols)
            
            logger.info(f"Prepared {len(features.columns)} XGBoost features, {len(features)} samples")
            return features
            
        except Exception as e:
            logger.error(f"Error preparing XGBoost features: {e}")
            return pd.DataFrame()
    
    def _train_xgboost_models(self, features: pd.DataFrame, interval: str):
        """
        Train XGBoost models with available data - no minimum sample requirement
        """
        try:
            min_samples = 10  # Minimum viable samples for XGBoost (very low threshold)
            
            if len(features) < min_samples:
                raise ValueError(f"Insufficient data for XGBoost training: {len(features)} samples (need at least {min_samples})")
            
            # Prepare training data
            X = features.iloc[:-1].copy()  # All but last row
            
            # Price prediction target (next period's close)
            y_price = features['Close'].shift(-1).iloc[:-1]
            
            # Direction prediction target
            price_change = features['Close'].pct_change().shift(-1).iloc[:-1]
            y_direction = (price_change > 0).astype(int)
            
            # Remove any remaining NaN
            valid_idx = ~(y_price.isna() | y_direction.isna())
            X = X[valid_idx]
            y_price = y_price[valid_idx]
            y_direction = y_direction[valid_idx]
            
            if len(X) < min_samples:
                raise ValueError(f"Insufficient valid training data: {len(X)} samples (need at least {min_samples})")
            
            # Adjust XGBoost parameters based on available data
            n_estimators = min(100, max(10, len(X) // 2))  # Scale estimators with data size
            max_depth = min(6, max(3, len(X) // 20))  # Scale depth with data size
            
            # Train price prediction model
            price_model = xgb.XGBRegressor(
                n_estimators=n_estimators,
                max_depth=max_depth,
                learning_rate=0.1,
                random_state=42,
                n_jobs=-1
            )
            price_model.fit(X, y_price)
            
            # Train direction prediction model
            direction_model = xgb.XGBClassifier(
                n_estimators=n_estimators,
                max_depth=max_depth,
                learning_rate=0.1,
                random_state=42,
                n_jobs=-1
            )
            direction_model.fit(X, y_direction)
            
            # Store models
            self.models[interval] = {
                'price_model': price_model,
                'direction_model': direction_model,
                'feature_columns': list(X.columns),
                'trained_at': time.time(),
                'model_type': 'xgboost'
            }
            
            logger.info(f"XGBoost models trained for {interval} with {len(X)} samples")
            
        except Exception as e:
            logger.error(f"XGBoost training failed: {e}")
            raise  # Re-raise the error instead of using fallbacks
    
    def _calculate_xgboost_score(self, features: pd.DataFrame, indicators: pd.Series) -> tuple:
        """
        Calculate technical score with detailed breakdown based on XGBoost features
        """
        try:
            breakdown = {}
            
            # RSI contribution (0-15 points)
            rsi = indicators.get('RSI', 50)
            if rsi < 25:
                breakdown['rsi'] = 15  # Very oversold - bullish
            elif rsi < 35:
                breakdown['rsi'] = 10  # Oversold - bullish
            elif rsi > 75:
                breakdown['rsi'] = -10  # Very overbought - bearish
            elif rsi > 65:
                breakdown['rsi'] = -5  # Overbought - bearish
            elif 40 <= rsi <= 60:
                breakdown['rsi'] = 5  # Neutral zone
            else:
                breakdown['rsi'] = 2
            
            # MACD contribution (0-10 points)
            macd = indicators.get('MACD', 0)
            macd_signal = indicators.get('MACD_Signal', 0)
            if macd > macd_signal and macd > 0:
                breakdown['macd'] = 10  # Bullish crossover above zero
            elif macd > macd_signal:
                breakdown['macd'] = 6  # Bullish crossover
            elif macd < macd_signal and macd < 0:
                breakdown['macd'] = -8  # Bearish crossover below zero
            else:
                breakdown['macd'] = -4
            
            # EMA Trend (0-8 points)
            if 'Price_EMA20_Ratio' in features.columns:
                ema_ratio = features['Price_EMA20_Ratio'].iloc[0]
                if ema_ratio > 1.05:
                    breakdown['ema'] = 8  # Strong uptrend
                elif ema_ratio > 1.02:
                    breakdown['ema'] = 5  # Uptrend
                elif ema_ratio < 0.95:
                    breakdown['ema'] = -6  # Strong downtrend
                elif ema_ratio < 0.98:
                    breakdown['ema'] = -3  # Downtrend
                else:
                    breakdown['ema'] = 2  # Neutral
            else:
                breakdown['ema'] = 0
            
            # Volume contribution (0-6 points)
            if 'Volume_Ratio' in features.columns:
                vol_ratio = features['Volume_Ratio'].iloc[0]
                if vol_ratio > 2.0:
                    breakdown['volume'] = 6  # Very high volume
                elif vol_ratio > 1.5:
                    breakdown['volume'] = 4  # High volume
                elif vol_ratio < 0.5:
                    breakdown['volume'] = -3  # Low volume
                else:
                    breakdown['volume'] = 2  # Normal volume
            else:
                breakdown['volume'] = 0
            
            # Bollinger Bands contribution (0-8 points)
            if 'BB_Position' in features.columns:
                bb_pos = features['BB_Position'].iloc[0]
                if bb_pos < 0.1:
                    breakdown['bollinger'] = 8  # Very oversold
                elif bb_pos < 0.2:
                    breakdown['bollinger'] = 5  # Oversold
                elif bb_pos > 0.9:
                    breakdown['bollinger'] = -8  # Very overbought
                elif bb_pos > 0.8:
                    breakdown['bollinger'] = -5  # Overbought
                else:
                    breakdown['bollinger'] = 2  # Normal
            else:
                breakdown['bollinger'] = 0
            
            # Price momentum (0-6 points)
            if 'Price_Change_1d' in features.columns:
                price_change = features['Price_Change_1d'].iloc[0]
                if price_change > 0.03:  # >3% gain
                    breakdown['momentum'] = 6
                elif price_change > 0.01:  # >1% gain
                    breakdown['momentum'] = 3
                elif price_change < -0.03:  # >3% loss
                    breakdown['momentum'] = -6
                elif price_change < -0.01:  # >1% loss
                    breakdown['momentum'] = -3
                else:
                    breakdown['momentum'] = 1
            else:
                breakdown['momentum'] = 0
            
            # ADX trend strength (0-5 points)
            adx = indicators.get('ADX', 25)
            if adx > 40:
                breakdown['adx'] = 5  # Strong trend
            elif adx > 25:
                breakdown['adx'] = 3  # Moderate trend
            else:
                breakdown['adx'] = 1  # Weak trend
            
            # ATR volatility (0-4 points)
            atr = indicators.get('ATR', 0)
            close_price = indicators.get('Close', 100)
            if atr and close_price:
                volatility_pct = (atr / close_price) * 100
                if volatility_pct < 1.5:
                    breakdown['volatility'] = 4  # Low volatility - stable
                elif volatility_pct < 3.0:
                    breakdown['volatility'] = 2  # Medium volatility
                else:
                    breakdown['volatility'] = -2  # High volatility - risky
            else:
                breakdown['volatility'] = 0
            
            # Calculate total score
            total_score = sum(breakdown.values()) + 50  # Base score of 50
            total_score = max(0, min(100, total_score))
            
            # Determine scenario type
            scenario = self._classify_scenario(breakdown, indicators, total_score)
            
            return total_score, breakdown, scenario
            
        except Exception as e:
            logger.error(f"Error calculating XGBoost score: {e}")
            return 50, {'error': 0}, 'Unknown'
    
    def _classify_scenario(self, breakdown: dict, indicators: pd.Series, total_score: int) -> str:
        """
        Classify the scenario based on indicator breakdown and score
        """
        try:
            rsi = indicators.get('RSI', 50)
            macd = indicators.get('MACD', 0)
            macd_signal = indicators.get('MACD_Signal', 0)
            
            # Get key breakdown values
            rsi_score = breakdown.get('rsi', 0)
            macd_score = breakdown.get('macd', 0)
            bollinger_score = breakdown.get('bollinger', 0)
            momentum_score = breakdown.get('momentum', 0)
            ema_score = breakdown.get('ema', 0)
            
            # Debug logging
            logger.info(f"Scenario classification - Score: {total_score}, RSI: {rsi}, RSI_score: {rsi_score}, MACD_score: {macd_score}, Bollinger_score: {bollinger_score}")
            
            # Score 70+ Analysis
            if total_score >= 70:
                # Scenario 1: "Yet to Rally" - High score from oversold conditions
                if (rsi < 35 and rsi_score >= 10) or (bollinger_score >= 5):
                    return "Yet to Rally"
                # Scenario 2: "Already Rallying" - High score from momentum
                elif (momentum_score >= 3 and ema_score >= 5) or (macd_score >= 6):
                    return "Already Rallying"
                else:
                    return "Strong Bullish"
            
            # Score 60-69 Analysis  
            elif total_score >= 60:
                # Mixed signals or early recovery
                if rsi_score >= 5 and macd_score >= 6:
                    return "Early Recovery"
                elif abs(rsi_score) <= 5 and abs(macd_score) <= 5:
                    return "Mixed Signals"
                else:
                    return "Consolidation"
            
            # Score 50-59 Analysis
            elif total_score >= 50:
                return "Neutral"
            
            # Score 30-49 Analysis
            elif total_score >= 30:
                # Determine if it's a falling knife or oversold bounce opportunity
                if rsi < 30 and rsi_score >= 10:
                    return "Oversold Bounce"
                elif momentum_score <= -3 or macd_score <= -4:
                    return "Falling Knife"
                else:
                    return "Weak Bearish"
            
            # Score <30 Analysis
            else:
                if rsi < 25 and bollinger_score >= 5:
                    return "Deep Oversold"
                elif momentum_score <= -6 or (macd_score <= -8 and ema_score <= -6):
                    return "Active Downtrend"
                else:
                    return "High Risk"
                    
        except Exception as e:
            logger.error(f"Error classifying scenario: {e}")
            return "Unknown"
            return "Unknown"
    
    def _calculate_prediction_timing(self, stock_data: pd.DataFrame, interval: str) -> Dict:
        """
        Calculate prediction timing information
        """
        try:
            current_time = datetime.now(pytz.UTC)
            
            # Simple timing calculation
            if interval == "1h":
                next_time = current_time.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
                timeframe = "Next Hour"
            elif interval == "1d":
                next_time = current_time.replace(hour=15, minute=30, second=0, microsecond=0) + timedelta(days=1)
                timeframe = "Next Trading Day"
            elif interval == "1wk":
                days_ahead = (4 - current_time.weekday()) % 7 or 7  # Next Friday
                next_time = current_time + timedelta(days=days_ahead)
                next_time = next_time.replace(hour=15, minute=30, second=0, microsecond=0)
                timeframe = "Next Week"
            else:
                next_time = current_time + timedelta(days=1)
                timeframe = "Next Period"
            
            time_remaining = next_time - current_time
            hours_remaining = max(0, int(time_remaining.total_seconds() / 3600))
            minutes_remaining = max(0, int((time_remaining.total_seconds() % 3600) / 60))
            
            return {
                "prediction_timeframe": timeframe,
                "prediction_target_date": next_time.strftime("%Y-%m-%d"),
                "prediction_target_time": next_time.strftime("%H:%M UTC"),
                "prediction_target_datetime": next_time.isoformat(),
                "hours_remaining": hours_remaining,
                "minutes_remaining": minutes_remaining
            }
            
        except Exception as e:
            logger.error(f"Error calculating timing: {e}")
            return {
                "prediction_timeframe": "Unknown",
                "hours_remaining": 0,
                "minutes_remaining": 0
            }    

    def _ensure_json_serializable(self, obj):
        """Ensure all values are JSON serializable"""
        if isinstance(obj, dict):
            return {key: self._ensure_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._ensure_json_serializable(item) for item in obj]
        elif isinstance(obj, (np.integer, np.int32, np.int64)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float32, np.float64)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif hasattr(obj, 'item'):  # numpy scalar
            return obj.item()
        else:
            return obj
    
    def _statistical_prediction(self, features: pd.DataFrame, current_price: float) -> tuple:
        """
        Make prediction using statistical model
        """
        try:
            # Get recent price changes
            recent_returns = features['Close'].pct_change().dropna()
            
            if len(recent_returns) < 5:
                return self._default_prediction(features, current_price)
            
            # Calculate trend
            recent_trend = recent_returns.tail(5).mean()
            volatility = recent_returns.std()
            
            # Predict next price based on trend
            predicted_change = recent_trend * 0.7  # Dampen the trend
            predicted_price = current_price * (1 + predicted_change)
            
            # Determine direction and confidence
            direction = "UP" if predicted_change > 0 else "DOWN"
            confidence = min(0.8, 0.5 + abs(predicted_change) * 10)  # Higher change = higher confidence
            
            return predicted_price, direction, confidence
            
        except Exception as e:
            logger.error(f"Error in statistical prediction: {e}")
            return self._default_prediction(features, current_price)
    
    def _default_prediction(self, features: pd.DataFrame, current_price: float) -> tuple:
        """
        Default prediction when all else fails
        """
        try:
            # Simple momentum-based prediction
            if len(features) >= 3:
                recent_prices = features['Close'].tail(3)
                price_change = (recent_prices.iloc[-1] - recent_prices.iloc[0]) / recent_prices.iloc[0]
                
                # Predict small continuation of trend
                predicted_change = price_change * 0.3  # Very conservative
                predicted_price = current_price * (1 + predicted_change)
                
                direction = "UP" if predicted_change > 0 else "DOWN"
                confidence = 0.55  # Low confidence for default model
            else:
                # Minimal prediction - slight upward bias
                predicted_price = current_price * 1.01
                direction = "UP"
                confidence = 0.52
            
            return predicted_price, direction, confidence
            
        except Exception as e:
            logger.error(f"Error in default prediction: {e}")
            # Last resort - no change prediction
            return current_price, "UP", 0.51 
   
    def _calculate_simple_targets(self, current_price: float, predicted_price: float, 
                                direction: str, confidence: float) -> Dict:
        """
        Simple target calculation based on XGBoost prediction with realistic limits
        """
        try:
            # Calculate the predicted change but limit it to reasonable ranges
            predicted_change = (predicted_price - current_price) / current_price
            
            # Limit predicted change to reasonable ranges
            max_change = 0.15  # Maximum 15% change
            predicted_change = max(-max_change, min(max_change, predicted_change))
            
            # Conservative target (30% of predicted move, minimum 1%)
            conservative_change = predicted_change * 0.3
            if direction == "UP":
                conservative_change = max(0.01, conservative_change)  # At least 1% up
            else:
                conservative_change = min(-0.01, conservative_change)  # At least 1% down
            
            conservative_price = current_price * (1 + conservative_change)
            
            # Moderate target (60% of predicted move, minimum 2%)
            moderate_change = predicted_change * 0.6
            if direction == "UP":
                moderate_change = max(0.02, moderate_change)  # At least 2% up
            else:
                moderate_change = min(-0.02, moderate_change)  # At least 2% down
            
            moderate_price = current_price * (1 + moderate_change)
            
            # Ensure targets don't exceed reasonable limits
            if direction == "UP":
                conservative_price = min(conservative_price, current_price * 1.08)  # Max 8% up
                moderate_price = min(moderate_price, current_price * 1.15)  # Max 15% up
            else:
                conservative_price = max(conservative_price, current_price * 0.92)  # Max 8% down
                moderate_price = max(moderate_price, current_price * 0.85)  # Max 15% down
            
            return {
                "target_prices": {
                    "conservative": {
                        "price": float(conservative_price),
                        "probability": min(0.85, 0.6 + confidence * 0.25),
                        "distance_pct": ((conservative_price - current_price) / current_price) * 100,
                        "method": "xgboost_conservative"
                    },
                    "moderate": {
                        "price": float(moderate_price),
                        "probability": min(0.75, 0.4 + confidence * 0.35),
                        "distance_pct": ((moderate_price - current_price) / current_price) * 100,
                        "method": "xgboost_moderate"
                    }
                }
            }
            
        except Exception as e:
            logger.error(f"Error calculating simple targets: {e}")
            return {"target_prices": {}}