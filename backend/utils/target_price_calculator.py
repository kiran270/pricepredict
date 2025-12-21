import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class TargetPriceCalculator:
    """
    Calculate target prices based on technical analysis scores and indicators
    """
    
    def __init__(self):
        self.confidence_threshold = 0.6  # Minimum confidence for target calculation
        
    def calculate_target_prices(self, df: pd.DataFrame, indicators: pd.DataFrame, 
                              prediction_direction: str, confidence: float) -> Dict:
        """
        Calculate multiple target prices based on technical analysis
        """
        try:
            logger.info(f"Starting target price calculation for direction: {prediction_direction}")
            current_price = float(df['Close'].iloc[-1])
            logger.info(f"Current price: {current_price}")
            
            # Get technical scores
            technical_scores = self._calculate_technical_scores(df, indicators)
            logger.info(f"Technical scores calculated: {technical_scores}")
            
            # Calculate different target price methods
            targets = {
                'fibonacci_targets': self._calculate_fibonacci_targets(df, prediction_direction),
                'moving_average_targets': self._calculate_ma_targets(df, indicators, prediction_direction),
                'volatility_targets': self._calculate_volatility_targets(df, prediction_direction),
                'momentum_targets': self._calculate_momentum_targets(df, indicators, prediction_direction),
                'support_resistance_targets': self._calculate_sr_targets(df, prediction_direction),
                'bollinger_targets': self._calculate_bollinger_targets(indicators, prediction_direction)
            }
            logger.info(f"Individual target methods calculated: {len(targets)} methods")
            
            # Combine targets with weighted scoring
            final_targets = self._combine_targets(targets, technical_scores, confidence, current_price, prediction_direction)
            logger.info(f"Final targets combined: {final_targets}")
            
            # Convert all numpy types to native Python types
            final_targets = self._ensure_json_serializable(final_targets)
            
            # Calculate risk/reward ratios
            risk_reward = self._calculate_risk_reward(current_price, final_targets, df)
            risk_reward = self._ensure_json_serializable(risk_reward)
            
            result = {
                'current_price': current_price,
                'prediction_direction': prediction_direction,
                'confidence': confidence,
                'technical_score': technical_scores['overall_score'],
                'target_prices': final_targets,
                'individual_methods': targets,
                'risk_reward_analysis': risk_reward,
                'recommendation': self._generate_recommendation(final_targets, technical_scores, confidence)
            }
            
            logger.info(f"Target price calculation completed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error calculating target prices: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return self._get_fallback_targets(df, prediction_direction, confidence)
    
    def _ensure_json_serializable(self, obj):
        """Ensure all values in the object are JSON serializable"""
        import numpy as np
        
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
    
    def _calculate_technical_scores(self, df: pd.DataFrame, indicators: pd.DataFrame) -> Dict:
        """
        Calculate overall technical analysis scores
        """
        try:
            scores = {}
            current_idx = len(indicators) - 1
            
            # RSI Score (0-100, optimal 30-70)
            rsi = indicators['RSI'].iloc[-1] if 'RSI' in indicators.columns else 50
            if rsi < 30:
                scores['rsi_score'] = 0.8  # Oversold, bullish
            elif rsi > 70:
                scores['rsi_score'] = 0.2  # Overbought, bearish
            else:
                scores['rsi_score'] = 0.6  # Neutral
            
            # MACD Score
            if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
                macd = indicators['MACD'].iloc[-1]
                macd_signal = indicators['MACD_Signal'].iloc[-1]
                scores['macd_score'] = 0.7 if macd > macd_signal else 0.3
            else:
                scores['macd_score'] = 0.5
            
            # Moving Average Score
            current_price = df['Close'].iloc[-1]
            if 'EMA_20' in indicators.columns:
                ema_20 = indicators['EMA_20'].iloc[-1]
                scores['ma_score'] = 0.7 if current_price > ema_20 else 0.3
            else:
                scores['ma_score'] = 0.5
            
            # Volume Score
            if len(df) >= 20:
                avg_volume = df['Volume'].tail(20).mean()
                current_volume = df['Volume'].iloc[-1]
                volume_ratio = current_volume / avg_volume
                scores['volume_score'] = min(1.0, volume_ratio / 2)  # Higher volume = higher score
            else:
                scores['volume_score'] = 0.5
            
            # Bollinger Bands Score
            if 'BB_Upper' in indicators.columns and 'BB_Lower' in indicators.columns:
                bb_upper = indicators['BB_Upper'].iloc[-1]
                bb_lower = indicators['BB_Lower'].iloc[-1]
                bb_position = (current_price - bb_lower) / (bb_upper - bb_lower)
                
                if bb_position < 0.2:
                    scores['bb_score'] = 0.8  # Near lower band, bullish
                elif bb_position > 0.8:
                    scores['bb_score'] = 0.2  # Near upper band, bearish
                else:
                    scores['bb_score'] = 0.5
            else:
                scores['bb_score'] = 0.5
            
            # Calculate overall score
            weights = {
                'rsi_score': 0.25,
                'macd_score': 0.25,
                'ma_score': 0.20,
                'volume_score': 0.15,
                'bb_score': 0.15
            }
            
            overall_score = sum(scores[key] * weights[key] for key in weights.keys())
            scores['overall_score'] = overall_score
            
            return scores
            
        except Exception as e:
            logger.error(f"Error calculating technical scores: {e}")
            return {'overall_score': 0.5, 'rsi_score': 0.5, 'macd_score': 0.5, 
                   'ma_score': 0.5, 'volume_score': 0.5, 'bb_score': 0.5}
    
    def _calculate_fibonacci_targets(self, df: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate Fibonacci retracement/extension targets
        """
        try:
            # Get recent swing high and low (last 50 periods)
            lookback = min(50, len(df))
            recent_data = df.tail(lookback)
            
            swing_high = recent_data['High'].max()
            swing_low = recent_data['Low'].min()
            current_price = df['Close'].iloc[-1]
            
            fib_levels = [0.236, 0.382, 0.5, 0.618, 0.786, 1.0, 1.272, 1.618]
            
            if direction.lower() in ['bullish', 'up']:
                # Fibonacci extensions for upward movement
                range_size = swing_high - swing_low
                targets = {}
                for level in fib_levels:
                    if level >= 1.0:  # Extensions
                        target_price = swing_high + (range_size * (level - 1.0))
                        if target_price > current_price:
                            targets[f'fib_{level}'] = float(target_price)
                
                return {
                    'direction': 'bullish',
                    'base_high': float(swing_high),
                    'base_low': float(swing_low),
                    'targets': targets
                }
            else:
                # Fibonacci retracements for downward movement
                range_size = swing_high - swing_low
                targets = {}
                for level in fib_levels:
                    if level < 1.0:  # Retracements
                        target_price = swing_high - (range_size * level)
                        if target_price < current_price:
                            targets[f'fib_{level}'] = float(target_price)
                
                return {
                    'direction': 'bearish',
                    'base_high': float(swing_high),
                    'base_low': float(swing_low),
                    'targets': targets
                }
                
        except Exception as e:
            logger.error(f"Error calculating Fibonacci targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_ma_targets(self, df: pd.DataFrame, indicators: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate moving average based targets
        """
        try:
            targets = {}
            current_price = df['Close'].iloc[-1]
            
            # Key moving averages to use as targets
            ma_periods = ['EMA_20', 'EMA_50', 'SMA_100', 'SMA_200']
            
            for ma_name in ma_periods:
                if ma_name in indicators.columns:
                    ma_value = indicators[ma_name].iloc[-1]
                    
                    if direction.lower() in ['bullish', 'up'] and ma_value > current_price:
                        targets[ma_name.lower()] = float(ma_value)
                    elif direction.lower() in ['bearish', 'down'] and ma_value < current_price:
                        targets[ma_name.lower()] = float(ma_value)
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error calculating MA targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_volatility_targets(self, df: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate targets based on historical volatility
        """
        try:
            current_price = df['Close'].iloc[-1]
            
            # Calculate different volatility measures
            returns = df['Close'].pct_change().dropna()
            
            # Daily volatility (last 20 days)
            daily_vol = returns.tail(20).std()
            
            # Weekly volatility (last 5 days)
            weekly_vol = returns.tail(5).std() * np.sqrt(5)
            
            # Monthly volatility (last 20 days)
            monthly_vol = daily_vol * np.sqrt(20)
            
            targets = {}
            
            if direction.lower() in ['bullish', 'up']:
                targets['1_std_daily'] = float(current_price * (1 + daily_vol))
                targets['2_std_daily'] = float(current_price * (1 + 2 * daily_vol))
                targets['1_std_weekly'] = float(current_price * (1 + weekly_vol))
                targets['1_std_monthly'] = float(current_price * (1 + monthly_vol))
            else:
                targets['1_std_daily'] = float(current_price * (1 - daily_vol))
                targets['2_std_daily'] = float(current_price * (1 - 2 * daily_vol))
                targets['1_std_weekly'] = float(current_price * (1 - weekly_vol))
                targets['1_std_monthly'] = float(current_price * (1 - monthly_vol))
            
            return {
                'direction': direction,
                'daily_volatility': float(daily_vol),
                'weekly_volatility': float(weekly_vol),
                'monthly_volatility': float(monthly_vol),
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error calculating volatility targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_momentum_targets(self, df: pd.DataFrame, indicators: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate targets based on momentum indicators
        """
        try:
            current_price = df['Close'].iloc[-1]
            targets = {}
            
            # RSI-based targets
            if 'RSI' in indicators.columns:
                rsi = indicators['RSI'].iloc[-1]
                
                if direction.lower() in ['bullish', 'up']:
                    # Target prices where RSI might reach overbought (70)
                    if rsi < 70:
                        # Estimate price move needed for RSI to reach 70
                        price_change_estimate = 0.05  # 5% estimate
                        targets['rsi_70_target'] = float(current_price * (1 + price_change_estimate))
                else:
                    # Target prices where RSI might reach oversold (30)
                    if rsi > 30:
                        price_change_estimate = 0.05  # 5% estimate
                        targets['rsi_30_target'] = float(current_price * (1 - price_change_estimate))
            
            # MACD-based targets
            if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
                macd = indicators['MACD'].iloc[-1]
                macd_signal = indicators['MACD_Signal'].iloc[-1]
                macd_diff = macd - macd_signal
                
                # Estimate target based on MACD momentum
                momentum_factor = min(0.1, abs(macd_diff) * 10)  # Cap at 10%
                
                if direction.lower() in ['bullish', 'up'] and macd > macd_signal:
                    targets['macd_momentum'] = float(current_price * (1 + momentum_factor))
                elif direction.lower() in ['bearish', 'down'] and macd < macd_signal:
                    targets['macd_momentum'] = float(current_price * (1 - momentum_factor))
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error calculating momentum targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_sr_targets(self, df: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate simple support/resistance targets
        """
        try:
            current_price = df['Close'].iloc[-1]
            
            # Get recent highs and lows as S/R levels
            lookback = min(50, len(df))
            recent_data = df.tail(lookback)
            
            # Find significant levels (local maxima/minima)
            highs = []
            lows = []
            
            for i in range(2, len(recent_data) - 2):
                # Local high
                if (recent_data['High'].iloc[i] > recent_data['High'].iloc[i-1] and 
                    recent_data['High'].iloc[i] > recent_data['High'].iloc[i+1] and
                    recent_data['High'].iloc[i] > recent_data['High'].iloc[i-2] and 
                    recent_data['High'].iloc[i] > recent_data['High'].iloc[i+2]):
                    highs.append(recent_data['High'].iloc[i])
                
                # Local low
                if (recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i-1] and 
                    recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i+1] and
                    recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i-2] and 
                    recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i+2]):
                    lows.append(recent_data['Low'].iloc[i])
            
            targets = {}
            
            if direction.lower() in ['bullish', 'up']:
                # Find resistance levels above current price
                resistance_levels = [h for h in highs if h > current_price]
                if resistance_levels:
                    resistance_levels.sort()
                    for i, level in enumerate(resistance_levels[:3]):  # Top 3 levels
                        targets[f'resistance_{i+1}'] = float(level)
            else:
                # Find support levels below current price
                support_levels = [l for l in lows if l < current_price]
                if support_levels:
                    support_levels.sort(reverse=True)
                    for i, level in enumerate(support_levels[:3]):  # Top 3 levels
                        targets[f'support_{i+1}'] = float(level)
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error calculating S/R targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _calculate_bollinger_targets(self, indicators: pd.DataFrame, direction: str) -> Dict:
        """
        Calculate Bollinger Bands based targets
        """
        try:
            targets = {}
            
            if 'BB_Upper' in indicators.columns and 'BB_Lower' in indicators.columns:
                bb_upper = indicators['BB_Upper'].iloc[-1]
                bb_lower = indicators['BB_Lower'].iloc[-1]
                bb_middle = indicators['BB_Middle'].iloc[-1] if 'BB_Middle' in indicators.columns else (bb_upper + bb_lower) / 2
                
                if direction.lower() in ['bullish', 'up']:
                    targets['bb_middle'] = float(bb_middle)
                    targets['bb_upper'] = float(bb_upper)
                    # Extended target beyond upper band
                    band_width = bb_upper - bb_middle
                    targets['bb_extended'] = float(bb_upper + band_width * 0.5)
                else:
                    targets['bb_middle'] = float(bb_middle)
                    targets['bb_lower'] = float(bb_lower)
                    # Extended target beyond lower band
                    band_width = bb_middle - bb_lower
                    targets['bb_extended'] = float(bb_lower - band_width * 0.5)
            
            return {
                'direction': direction,
                'targets': targets
            }
            
        except Exception as e:
            logger.error(f"Error calculating Bollinger targets: {e}")
            return {'direction': direction, 'targets': {}}
    
    def _combine_targets(self, targets: Dict, technical_scores: Dict, confidence: float, current_price: float, prediction_direction: str) -> Dict:
        """
        Combine all target methods into final recommendations
        """
        try:
            all_targets = []
            
            # Collect all target prices
            for method, method_data in targets.items():
                if 'targets' in method_data:
                    for target_name, target_price in method_data['targets'].items():
                        # Calculate signed distance (positive for above, negative for below)
                        signed_distance_pct = (target_price - current_price) / current_price * 100
                        all_targets.append({
                            'method': method,
                            'target_name': target_name,
                            'price': target_price,
                            'distance_pct': abs(signed_distance_pct),  # Absolute distance for sorting
                            'signed_distance_pct': signed_distance_pct  # Signed distance for direction filtering
                        })
            
            if not all_targets:
                return self._get_default_targets(current_price, targets.get('fibonacci_targets', {}).get('direction', 'bullish'))
            
            # Check for disagreement BEFORE filtering - this is important for detecting ML vs Technical conflicts
            logger.info(f"DISAGREEMENT CHECK: Checking {len(all_targets)} targets for direction {prediction_direction}")
            if len(all_targets) > 5:  # Only if we have sufficient technical targets
                # Count targets in opposite direction to the ML prediction
                if prediction_direction.upper() in ['UP', 'BULLISH']:
                    opposite_targets = [t for t in all_targets if t['signed_distance_pct'] < 0]
                else:
                    opposite_targets = [t for t in all_targets if t['signed_distance_pct'] > 0]
                
                # If >80% of technical targets suggest opposite direction, it's a strong disagreement
                disagreement_ratio = len(opposite_targets) / len(all_targets)
                logger.warning(f"Disagreement analysis: {len(opposite_targets)}/{len(all_targets)} targets suggest opposite direction ({disagreement_ratio:.1%})")
                
                if disagreement_ratio > 0.8:
                    logger.warning(f"STRONG DISAGREEMENT: {disagreement_ratio:.1%} of technical targets contradict {prediction_direction} prediction")
                    logger.warning(f"Technical analysis suggests opposite direction - this prediction may be unreliable")
                    
                    # Return a special flag to indicate disagreement
                    default_targets = self._get_default_targets(current_price, prediction_direction)
                    default_targets['technical_disagreement'] = {
                        'disagreement_ratio': disagreement_ratio,
                        'technical_direction': 'DOWN' if prediction_direction.upper() in ['UP', 'BULLISH'] else 'UP',
                        'warning': 'Technical analysis strongly disagrees with ML prediction'
                    }
                    return default_targets
            
            # Get the prediction direction from the parameter
            # Filter targets based on prediction direction
            if prediction_direction.upper() in ['UP', 'BULLISH']:
                # For bullish predictions, only consider targets above current price
                filtered_targets = [t for t in all_targets if t['signed_distance_pct'] > 0]
            else:
                # For bearish predictions, only consider targets below current price
                filtered_targets = [t for t in all_targets if t['signed_distance_pct'] < 0]
            
            # If no targets in the predicted direction, use default targets
            if not filtered_targets:
                logger.warning(f"No targets found in {prediction_direction} direction from {len(all_targets)} total targets")
                logger.warning(f"All targets: {[(t['method'], t['target_name'], t['price'], t['signed_distance_pct']) for t in all_targets[:5]]}")
                return self._get_default_targets(current_price, prediction_direction)
            
            # Additional consistency check: if all filtered targets contradict the prediction direction,
            # it might indicate a conflict between ML prediction and technical analysis
            if prediction_direction.upper() in ['UP', 'BULLISH']:
                contradictory_targets = [t for t in filtered_targets if t['signed_distance_pct'] < 0]
                if len(contradictory_targets) == len(filtered_targets):
                    logger.warning(f"All targets contradict {prediction_direction} prediction, using default targets")
                    return self._get_default_targets(current_price, prediction_direction)
            else:
                contradictory_targets = [t for t in filtered_targets if t['signed_distance_pct'] > 0]
                if len(contradictory_targets) == len(filtered_targets):
                    logger.warning(f"All targets contradict {prediction_direction} prediction, using default targets")
                    return self._get_default_targets(current_price, prediction_direction)
            
            # Sort by distance from current price
            filtered_targets.sort(key=lambda x: x['distance_pct'])
            
            # Weight targets by technical score and confidence
            weight_factor = technical_scores['overall_score'] * confidence
            
            # Select targets at different probability levels
            final_targets = {}
            
            # Conservative target (high probability)
            conservative_targets = [t for t in filtered_targets if t['distance_pct'] <= 5]  # Within 5%
            if conservative_targets:
                # Additional validation: ensure conservative target aligns with prediction direction
                conservative_target = conservative_targets[0]
                is_prediction_up = prediction_direction.upper() in ['UP', 'BULLISH']
                is_target_up = conservative_target['signed_distance_pct'] > 0
                
                if is_prediction_up == is_target_up:  # Direction consistency check
                    final_targets['conservative'] = {
                        'price': float(conservative_target['price']),
                        'probability': min(0.85, 0.6 + weight_factor * 0.3),
                        'distance_pct': float(conservative_target['signed_distance_pct']),  # Use signed distance
                        'method': conservative_target['method']
                    }
                else:
                    logger.warning(f"Conservative target direction mismatch: prediction={prediction_direction}, target_direction={'UP' if is_target_up else 'DOWN'}")
                    # Use default conservative target that matches prediction direction
                    default_targets = self._get_default_targets(current_price, prediction_direction)
                    if 'conservative' in default_targets:
                        final_targets['conservative'] = default_targets['conservative']
            
            # Moderate target (medium probability)
            moderate_targets = [t for t in filtered_targets if 5 < t['distance_pct'] <= 15]  # 5-15%
            if moderate_targets:
                # Additional validation: ensure moderate target aligns with prediction direction
                moderate_target = moderate_targets[0]
                is_prediction_up = prediction_direction.upper() in ['UP', 'BULLISH']
                is_target_up = moderate_target['signed_distance_pct'] > 0
                
                if is_prediction_up == is_target_up:  # Direction consistency check
                    final_targets['moderate'] = {
                        'price': float(moderate_target['price']),
                        'probability': min(0.70, 0.4 + weight_factor * 0.4),
                        'distance_pct': float(moderate_target['signed_distance_pct']),  # Use signed distance
                        'method': moderate_target['method']
                    }
                else:
                    logger.warning(f"Moderate target direction mismatch: prediction={prediction_direction}, target_direction={'UP' if is_target_up else 'DOWN'}")
                    # Use default moderate target that matches prediction direction
                    default_targets = self._get_default_targets(current_price, prediction_direction)
                    if 'moderate' in default_targets:
                        final_targets['moderate'] = default_targets['moderate']
            
            # Aggressive target (lower probability)
            aggressive_targets = [t for t in filtered_targets if t['distance_pct'] > 15]  # >15%
            if aggressive_targets:
                # Additional validation: ensure aggressive target aligns with prediction direction
                aggressive_target = aggressive_targets[0]
                is_prediction_up = prediction_direction.upper() in ['UP', 'BULLISH']
                is_target_up = aggressive_target['signed_distance_pct'] > 0
                
                if is_prediction_up == is_target_up:  # Direction consistency check
                    final_targets['aggressive'] = {
                        'price': float(aggressive_target['price']),
                        'probability': min(0.50, 0.2 + weight_factor * 0.3),
                        'distance_pct': float(aggressive_target['signed_distance_pct']),  # Use signed distance
                        'method': aggressive_target['method']
                    }
                else:
                    logger.warning(f"Aggressive target direction mismatch: prediction={prediction_direction}, target_direction={'UP' if is_target_up else 'DOWN'}")
                    # Use default aggressive target that matches prediction direction (if available)
                    default_targets = self._get_default_targets(current_price, prediction_direction)
                    # Note: default targets typically only have conservative and moderate, not aggressive
            
            # Final validation: ensure we have at least one target that matches the prediction direction
            if not final_targets:
                logger.warning(f"No valid targets found after filtering, using default targets for {prediction_direction}")
                return self._get_default_targets(current_price, prediction_direction)
            
            # Validate that all final targets are consistent with prediction direction
            is_prediction_up = prediction_direction.upper() in ['UP', 'BULLISH']
            inconsistent_targets = []
            
            for target_type, target_data in final_targets.items():
                is_target_up = target_data['distance_pct'] > 0
                if is_prediction_up != is_target_up:
                    inconsistent_targets.append(target_type)
            
            # Remove inconsistent targets and warn
            for target_type in inconsistent_targets:
                logger.warning(f"Removing inconsistent {target_type} target: prediction={prediction_direction}, target_direction={'UP' if final_targets[target_type]['distance_pct'] > 0 else 'DOWN'}")
                del final_targets[target_type]
            
            # If all targets were inconsistent, use defaults
            if not final_targets:
                logger.warning(f"All targets were inconsistent with {prediction_direction} prediction, using default targets")
                return self._get_default_targets(current_price, prediction_direction)
            
            return final_targets
            
        except Exception as e:
            logger.error(f"Error combining targets: {e}")
            return self._get_default_targets(current_price, prediction_direction)
    
    def _calculate_risk_reward(self, current_price: float, targets: Dict, df: pd.DataFrame) -> Dict:
        """
        Calculate risk/reward ratios for targets
        """
        try:
            # Calculate stop loss based on recent volatility
            returns = df['Close'].pct_change().dropna()
            daily_vol = returns.tail(20).std()
            
            # Conservative stop loss at 2 standard deviations
            stop_loss_pct = 2 * daily_vol
            stop_loss_price = current_price * (1 - stop_loss_pct)
            
            risk_reward = {}
            
            for target_type, target_data in targets.items():
                target_price = target_data['price']
                
                # Calculate potential reward
                reward = abs(target_price - current_price)
                
                # Calculate risk (distance to stop loss)
                risk = abs(current_price - stop_loss_price)
                
                # Risk/Reward ratio
                rr_ratio = reward / risk if risk > 0 else 0
                
                risk_reward[target_type] = {
                    'reward_amount': float(reward),
                    'risk_amount': float(risk),
                    'risk_reward_ratio': float(rr_ratio),
                    'stop_loss_price': float(stop_loss_price),
                    'stop_loss_pct': float(stop_loss_pct * 100)
                }
            
            return risk_reward
            
        except Exception as e:
            logger.error(f"Error calculating risk/reward: {e}")
            return {}
    
    def _generate_recommendation(self, targets: Dict, technical_scores: Dict, confidence: float) -> Dict:
        """
        Generate trading recommendation based on targets and scores
        """
        try:
            overall_score = technical_scores['overall_score']
            
            # Determine recommendation strength
            if overall_score >= 0.7 and confidence >= 0.7:
                strength = 'Strong'
            elif overall_score >= 0.6 and confidence >= 0.6:
                strength = 'Moderate'
            elif overall_score >= 0.5 and confidence >= 0.5:
                strength = 'Weak'
            else:
                strength = 'Neutral'
            
            # Select primary target
            primary_target = None
            if 'moderate' in targets:
                primary_target = targets['moderate']
            elif 'conservative' in targets:
                primary_target = targets['conservative']
            elif 'aggressive' in targets:
                primary_target = targets['aggressive']
            
            recommendation = {
                'strength': strength,
                'technical_score': float(overall_score),
                'confidence': float(confidence),
                'primary_target': primary_target,
                'summary': self._generate_summary(strength, primary_target, overall_score)
            }
            
            return recommendation
            
        except Exception as e:
            logger.error(f"Error generating recommendation: {e}")
            return {'strength': 'Neutral', 'summary': 'Unable to generate recommendation'}
    
    def _generate_summary(self, strength: str, primary_target: Optional[Dict], score: float) -> str:
        """
        Generate human-readable summary
        """
        if not primary_target:
            return f"Technical analysis shows {strength.lower()} signals with limited clear targets."
        
        direction = "upward" if primary_target['price'] > 0 else "downward"
        distance = primary_target['distance_pct']
        probability = primary_target['probability'] * 100
        
        return (f"{strength} {direction} movement expected. "
                f"Target price suggests {distance:.1f}% move with {probability:.0f}% probability. "
                f"Technical score: {score:.2f}/1.0")
    
    def _get_default_targets(self, current_price: float, direction: str) -> Dict:
        """
        Fallback targets when calculation fails
        """
        # Normalize direction to handle both UP/DOWN and bullish/bearish
        is_bullish = direction.upper() in ['BULLISH', 'UP']
        
        if is_bullish:
            return {
                'conservative': {
                    'price': float(current_price * 1.03),
                    'probability': 0.6,
                    'distance_pct': 3.0,
                    'method': 'default'
                },
                'moderate': {
                    'price': float(current_price * 1.08),
                    'probability': 0.4,
                    'distance_pct': 8.0,
                    'method': 'default'
                }
            }
        else:  # bearish/down
            return {
                'conservative': {
                    'price': float(current_price * 0.97),
                    'probability': 0.6,
                    'distance_pct': -3.0,  # Negative for bearish
                    'method': 'default'
                },
                'moderate': {
                    'price': float(current_price * 0.92),
                    'probability': 0.4,
                    'distance_pct': -8.0,  # Negative for bearish
                    'method': 'default'
                }
            }
    
    def _get_fallback_targets(self, df: pd.DataFrame, direction: str, confidence: float) -> Dict:
        """
        Fallback response when main calculation fails
        """
        current_price = float(df['Close'].iloc[-1])
        
        return {
            'current_price': current_price,
            'prediction_direction': direction,
            'confidence': confidence,
            'technical_score': 0.5,
            'target_prices': self._get_default_targets(current_price, direction),
            'individual_methods': {},
            'risk_reward_analysis': {},
            'recommendation': {
                'strength': 'Neutral',
                'summary': 'Unable to calculate detailed targets due to insufficient data.'
            }
        }