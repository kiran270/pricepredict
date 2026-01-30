import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class ImprovedTargetCalculator:
    """
    Enhanced target price calculator with better consistency and accuracy
    """
    
    def __init__(self):
        self.confidence_threshold = 0.6
        
    def calculate_enhanced_targets(self, df: pd.DataFrame, indicators: pd.DataFrame, 
                                 prediction_direction: str, confidence: float, 
                                 ml_predicted_price: float = None) -> Dict:
        """
        Calculate enhanced target prices with better consistency
        """
        try:
            current_price = float(df['Close'].iloc[-1])
            logger.info(f"Enhanced target calculation: direction={prediction_direction}, current={current_price:.2f}")
            
            # Get technical analysis scores
            tech_scores = self._calculate_enhanced_technical_scores(df, indicators)
            
            # Determine if ML prediction conflicts with technical analysis
            tech_direction = self._determine_technical_direction(indicators, df)
            direction_conflict = self._check_direction_conflict(prediction_direction, tech_direction)
            
            if direction_conflict:
                logger.warning(f"Direction conflict: ML={prediction_direction}, Technical={tech_direction}")
                # Use the more reliable direction based on confidence
                if confidence < 0.7:
                    logger.warning(f"Low ML confidence ({confidence:.2f}), using technical direction: {tech_direction}")
                    prediction_direction = tech_direction
            
            # Calculate multiple target methods
            target_methods = {
                'volatility': self._calculate_volatility_targets_enhanced(df, prediction_direction),
                'technical': self._calculate_technical_targets(df, indicators, prediction_direction),
                'momentum': self._calculate_momentum_targets_enhanced(df, indicators, prediction_direction),
                'support_resistance': self._calculate_sr_targets_enhanced(df, prediction_direction)
            }
            
            # Combine targets intelligently
            final_targets = self._combine_targets_enhanced(
                target_methods, tech_scores, confidence, current_price, 
                prediction_direction, ml_predicted_price
            )
            
            # Validate target consistency
            final_targets = self._validate_target_consistency(final_targets, current_price, prediction_direction)
            
            # Calculate risk/reward
            risk_reward = self._calculate_enhanced_risk_reward(current_price, final_targets, df)
            
            result = {
                'current_price': current_price,
                'prediction_direction': prediction_direction,
                'confidence': confidence,
                'technical_score': tech_scores['overall_score'],
                'target_prices': final_targets,
                'individual_methods': target_methods,
                'risk_reward_analysis': risk_reward,
                'recommendation': self._generate_enhanced_recommendation(final_targets, tech_scores, confidence),
                'direction_analysis': {
                    'ml_direction': prediction_direction,
                    'technical_direction': tech_direction,
                    'conflict_detected': direction_conflict,
                    'final_direction': prediction_direction
                }
            }
            
            return self._ensure_json_serializable(result)
            
        except Exception as e:
            logger.error(f"Enhanced target calculation error: {e}")
            return self._get_fallback_targets(df, prediction_direction, confidence)
    
    def _calculate_enhanced_technical_scores(self, df: pd.DataFrame, indicators: pd.DataFrame) -> Dict:
        """
        Enhanced technical scoring with more indicators
        """
        try:
            scores = {}
            current_price = df['Close'].iloc[-1]
            
            # RSI Score (improved)
            if 'RSI' in indicators.columns:
                rsi = indicators['RSI'].iloc[-1]
                if rsi < 25:
                    scores['rsi'] = 0.9  # Very oversold
                elif rsi < 35:
                    scores['rsi'] = 0.7  # Oversold
                elif rsi > 75:
                    scores['rsi'] = 0.1  # Very overbought
                elif rsi > 65:
                    scores['rsi'] = 0.3  # Overbought
                else:
                    scores['rsi'] = 0.5  # Neutral
            else:
                scores['rsi'] = 0.5
            
            # MACD Score (enhanced)
            if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
                macd = indicators['MACD'].iloc[-1]
                macd_signal = indicators['MACD_Signal'].iloc[-1]
                macd_hist = indicators.get('MACD_Histogram', pd.Series([0])).iloc[-1]
                
                if macd > macd_signal and macd_hist > 0:
                    scores['macd'] = 0.8  # Strong bullish
                elif macd > macd_signal:
                    scores['macd'] = 0.6  # Bullish
                elif macd < macd_signal and macd_hist < 0:
                    scores['macd'] = 0.2  # Strong bearish
                else:
                    scores['macd'] = 0.4  # Bearish
            else:
                scores['macd'] = 0.5
            
            # Moving Average Score (enhanced)
            ma_score = 0.5
            ma_count = 0
            
            for ma_col in ['EMA_20', 'EMA_50', 'SMA_100', 'SMA_200']:
                if ma_col in indicators.columns:
                    ma_value = indicators[ma_col].iloc[-1]
                    if current_price > ma_value:
                        ma_score += 0.1
                    else:
                        ma_score -= 0.1
                    ma_count += 1
            
            scores['moving_averages'] = max(0.0, min(1.0, ma_score))
            
            # Volume Score (enhanced)
            if len(df) >= 20:
                recent_volume = df['Volume'].tail(10).mean()
                avg_volume = df['Volume'].tail(50).mean()
                volume_ratio = recent_volume / avg_volume if avg_volume > 0 else 1
                scores['volume'] = min(1.0, volume_ratio / 2)
            else:
                scores['volume'] = 0.5
            
            # Bollinger Bands Score
            if all(col in indicators.columns for col in ['BB_Upper', 'BB_Lower', 'BB_Middle']):
                bb_upper = indicators['BB_Upper'].iloc[-1]
                bb_lower = indicators['BB_Lower'].iloc[-1]
                bb_middle = indicators['BB_Middle'].iloc[-1]
                
                bb_position = (current_price - bb_lower) / (bb_upper - bb_lower)
                
                if bb_position < 0.1:
                    scores['bollinger'] = 0.9  # Very oversold
                elif bb_position < 0.2:
                    scores['bollinger'] = 0.7  # Oversold
                elif bb_position > 0.9:
                    scores['bollinger'] = 0.1  # Very overbought
                elif bb_position > 0.8:
                    scores['bollinger'] = 0.3  # Overbought
                else:
                    scores['bollinger'] = 0.5  # Neutral
            else:
                scores['bollinger'] = 0.5
            
            # Calculate weighted overall score
            weights = {
                'rsi': 0.25,
                'macd': 0.25,
                'moving_averages': 0.20,
                'volume': 0.15,
                'bollinger': 0.15
            }
            
            overall_score = sum(scores.get(key, 0.5) * weight for key, weight in weights.items())
            scores['overall_score'] = overall_score
            
            return scores
            
        except Exception as e:
            logger.error(f"Error in enhanced technical scores: {e}")
            return {'overall_score': 0.5}
    
    def _determine_technical_direction(self, indicators: pd.DataFrame, df: pd.DataFrame) -> str:
        """
        Determine direction based on technical indicators
        """
        try:
            direction_score = 0
            current_price = df['Close'].iloc[-1]
            
            # RSI contribution
            if 'RSI' in indicators.columns:
                rsi = indicators['RSI'].iloc[-1]
                if rsi < 30:
                    direction_score += 2  # Strong bullish
                elif rsi < 45:
                    direction_score += 1  # Bullish
                elif rsi > 70:
                    direction_score -= 2  # Strong bearish
                elif rsi > 55:
                    direction_score -= 1  # Bearish
            
            # MACD contribution
            if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
                macd = indicators['MACD'].iloc[-1]
                macd_signal = indicators['MACD_Signal'].iloc[-1]
                if macd > macd_signal:
                    direction_score += 1
                else:
                    direction_score -= 1
            
            # Moving average contribution
            if 'EMA_20' in indicators.columns:
                ema_20 = indicators['EMA_20'].iloc[-1]
                if current_price > ema_20:
                    direction_score += 1
                else:
                    direction_score -= 1
            
            return 'UP' if direction_score > 0 else 'DOWN'
            
        except Exception as e:
            logger.error(f"Error determining technical direction: {e}")
            return 'UP'
    
    def _check_direction_conflict(self, ml_direction: str, tech_direction: str) -> bool:
        """
        Check if ML and technical directions conflict
        """
        ml_up = ml_direction.upper() in ['UP', 'BULLISH']
        tech_up = tech_direction.upper() in ['UP', 'BULLISH']
        return ml_up != tech_up
    
    def _calculate_volatility_targets_enhanced(self, df: pd.DataFrame, direction: str) -> Dict:
        """
        Enhanced volatility-based targets
        """
        try:
            current_price = df['Close'].iloc[-1]
            returns = df['Close'].pct_change().dropna()
            
            # Multiple volatility measures
            vol_5d = returns.tail(5).std() * np.sqrt(5)
            vol_20d = returns.tail(20).std() * np.sqrt(20)
            vol_50d = returns.tail(50).std() * np.sqrt(50) if len(returns) >= 50 else vol_20d
            
            # Average volatility
            avg_vol = (vol_5d + vol_20d + vol_50d) / 3
            
            targets = {}
            multipliers = [0.5, 1.0, 1.5, 2.0]  # Conservative to aggressive
            
            for i, mult in enumerate(multipliers):
                if direction.upper() in ['UP', 'BULLISH']:
                    target_price = current_price * (1 + avg_vol * mult)
                else:
                    target_price = current_price * (1 - avg_vol * mult)
                
                targets[f'vol_{i+1}'] = {
                    'price': float(target_price),
                    'multiplier': mult,
                    'volatility_used': float(avg_vol)
                }
            
            return {
                'direction': direction,
                'volatility_5d': float(vol_5d),
                'volatility_20d': float(vol_20d),
                'volatility_50d': float(vol_50d),
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced volatility targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_technical_targets(self, df: pd.DataFrame, indicators: pd.DataFrame, direction: str) -> Dict:
        """
        Technical indicator based targets
        """
        try:
            current_price = df['Close'].iloc[-1]
            targets = {}
            
            # Bollinger Band targets
            if all(col in indicators.columns for col in ['BB_Upper', 'BB_Lower', 'BB_Middle']):
                bb_upper = indicators['BB_Upper'].iloc[-1]
                bb_lower = indicators['BB_Lower'].iloc[-1]
                bb_middle = indicators['BB_Middle'].iloc[-1]
                
                if direction.upper() in ['UP', 'BULLISH']:
                    if bb_middle > current_price:
                        targets['bb_middle'] = float(bb_middle)
                    if bb_upper > current_price:
                        targets['bb_upper'] = float(bb_upper)
                else:
                    if bb_middle < current_price:
                        targets['bb_middle'] = float(bb_middle)
                    if bb_lower < current_price:
                        targets['bb_lower'] = float(bb_lower)
            
            # Moving average targets
            ma_columns = ['EMA_20', 'EMA_50', 'SMA_100', 'SMA_200']
            for ma_col in ma_columns:
                if ma_col in indicators.columns:
                    ma_value = indicators[ma_col].iloc[-1]
                    
                    if direction.upper() in ['UP', 'BULLISH'] and ma_value > current_price:
                        targets[ma_col.lower()] = float(ma_value)
                    elif direction.upper() in ['DOWN', 'BEARISH'] and ma_value < current_price:
                        targets[ma_col.lower()] = float(ma_value)
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error in technical targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_momentum_targets_enhanced(self, df: pd.DataFrame, indicators: pd.DataFrame, direction: str) -> Dict:
        """
        Enhanced momentum-based targets
        """
        try:
            current_price = df['Close'].iloc[-1]
            targets = {}
            
            # RSI-based targets
            if 'RSI' in indicators.columns:
                rsi = indicators['RSI'].iloc[-1]
                
                if direction.upper() in ['UP', 'BULLISH']:
                    # Target RSI levels for bullish moves
                    if rsi < 50:
                        # Target to reach RSI 60-70 range
                        price_change_needed = 0.05  # Approximate 5% move
                        targets['rsi_target'] = float(current_price * (1 + price_change_needed))
                else:
                    # Target RSI levels for bearish moves
                    if rsi > 50:
                        # Target to reach RSI 30-40 range
                        price_change_needed = 0.05  # Approximate 5% move
                        targets['rsi_target'] = float(current_price * (1 - price_change_needed))
            
            # Recent momentum analysis
            if len(df) >= 10:
                recent_returns = df['Close'].pct_change().tail(10)
                momentum = recent_returns.mean()
                
                # Project momentum forward
                if direction.upper() in ['UP', 'BULLISH'] and momentum > 0:
                    momentum_target = current_price * (1 + momentum * 5)  # 5-day projection
                    targets['momentum_projection'] = float(momentum_target)
                elif direction.upper() in ['DOWN', 'BEARISH'] and momentum < 0:
                    momentum_target = current_price * (1 + momentum * 5)  # 5-day projection
                    targets['momentum_projection'] = float(momentum_target)
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced momentum targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_sr_targets_enhanced(self, df: pd.DataFrame, direction: str) -> Dict:
        """
        Enhanced support/resistance targets
        """
        try:
            current_price = df['Close'].iloc[-1]
            targets = {}
            
            # Calculate recent highs and lows
            lookback = min(50, len(df))
            recent_data = df.tail(lookback)
            
            # Find significant levels
            highs = recent_data['High'].nlargest(5).values
            lows = recent_data['Low'].nsmallest(5).values
            
            if direction.upper() in ['UP', 'BULLISH']:
                # Find resistance levels above current price
                resistance_levels = [h for h in highs if h > current_price]
                if resistance_levels:
                    targets['resistance_1'] = float(min(resistance_levels))
                    if len(resistance_levels) > 1:
                        targets['resistance_2'] = float(sorted(resistance_levels)[1])
            else:
                # Find support levels below current price
                support_levels = [l for l in lows if l < current_price]
                if support_levels:
                    targets['support_1'] = float(max(support_levels))
                    if len(support_levels) > 1:
                        targets['support_2'] = float(sorted(support_levels, reverse=True)[1])
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced S/R targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _combine_targets_enhanced(self, target_methods: Dict, tech_scores: Dict, 
                                confidence: float, current_price: float, 
                                direction: str, ml_predicted_price: float = None) -> Dict:
        """
        Enhanced target combination with better logic
        """
        try:
            all_targets = []
            
            # Collect all targets
            for method, method_data in target_methods.items():
                if 'targets' in method_data:
                    for target_name, target_data in method_data['targets'].items():
                        if isinstance(target_data, dict) and 'price' in target_data:
                            target_price = target_data['price']
                        else:
                            target_price = target_data
                        
                        distance_pct = (target_price - current_price) / current_price * 100
                        
                        all_targets.append({
                            'method': method,
                            'name': target_name,
                            'price': float(target_price),
                            'distance_pct': distance_pct,
                            'abs_distance': abs(distance_pct)
                        })
            
            # Filter targets based on direction
            is_bullish = direction.upper() in ['UP', 'BULLISH']
            filtered_targets = []
            
            for target in all_targets:
                target_is_up = target['distance_pct'] > 0
                if is_bullish == target_is_up:
                    filtered_targets.append(target)
            
            if not filtered_targets:
                logger.warning(f"No targets match direction {direction}, using defaults")
                return self._get_enhanced_default_targets(current_price, direction)
            
            # Sort by absolute distance
            filtered_targets.sort(key=lambda x: x['abs_distance'])
            
            # Select targets at different risk levels
            final_targets = {}
            
            # Conservative (0-3%)
            conservative_targets = [t for t in filtered_targets if t['abs_distance'] <= 3]
            if conservative_targets:
                target = conservative_targets[0]
                final_targets['conservative'] = {
                    'price': target['price'],
                    'probability': min(0.85, 0.65 + confidence * 0.2),
                    'distance_pct': target['distance_pct'],
                    'method': target['method']
                }
            
            # Moderate (3-8%)
            moderate_targets = [t for t in filtered_targets if 3 < t['abs_distance'] <= 8]
            if moderate_targets:
                target = moderate_targets[0]
                final_targets['moderate'] = {
                    'price': target['price'],
                    'probability': min(0.70, 0.45 + confidence * 0.25),
                    'distance_pct': target['distance_pct'],
                    'method': target['method']
                }
            elif conservative_targets:
                # Create moderate target based on conservative
                conservative_price = final_targets['conservative']['price']
                if is_bullish:
                    moderate_price = conservative_price * 1.03  # 3% more
                else:
                    moderate_price = conservative_price * 0.97  # 3% less
                
                final_targets['moderate'] = {
                    'price': moderate_price,
                    'probability': 0.55,
                    'distance_pct': (moderate_price - current_price) / current_price * 100,
                    'method': 'derived_from_conservative'
                }
            
            # If no targets found, use defaults
            if not final_targets:
                return self._get_enhanced_default_targets(current_price, direction)
            
            return final_targets
            
        except Exception as e:
            logger.error(f"Error in enhanced target combination: {e}")
            return self._get_enhanced_default_targets(current_price, direction)
    
    def _validate_target_consistency(self, targets: Dict, current_price: float, direction: str) -> Dict:
        """
        Validate that all targets are consistent with the predicted direction
        """
        try:
            is_bullish = direction.upper() in ['UP', 'BULLISH']
            validated_targets = {}
            
            for target_type, target_data in targets.items():
                target_price = target_data['price']
                target_is_up = target_price > current_price
                
                # Check consistency
                if is_bullish == target_is_up:
                    validated_targets[target_type] = target_data
                else:
                    logger.warning(f"Removing inconsistent {target_type} target: {target_price} vs current {current_price} for {direction} direction")
            
            # If all targets were removed, create new consistent ones
            if not validated_targets:
                logger.warning(f"All targets were inconsistent, creating new ones for {direction}")
                return self._get_enhanced_default_targets(current_price, direction)
            
            return validated_targets
            
        except Exception as e:
            logger.error(f"Error validating target consistency: {e}")
            return targets
    
    def _get_enhanced_default_targets(self, current_price: float, direction: str) -> Dict:
        """
        Enhanced default targets with better logic
        """
        is_bullish = direction.upper() in ['UP', 'BULLISH']
        
        if is_bullish:
            return {
                'conservative': {
                    'price': float(current_price * 1.025),  # 2.5%
                    'probability': 0.75,
                    'distance_pct': 2.5,
                    'method': 'enhanced_default'
                },
                'moderate': {
                    'price': float(current_price * 1.06),   # 6%
                    'probability': 0.55,
                    'distance_pct': 6.0,
                    'method': 'enhanced_default'
                }
            }
        else:
            return {
                'conservative': {
                    'price': float(current_price * 0.975),  # -2.5%
                    'probability': 0.75,
                    'distance_pct': -2.5,
                    'method': 'enhanced_default'
                },
                'moderate': {
                    'price': float(current_price * 0.94),   # -6%
                    'probability': 0.55,
                    'distance_pct': -6.0,
                    'method': 'enhanced_default'
                }
            }
    
    def _calculate_enhanced_risk_reward(self, current_price: float, targets: Dict, df: pd.DataFrame) -> Dict:
        """
        Enhanced risk/reward calculation
        """
        try:
            # Calculate dynamic stop loss based on volatility
            returns = df['Close'].pct_change().dropna()
            volatility = returns.tail(20).std()
            
            # Stop loss at 1.5x volatility
            stop_loss_pct = volatility * 1.5
            stop_loss_price = current_price * (1 - stop_loss_pct)
            
            risk_reward = {}
            
            for target_type, target_data in targets.items():
                target_price = target_data['price']
                
                reward = abs(target_price - current_price)
                risk = abs(current_price - stop_loss_price)
                
                risk_reward[target_type] = {
                    'reward_amount': float(reward),
                    'risk_amount': float(risk),
                    'risk_reward_ratio': float(reward / risk) if risk > 0 else 0,
                    'stop_loss_price': float(stop_loss_price),
                    'stop_loss_pct': float(stop_loss_pct * 100)
                }
            
            return risk_reward
            
        except Exception as e:
            logger.error(f"Error in enhanced risk/reward: {e}")
            return {}
    
    def _generate_enhanced_recommendation(self, targets: Dict, tech_scores: Dict, confidence: float) -> Dict:
        """
        Generate enhanced recommendation
        """
        try:
            overall_score = tech_scores.get('overall_score', 0.5)
            
            # Enhanced strength calculation
            if overall_score >= 0.75 and confidence >= 0.8:
                strength = 'Very Strong'
            elif overall_score >= 0.65 and confidence >= 0.7:
                strength = 'Strong'
            elif overall_score >= 0.55 and confidence >= 0.6:
                strength = 'Moderate'
            elif overall_score >= 0.45 and confidence >= 0.5:
                strength = 'Weak'
            else:
                strength = 'Very Weak'
            
            # Select best target
            primary_target = None
            if 'conservative' in targets:
                primary_target = targets['conservative']
            elif 'moderate' in targets:
                primary_target = targets['moderate']
            
            return {
                'strength': strength,
                'technical_score': float(overall_score),
                'confidence': float(confidence),
                'primary_target': primary_target,
                'summary': self._generate_enhanced_summary(strength, primary_target, overall_score)
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced recommendation: {e}")
            return {'strength': 'Neutral', 'summary': 'Unable to generate recommendation'}
    
    def _generate_enhanced_summary(self, strength: str, primary_target: Optional[Dict], score: float) -> str:
        """
        Generate enhanced summary
        """
        if not primary_target:
            return f"{strength} signals detected but no clear price targets identified."
        
        direction = "upward" if primary_target['distance_pct'] > 0 else "downward"
        distance = abs(primary_target['distance_pct'])
        probability = primary_target['probability'] * 100
        
        return (f"{strength} {direction} movement expected. "
                f"Target suggests {distance:.1f}% move with {probability:.0f}% probability. "
                f"Technical score: {score:.2f}/1.0")
    
    def _ensure_json_serializable(self, obj):
        """Ensure JSON serialization"""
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
        elif hasattr(obj, 'item'):
            return obj.item()
        else:
            return obj
    
    def _get_fallback_targets(self, df: pd.DataFrame, direction: str, confidence: float) -> Dict:
        """
        Fallback when everything fails
        """
        current_price = float(df['Close'].iloc[-1])
        
        return {
            'current_price': current_price,
            'prediction_direction': direction,
            'confidence': confidence,
            'technical_score': 0.5,
            'target_prices': self._get_enhanced_default_targets(current_price, direction),
            'individual_methods': {},
            'risk_reward_analysis': {},
            'recommendation': {
                'strength': 'Neutral',
                'summary': 'Insufficient data for detailed analysis.'
            }
        }