import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import logging
from typing import Dict, List, Tuple, Any
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class OHLCPredictor:
    """
    Multi-step OHLC prediction model that predicts the next 5 candles
    """
    
    def __init__(self):
        self.models = {
            'open': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
            'high': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
            'low': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1),
            'close': RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
        }
        self.scalers = {
            'features': StandardScaler(),
            'open': StandardScaler(),
            'high': StandardScaler(),
            'low': StandardScaler(),
            'close': StandardScaler()
        }
        self.is_trained = False
        
    def create_features(self, data: pd.DataFrame, lookback: int = 20) -> pd.DataFrame:
        """
        Create features for OHLC prediction
        """
        features = pd.DataFrame()
        
        # Price-based features
        for col in ['Open', 'High', 'Low', 'Close']:
            # Lagged values
            for lag in range(1, lookback + 1):
                features[f'{col}_lag_{lag}'] = data[col].shift(lag)
            
            # Moving averages
            for window in [5, 10, 20]:
                features[f'{col}_ma_{window}'] = data[col].rolling(window).mean()
            
            # Price changes
            features[f'{col}_pct_change'] = data[col].pct_change()
            features[f'{col}_pct_change_5'] = data[col].pct_change(5)
            
        # Volume features (if available)
        if 'Volume' in data.columns:
            for lag in range(1, 6):
                features[f'Volume_lag_{lag}'] = data['Volume'].shift(lag)
            features['Volume_ma_5'] = data['Volume'].rolling(5).mean()
            features['Volume_ma_10'] = data['Volume'].rolling(10).mean()
        
        # Technical indicators
        # RSI
        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        features['RSI'] = 100 - (100 / (1 + rs))
        
        # MACD
        ema_12 = data['Close'].ewm(span=12).mean()
        ema_26 = data['Close'].ewm(span=26).mean()
        features['MACD'] = ema_12 - ema_26
        features['MACD_signal'] = features['MACD'].ewm(span=9).mean()
        
        # Bollinger Bands
        bb_ma = data['Close'].rolling(20).mean()
        bb_std = data['Close'].rolling(20).std()
        features['BB_upper'] = bb_ma + (bb_std * 2)
        features['BB_lower'] = bb_ma - (bb_std * 2)
        features['BB_position'] = (data['Close'] - bb_ma) / (bb_std * 2)
        
        # Volatility
        features['Volatility'] = data['Close'].rolling(20).std()
        features['ATR'] = self._calculate_atr(data)
        
        # Time-based features
        if hasattr(data.index, 'hour'):
            # DatetimeIndex
            features['Hour'] = data.index.hour
            features['DayOfWeek'] = data.index.dayofweek
            features['Month'] = data.index.month
        elif 'Date' in data.columns:
            # Date column
            try:
                date_col = pd.to_datetime(data['Date'])
                features['Hour'] = date_col.dt.hour
                features['DayOfWeek'] = date_col.dt.dayofweek
                features['Month'] = date_col.dt.month
            except:
                # Fallback - use simple numeric features
                features['Hour'] = 12  # Default to noon
                features['DayOfWeek'] = 2  # Default to Tuesday
                features['Month'] = 6  # Default to June
        else:
            # No datetime info available - use defaults
            features['Hour'] = 12
            features['DayOfWeek'] = 2
            features['Month'] = 6
        
        # Candle patterns
        features['Body_size'] = abs(data['Close'] - data['Open']) / data['Close']
        features['Upper_shadow'] = (data['High'] - np.maximum(data['Open'], data['Close'])) / data['Close']
        features['Lower_shadow'] = (np.minimum(data['Open'], data['Close']) - data['Low']) / data['Close']
        features['Is_green'] = (data['Close'] > data['Open']).astype(int)
        
        # Range and gap features
        features['True_range'] = np.maximum(
            data['High'] - data['Low'],
            np.maximum(
                abs(data['High'] - data['Close'].shift(1)),
                abs(data['Low'] - data['Close'].shift(1))
            )
        )
        features['Gap'] = data['Open'] - data['Close'].shift(1)
        features['Gap_pct'] = features['Gap'] / data['Close'].shift(1)
        
        return features.dropna()
    
    def _calculate_atr(self, data: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = data['High'] - data['Low']
        high_close = np.abs(data['High'] - data['Close'].shift())
        low_close = np.abs(data['Low'] - data['Close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        return true_range.rolling(period).mean()
    
    def prepare_training_data(self, data: pd.DataFrame, features: pd.DataFrame) -> Tuple[np.ndarray, Dict[str, np.ndarray]]:
        """
        Prepare training data for multi-step prediction
        """
        # Create targets for next 5 candles
        targets = {}
        for ohlc in ['Open', 'High', 'Low', 'Close']:
            target_list = []
            for step in range(1, 6):  # Next 5 candles
                shifted = data[ohlc].shift(-step)
                target_list.append(shifted.values)
            targets[ohlc.lower()] = np.column_stack(target_list)
        
        # Align features with targets - ensure same length
        min_length = min(len(features), len(targets['close']))
        X = features.iloc[:min_length].values
        
        for key in targets:
            targets[key] = targets[key][:min_length]
        
        # Remove rows with NaN values
        valid_mask = ~np.isnan(targets['close']).any(axis=1) & ~np.isnan(X).any(axis=1)
        X_clean = X[valid_mask]
        
        for key in targets:
            targets[key] = targets[key][valid_mask]
        
        return X_clean, targets
    
    def train(self, data: pd.DataFrame, features: pd.DataFrame) -> Dict[str, Any]:
        """
        Train the OHLC prediction models
        """
        try:
            logger.info("Training OHLC prediction models...")
            
            # Prepare training data
            X, targets = self.prepare_training_data(data, features)
            
            if len(X) < 30:
                logger.warning(f"Limited training data: {len(X)} samples. Using simplified approach.")
                # Use a simpler approach for limited data
                return self._train_simple_model(data, features)
            
            # Scale features
            X_scaled = self.scalers['features'].fit_transform(X)
            
            # Train models for each OHLC component
            training_scores = {}
            for ohlc in ['open', 'high', 'low', 'close']:
                logger.info(f"Training {ohlc.upper()} model...")
                
                # Scale targets
                y_scaled = self.scalers[ohlc].fit_transform(targets[ohlc])
                
                # Train model
                self.models[ohlc].fit(X_scaled, y_scaled)
                
                # Calculate training score
                score = self.models[ohlc].score(X_scaled, y_scaled)
                training_scores[ohlc] = score
                logger.info(f"{ohlc.upper()} model R² score: {score:.4f}")
            
            self.is_trained = True
            logger.info("OHLC models trained successfully")
            
            return {
                'status': 'success',
                'training_scores': training_scores,
                'training_samples': len(X),
                'features_count': X.shape[1]
            }
            
        except Exception as e:
            logger.error(f"Error training OHLC models: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _train_simple_model(self, data: pd.DataFrame, features: pd.DataFrame) -> Dict[str, Any]:
        """
        Simplified training for limited data scenarios
        """
        try:
            logger.info("Using simplified OHLC prediction approach")
            
            # Use basic statistical approach for limited data
            recent_data = data.tail(10)  # Use last 10 candles
            
            # Calculate simple statistics
            self.simple_stats = {
                'mean_change': recent_data['Close'].pct_change().mean(),
                'volatility': recent_data['Close'].pct_change().std(),
                'avg_body_size': (recent_data['Close'] - recent_data['Open']).abs().mean(),
                'avg_range': (recent_data['High'] - recent_data['Low']).mean(),
                'current_price': float(data['Close'].iloc[-1])
            }
            
            self.is_trained = True
            logger.info("Simple OHLC model ready")
            
            return {
                'status': 'success',
                'training_method': 'simple_statistical',
                'training_samples': len(recent_data),
                'features_count': 0
            }
            
        except Exception as e:
            logger.error(f"Error in simple training: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def predict_next_candles(self, data: pd.DataFrame, features: pd.DataFrame, num_candles: int = 5) -> Dict[str, Any]:
        """
        Predict the next N candles' OHLC values
        """
        try:
            if not self.is_trained:
                # Auto-train if not trained
                train_result = self.train(data, features)
                if train_result['status'] == 'error':
                    return train_result
            
            # Get the latest features - ensure we have enough data
            if len(features) == 0:
                return {'status': 'error', 'message': 'No features available for prediction'}
            
            latest_features = features.iloc[-1:].values
            
            # Handle case where features might have different dimensions
            if latest_features.shape[1] != self.scalers['features'].n_features_in_:
                logger.warning(f"Feature dimension mismatch. Expected {self.scalers['features'].n_features_in_}, got {latest_features.shape[1]}")
                # Retrain with current features
                train_result = self.train(data, features)
                if train_result['status'] == 'error':
                    return train_result
            
            X_scaled = self.scalers['features'].transform(latest_features)
            
            # Predict OHLC for next candles
            predictions = {}
            confidence_scores = {}
            
            for ohlc in ['open', 'high', 'low', 'close']:
                # Get scaled predictions
                y_pred_scaled = self.models[ohlc].predict(X_scaled)
                
                # Inverse transform to get actual prices
                y_pred = self.scalers[ohlc].inverse_transform(y_pred_scaled.reshape(1, -1))
                predictions[ohlc] = y_pred[0][:num_candles].tolist()
                
                # Calculate confidence based on model score
                try:
                    # Use recent data for confidence calculation
                    recent_data_size = min(50, len(features))
                    recent_features = features.iloc[-recent_data_size:].values
                    recent_targets = data[ohlc.title()].iloc[-recent_data_size:].values.reshape(-1, 1)
                    
                    X_recent_scaled = self.scalers['features'].transform(recent_features)
                    y_recent_scaled = self.scalers[ohlc].transform(recent_targets)
                    
                    model_score = self.models[ohlc].score(X_recent_scaled, y_recent_scaled.ravel())
                    confidence_scores[ohlc] = max(0.1, min(0.95, model_score))
                except:
                    confidence_scores[ohlc] = 0.5  # Default confidence
            
            # Ensure OHLC relationships are maintained
            predictions = self._enforce_ohlc_constraints(predictions)
            
            # Calculate additional metrics
            current_close = data['Close'].iloc[-1]
            predicted_changes = []
            
            for i in range(num_candles):
                change_pct = ((predictions['close'][i] - current_close) / current_close) * 100
                predicted_changes.append(change_pct)
                current_close = predictions['close'][i]  # Update for next calculation
            
            # Generate candle analysis
            candle_analysis = self._analyze_predicted_candles(predictions, data['Close'].iloc[-1])
            
            # Convert all numpy types to Python native types for JSON serialization
            def convert_to_native(obj):
                """Convert numpy types to Python native types"""
                if isinstance(obj, (np.integer, np.floating)):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return [float(x) for x in obj]
                elif isinstance(obj, list):
                    return [convert_to_native(x) for x in obj]
                elif isinstance(obj, dict):
                    return {k: convert_to_native(v) for k, v in obj.items()}
                else:
                    return obj
            
            result = {
                'status': 'success',
                'predictions': {
                    'open': [float(x) for x in predictions['open']],
                    'high': [float(x) for x in predictions['high']],
                    'low': [float(x) for x in predictions['low']],
                    'close': [float(x) for x in predictions['close']]
                },
                'confidence_scores': {k: float(v) for k, v in confidence_scores.items()},
                'predicted_changes_pct': [float(x) for x in predicted_changes],
                'candle_analysis': convert_to_native(candle_analysis),
                'current_price': float(data['Close'].iloc[-1]),
                'prediction_summary': {
                    'trend_direction': 'UP' if predictions['close'][-1] > data['Close'].iloc[-1] else 'DOWN',
                    'total_change_pct': float(((predictions['close'][-1] - data['Close'].iloc[-1]) / data['Close'].iloc[-1]) * 100),
                    'avg_confidence': float(np.mean(list(confidence_scores.values()))),
                    'volatility_forecast': float(np.std([predictions['high'][i] - predictions['low'][i] for i in range(num_candles)]))
                }
            }
            
            return convert_to_native(result)
            
        except Exception as e:
            logger.error(f"Error predicting OHLC: {str(e)}")
            return {'status': 'error', 'message': str(e)}
    
    def _enforce_ohlc_constraints(self, predictions: Dict[str, List[float]]) -> Dict[str, List[float]]:
        """
        Ensure OHLC relationships are maintained (High >= Open,Close; Low <= Open,Close)
        """
        for i in range(len(predictions['open'])):
            # Ensure High is the highest
            max_price = max(predictions['open'][i], predictions['close'][i])
            if predictions['high'][i] < max_price:
                predictions['high'][i] = max_price * 1.001  # Add small buffer
            
            # Ensure Low is the lowest
            min_price = min(predictions['open'][i], predictions['close'][i])
            if predictions['low'][i] > min_price:
                predictions['low'][i] = min_price * 0.999  # Subtract small buffer
        
        return predictions
    
    def _analyze_predicted_candles(self, predictions: Dict[str, List[float]], current_price: float) -> List[Dict[str, Any]]:
        """
        Analyze each predicted candle for patterns and characteristics
        """
        analysis = []
        
        for i in range(len(predictions['open'])):
            candle = {
                'candle_number': i + 1,
                'open': predictions['open'][i],
                'high': predictions['high'][i],
                'low': predictions['low'][i],
                'close': predictions['close'][i]
            }
            
            # Calculate candle characteristics
            body_size = abs(candle['close'] - candle['open'])
            total_range = candle['high'] - candle['low']
            upper_shadow = candle['high'] - max(candle['open'], candle['close'])
            lower_shadow = min(candle['open'], candle['close']) - candle['low']
            
            # Determine candle type
            is_bullish = candle['close'] > candle['open']
            candle_type = 'Bullish' if is_bullish else 'Bearish'
            
            # Calculate relative sizes
            body_pct = (body_size / total_range * 100) if total_range > 0 else 0
            upper_shadow_pct = (upper_shadow / total_range * 100) if total_range > 0 else 0
            lower_shadow_pct = (lower_shadow / total_range * 100) if total_range > 0 else 0
            
            # Determine candle pattern
            pattern = 'Normal'
            if body_pct < 20:
                pattern = 'Doji'
            elif upper_shadow_pct > 60:
                pattern = 'Shooting Star' if is_bullish else 'Inverted Hammer'
            elif lower_shadow_pct > 60:
                pattern = 'Hammer' if is_bullish else 'Hanging Man'
            elif body_pct > 80:
                pattern = 'Marubozu'
            
            analysis.append({
                'candle_number': i + 1,
                'type': candle_type,
                'pattern': pattern,
                'body_size_pct': round(body_pct, 2),
                'upper_shadow_pct': round(upper_shadow_pct, 2),
                'lower_shadow_pct': round(lower_shadow_pct, 2),
                'range_pct': round((total_range / current_price * 100), 3),
                'change_from_current_pct': round(((candle['close'] - current_price) / current_price * 100), 3)
            })
        
        return analysis
    
    def get_feature_importance(self) -> Dict[str, Dict[str, float]]:
        """
        Get feature importance for each OHLC model
        """
        if not self.is_trained:
            return {}
        
        importance = {}
        for ohlc in ['open', 'high', 'low', 'close']:
            if hasattr(self.models[ohlc], 'feature_importances_'):
                importance[ohlc] = {
                    f'feature_{i}': float(imp) 
                    for i, imp in enumerate(self.models[ohlc].feature_importances_)
                }
        
        return importance
    
    def _predict_simple(self, num_candles: int) -> Dict[str, Any]:
        """
        Simple statistical prediction when ML models can't be trained
        """
        try:
            logger.info(f"Using simple prediction for {num_candles} candles")
            
            current_price = self.simple_stats['current_price']
            mean_change = self.simple_stats['mean_change']
            volatility = self.simple_stats['volatility']
            avg_body_size = self.simple_stats['avg_body_size']
            avg_range = self.simple_stats['avg_range']
            
            predictions = {'open': [], 'high': [], 'low': [], 'close': []}
            
            for i in range(num_candles):
                # Generate random but realistic price movements
                price_change = np.random.normal(mean_change, volatility)
                
                if i == 0:
                    open_price = current_price
                else:
                    open_price = predictions['close'][i-1]
                
                close_price = open_price * (1 + price_change)
                
                # Generate high and low based on average range
                range_size = avg_range * np.random.uniform(0.5, 1.5)
                high_price = max(open_price, close_price) + range_size * 0.3
                low_price = min(open_price, close_price) - range_size * 0.3
                
                predictions['open'].append(float(open_price))
                predictions['high'].append(float(high_price))
                predictions['low'].append(float(low_price))
                predictions['close'].append(float(close_price))
            
            # Calculate metrics
            predicted_changes = []
            for i in range(num_candles):
                if i == 0:
                    change_pct = ((predictions['close'][i] - current_price) / current_price) * 100
                else:
                    change_pct = ((predictions['close'][i] - predictions['close'][i-1]) / predictions['close'][i-1]) * 100
                predicted_changes.append(float(change_pct))
            
            # Generate candle analysis
            candle_analysis = self._analyze_predicted_candles(predictions, current_price)
            
            # Convert all numpy types to Python native types for JSON serialization
            def convert_to_native(obj):
                """Convert numpy types to Python native types"""
                if isinstance(obj, (np.integer, np.floating)):
                    return float(obj)
                elif isinstance(obj, np.ndarray):
                    return [float(x) for x in obj]
                elif isinstance(obj, list):
                    return [convert_to_native(x) for x in obj]
                elif isinstance(obj, dict):
                    return {k: convert_to_native(v) for k, v in obj.items()}
                else:
                    return obj
            
            result = {
                'status': 'success',
                'predictions': predictions,
                'confidence_scores': {'open': 0.5, 'high': 0.5, 'low': 0.5, 'close': 0.5},
                'predicted_changes_pct': predicted_changes,
                'candle_analysis': candle_analysis,
                'current_price': current_price,
                'prediction_summary': {
                    'trend_direction': 'UP' if predictions['close'][-1] > current_price else 'DOWN',
                    'total_change_pct': float(((predictions['close'][-1] - current_price) / current_price) * 100),
                    'avg_confidence': 0.5,
                    'volatility_forecast': float(np.std([predictions['high'][i] - predictions['low'][i] for i in range(num_candles)]))
                },
                'method': 'simple_statistical'
            }
            
            return convert_to_native(result)
            
        except Exception as e:
            logger.error(f"Error in simple prediction: {str(e)}")
            return {'status': 'error', 'message': str(e)}