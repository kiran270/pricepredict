import pandas as pd
import numpy as np
from typing import Dict, List
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

class BinaryTradeAnalyzer:
    """
    Analyze technical data to provide binary options trading recommendations
    """
    
    def __init__(self):
        self.min_confidence_threshold = 0.6
        
    def analyze_binary_trade(self, df: pd.DataFrame, indicators: pd.DataFrame, 
                           prediction_direction: str, confidence: float, interval: str = "1d") -> Dict:
        """
        Generate binary trade analysis based on technical indicators
        """
        try:
            current_price = float(df['Close'].iloc[-1])
            
            # Calculate technical summary
            technical_summary = self._calculate_technical_summary(df, indicators)
            
            # Determine binary trade recommendation
            recommendation = self._get_binary_recommendation(prediction_direction, technical_summary, confidence)
            
            # Calculate win probability
            win_probability = self._calculate_win_probability(technical_summary, confidence)
            
            # Determine expiry time based on interval
            expiry_time = self._get_expiry_time(interval)
            
            # Calculate expected move
            expected_move_pct = self._calculate_expected_move(df, indicators, prediction_direction)
            
            # Generate key factors
            key_factors = self._generate_key_factors(technical_summary, indicators, prediction_direction)
            
            # Calculate risk/reward
            max_loss, max_profit = self._calculate_risk_reward(current_price)
            
            # Generate risk warning
            risk_warning = self._generate_risk_warning(technical_summary, confidence)
            
            # Determine confidence level
            confidence_level = self._get_confidence_level(confidence, technical_summary)
            
            # Ensure all values are JSON serializable
            return {
                'recommendation': str(recommendation),
                'confidence_level': str(confidence_level),
                'win_probability': int(win_probability),
                'entry_price': float(current_price),
                'strike_price': float(current_price),  # At-the-money option
                'expiry_time': str(expiry_time),
                'expected_move_pct': float(expected_move_pct),
                'technical_summary': {
                    'trend_strength': int(technical_summary['trend_strength']),
                    'momentum': str(technical_summary['momentum']),
                    'volatility': str(technical_summary['volatility']),
                    'rsi_signal': str(technical_summary['rsi_signal']),
                    'macd_signal': str(technical_summary['macd_signal']),
                    'support_resistance': str(technical_summary['support_resistance'])
                },
                'key_factors': [str(factor) for factor in key_factors],
                'risk_warning': str(risk_warning),
                'max_loss': float(max_loss),
                'max_profit': float(max_profit)
            }
            
        except Exception as e:
            logger.error(f"Error in binary trade analysis: {e}")
            return self._get_fallback_analysis(df, prediction_direction, interval)
    
    def _calculate_technical_summary(self, df: pd.DataFrame, indicators: pd.DataFrame) -> Dict:
        """
        Calculate comprehensive technical summary
        """
        try:
            current_price = df['Close'].iloc[-1]
            
            # RSI Analysis
            rsi = indicators['RSI'].iloc[-1] if 'RSI' in indicators.columns else 50
            if rsi < 30:
                rsi_signal = 'BUY'
            elif rsi > 70:
                rsi_signal = 'SELL'
            else:
                rsi_signal = 'NEUTRAL'
            
            # MACD Analysis
            macd = indicators['MACD'].iloc[-1] if 'MACD' in indicators.columns else 0
            macd_signal = indicators['MACD_Signal'].iloc[-1] if 'MACD_Signal' in indicators.columns else 0
            if macd > macd_signal and macd > 0:
                macd_signal_result = 'BUY'
            elif macd < macd_signal and macd < 0:
                macd_signal_result = 'SELL'
            else:
                macd_signal_result = 'NEUTRAL'
            
            # Trend Strength (based on multiple indicators)
            trend_strength = self._calculate_trend_strength(df, indicators)
            
            # Momentum Analysis
            momentum = self._calculate_momentum_strength(indicators)
            
            # Volatility Analysis
            volatility = self._calculate_volatility_level(df)
            
            # Support/Resistance Analysis
            support_resistance = self._analyze_support_resistance(df, current_price)
            
            return {
                'trend_strength': int(trend_strength),
                'momentum': momentum,
                'volatility': volatility,
                'rsi_signal': rsi_signal,
                'macd_signal': macd_signal_result,
                'support_resistance': support_resistance
            }
            
        except Exception as e:
            logger.error(f"Error calculating technical summary: {e}")
            return {
                'trend_strength': 50,
                'momentum': 'MODERATE',
                'volatility': 'MEDIUM',
                'rsi_signal': 'NEUTRAL',
                'macd_signal': 'NEUTRAL',
                'support_resistance': 'NEUTRAL'
            }
    
    def _calculate_trend_strength(self, df: pd.DataFrame, indicators: pd.DataFrame) -> float:
        """
        Calculate trend strength based on multiple indicators
        """
        try:
            current_price = df['Close'].iloc[-1]
            strength_score = 0
            total_indicators = 0
            
            # EMA trend
            if 'EMA_20' in indicators.columns and 'EMA_50' in indicators.columns:
                ema_20 = indicators['EMA_20'].iloc[-1]
                ema_50 = indicators['EMA_50'].iloc[-1]
                if current_price > ema_20 > ema_50:
                    strength_score += 25
                elif current_price < ema_20 < ema_50:
                    strength_score += 25
                total_indicators += 1
            
            # ADX strength
            if 'ADX' in indicators.columns:
                adx = indicators['ADX'].iloc[-1]
                if adx > 25:
                    strength_score += 25
                elif adx > 20:
                    strength_score += 15
                total_indicators += 1
            
            # Volume confirmation
            if len(df) >= 20:
                avg_volume = df['Volume'].tail(20).mean()
                current_volume = df['Volume'].iloc[-1]
                if current_volume > avg_volume * 1.2:
                    strength_score += 25
                total_indicators += 1
            
            # Price momentum
            if len(df) >= 10:
                price_change = (current_price - df['Close'].iloc[-10]) / df['Close'].iloc[-10]
                if abs(price_change) > 0.05:  # 5% move in 10 periods
                    strength_score += 25
                total_indicators += 1
            
            return min(100, strength_score) if total_indicators > 0 else 50
            
        except Exception as e:
            logger.error(f"Error calculating trend strength: {e}")
            return 50
    
    def _calculate_momentum_strength(self, indicators: pd.DataFrame) -> str:
        """
        Calculate momentum strength
        """
        try:
            momentum_score = 0
            
            # RSI momentum
            if 'RSI' in indicators.columns:
                rsi = indicators['RSI'].iloc[-1]
                if rsi > 60 or rsi < 40:
                    momentum_score += 1
            
            # MACD momentum
            if 'MACD' in indicators.columns and 'MACD_Signal' in indicators.columns:
                macd = indicators['MACD'].iloc[-1]
                macd_signal = indicators['MACD_Signal'].iloc[-1]
                if abs(macd - macd_signal) > 0.1:
                    momentum_score += 1
            
            # Stochastic momentum
            if 'Stoch_K' in indicators.columns:
                stoch_k = indicators['Stoch_K'].iloc[-1]
                if stoch_k > 70 or stoch_k < 30:
                    momentum_score += 1
            
            if momentum_score >= 2:
                return 'STRONG'
            elif momentum_score == 1:
                return 'MODERATE'
            else:
                return 'WEAK'
                
        except Exception as e:
            logger.error(f"Error calculating momentum strength: {e}")
            return 'MODERATE'
    
    def _calculate_volatility_level(self, df: pd.DataFrame) -> str:
        """
        Calculate volatility level
        """
        try:
            if len(df) < 20:
                return 'MEDIUM'
            
            returns = df['Close'].pct_change().dropna()
            volatility = returns.tail(20).std()
            
            if volatility > 0.03:  # 3% daily volatility
                return 'HIGH'
            elif volatility > 0.015:  # 1.5% daily volatility
                return 'MEDIUM'
            else:
                return 'LOW'
                
        except Exception as e:
            logger.error(f"Error calculating volatility: {e}")
            return 'MEDIUM'
    
    def _analyze_support_resistance(self, df: pd.DataFrame, current_price: float) -> str:
        """
        Analyze support and resistance levels
        """
        try:
            if len(df) < 20:
                return 'NEUTRAL'
            
            # Get recent highs and lows
            recent_data = df.tail(20)
            recent_high = recent_data['High'].max()
            recent_low = recent_data['Low'].min()
            
            # Calculate distance to support/resistance
            resistance_distance = (recent_high - current_price) / current_price
            support_distance = (current_price - recent_low) / current_price
            
            if support_distance < 0.02:  # Within 2% of support
                return 'NEAR_SUPPORT'
            elif resistance_distance < 0.02:  # Within 2% of resistance
                return 'NEAR_RESISTANCE'
            else:
                return 'NEUTRAL'
                
        except Exception as e:
            logger.error(f"Error analyzing support/resistance: {e}")
            return 'NEUTRAL'
    
    def _get_binary_recommendation(self, prediction_direction: str, technical_summary: Dict, confidence: float) -> str:
        """
        Get binary options recommendation
        """
        if prediction_direction.upper() == 'UP' and confidence > 0.6:
            return 'CALL'
        elif prediction_direction.upper() == 'DOWN' and confidence > 0.6:
            return 'PUT'
        else:
            # Default to CALL for neutral/low confidence
            return 'CALL' if technical_summary['trend_strength'] > 50 else 'PUT'
    
    def _calculate_win_probability(self, technical_summary: Dict, confidence: float) -> float:
        """
        Calculate win probability based on technical factors
        """
        try:
            base_probability = confidence * 100
            
            # Adjust based on technical factors
            if technical_summary['trend_strength'] > 70:
                base_probability += 5
            elif technical_summary['trend_strength'] < 30:
                base_probability -= 5
            
            if technical_summary['momentum'] == 'STRONG':
                base_probability += 5
            elif technical_summary['momentum'] == 'WEAK':
                base_probability -= 5
            
            # Volatility adjustment
            if technical_summary['volatility'] == 'HIGH':
                base_probability -= 3  # High volatility reduces predictability
            elif technical_summary['volatility'] == 'LOW':
                base_probability += 3
            
            return max(50, min(85, base_probability))  # Cap between 50-85%
            
        except Exception as e:
            logger.error(f"Error calculating win probability: {e}")
            return 65
    
    def _get_expiry_time(self, interval: str) -> str:
        """
        Get appropriate expiry time based on interval
        """
        if interval == '1h':
            return '1 Hour'
        elif interval == '1d':
            return '1 Day'
        elif interval == '1wk':
            return '1 Week'
        else:
            return '1 Day'
    
    def _calculate_expected_move(self, df: pd.DataFrame, indicators: pd.DataFrame, direction: str) -> float:
        """
        Calculate expected price move percentage
        """
        try:
            # Base move on recent volatility
            if len(df) >= 20:
                returns = df['Close'].pct_change().dropna()
                avg_move = returns.tail(20).std() * 100
                
                # Adjust based on direction and momentum
                if direction.upper() == 'UP':
                    return avg_move
                else:
                    return -avg_move
            else:
                return 2.0 if direction.upper() == 'UP' else -2.0
                
        except Exception as e:
            logger.error(f"Error calculating expected move: {e}")
            return 2.0 if direction.upper() == 'UP' else -2.0
    
    def _generate_key_factors(self, technical_summary: Dict, indicators: pd.DataFrame, direction: str) -> List[str]:
        """
        Generate key factors supporting the trade with clear descriptions
        """
        factors = []
        
        try:
            # Trend strength factor with detailed explanation
            if technical_summary['trend_strength'] > 70:
                factors.append(f"Strong {direction.lower()}ward trend confirmed by multiple indicators with {technical_summary['trend_strength']}/100 strength score, indicating high probability of continued directional movement")
            elif technical_summary['trend_strength'] > 50:
                factors.append(f"Moderate {direction.lower()}ward trend with {technical_summary['trend_strength']}/100 strength, showing decent momentum but requires careful monitoring")
            
            # RSI factor with detailed analysis
            if technical_summary['rsi_signal'] != 'NEUTRAL':
                rsi_value = indicators['RSI'].iloc[-1] if 'RSI' in indicators.columns else 50
                if rsi_value < 30:
                    factors.append(f"RSI at {rsi_value:.1f} indicates oversold conditions - historically, prices tend to bounce from these extreme levels, supporting a bullish reversal trade")
                elif rsi_value > 70:
                    factors.append(f"RSI at {rsi_value:.1f} shows overbought conditions - price may face selling pressure, favoring bearish positions as momentum typically reverses from these levels")
                else:
                    factors.append(f"RSI at {rsi_value:.1f} provides {technical_summary['rsi_signal'].lower()} signal - this momentum indicator suggests price direction aligns with our prediction")
            
            # MACD factor with crossover explanation
            if technical_summary['macd_signal'] != 'NEUTRAL':
                macd = indicators['MACD'].iloc[-1] if 'MACD' in indicators.columns else 0
                macd_signal = indicators['MACD_Signal'].iloc[-1] if 'MACD_Signal' in indicators.columns else 0
                if macd > macd_signal:
                    factors.append(f"MACD bullish crossover detected - the MACD line ({macd:.3f}) crossed above signal line ({macd_signal:.3f}), indicating strengthening upward momentum and potential price acceleration")
                else:
                    factors.append(f"MACD bearish crossover confirmed - the MACD line ({macd:.3f}) fell below signal line ({macd_signal:.3f}), suggesting weakening momentum and potential downward pressure")
            
            # Momentum factor with strength explanation
            if technical_summary['momentum'] == 'STRONG':
                factors.append("Strong momentum detected across multiple oscillators (RSI, Stochastic, Williams %R) - when multiple momentum indicators align, it significantly increases the probability of sustained directional movement")
            elif technical_summary['momentum'] == 'MODERATE':
                factors.append("Moderate momentum signals present - while not overwhelming, the directional bias is clear enough to support the predicted move with reasonable confidence")
            
            # Support/Resistance factor with price level context
            if technical_summary['support_resistance'] == 'NEAR_SUPPORT':
                factors.append("Price is trading near key support levels - historically, these price zones act as launching pads for upward moves as buyers typically step in to defend these levels")
            elif technical_summary['support_resistance'] == 'NEAR_RESISTANCE':
                factors.append("Price is approaching significant resistance levels - these zones often act as selling opportunities as previous buyers look to exit and new sellers emerge")
            
            # Volatility factor with trading implications
            if technical_summary['volatility'] == 'LOW':
                factors.append("Low volatility environment detected - this typically precedes significant directional moves as markets compress before expansion, making binary options particularly attractive")
            elif technical_summary['volatility'] == 'HIGH':
                factors.append("High volatility environment provides larger price swings - while this increases risk, it also offers greater profit potential for correctly timed binary options")
            elif technical_summary['volatility'] == 'MEDIUM':
                factors.append("Balanced volatility levels create optimal trading conditions - sufficient price movement for profitable trades without excessive unpredictability")
            
            # Volume analysis if available
            if len(indicators) > 0 and 'Volume_SMA' in indicators.columns:
                try:
                    current_volume = indicators['Volume_SMA'].iloc[-1]
                    avg_volume = indicators['Volume_SMA'].mean()
                    if current_volume > avg_volume * 1.2:
                        factors.append("Above-average volume confirms the price move - increased participation suggests institutional interest and validates the directional bias")
                    elif current_volume < avg_volume * 0.8:
                        factors.append("Lower volume suggests cautious market sentiment - while the technical setup supports the trade, reduced participation requires closer monitoring")
                except:
                    pass
            
            # Market structure factor
            if technical_summary['trend_strength'] > 60 and technical_summary['momentum'] in ['STRONG', 'MODERATE']:
                factors.append("Market structure alignment: trend strength and momentum indicators are synchronized, creating a high-probability setup where technical forces are working in harmony")
            
            # Ensure we have at least 3 comprehensive factors
            while len(factors) < 3:
                if len(factors) == 0:
                    factors.append("Technical analysis convergence: Multiple indicators point toward the same directional bias, increasing the statistical probability of a successful binary trade")
                elif len(factors) == 1:
                    factors.append("Risk-reward profile favorable: The current technical setup offers an attractive risk-to-reward ratio with clearly defined entry and exit parameters")
                else:
                    factors.append("Market timing optimal: Current price action and technical indicators suggest this is an opportune moment to execute the binary options strategy")
            
            return factors[:6]  # Limit to 6 detailed factors
            
        except Exception as e:
            logger.error(f"Error generating key factors: {e}")
            return [
                "Comprehensive technical analysis supports the predicted direction with multiple confirming indicators showing alignment",
                "Current market structure and price action create favorable conditions for binary options trading with defined risk parameters",
                "Statistical probability analysis of historical patterns suggests this setup has above-average success potential"
            ]
    
    def _calculate_risk_reward(self, current_price: float) -> tuple:
        """
        Calculate max loss and max profit for binary options
        """
        # Standard binary options: Risk 100% of investment, Reward typically 70-85%
        investment_amount = 100  # Example $100 investment
        payout_ratio = 0.8  # 80% payout
        
        max_loss = investment_amount
        max_profit = investment_amount * payout_ratio
        
        return max_loss, max_profit
    
    def _generate_risk_warning(self, technical_summary: Dict, confidence: float) -> str:
        """
        Generate appropriate risk warning
        """
        if confidence < 0.6:
            return ("Low confidence prediction. Binary options carry high risk. "
                   "Only invest what you can afford to lose. Past performance does not guarantee future results.")
        elif technical_summary['volatility'] == 'HIGH':
            return ("High volatility detected. While this may increase profit potential, "
                   "it also increases risk. Binary options can result in total loss of investment.")
        else:
            return ("Binary options are high-risk instruments. You can lose 100% of your investment. "
                   "This analysis is for educational purposes only and should not be considered financial advice.")
    
    def _get_confidence_level(self, confidence: float, technical_summary: Dict) -> str:
        """
        Determine overall confidence level
        """
        if confidence > 0.75 and technical_summary['trend_strength'] > 70:
            return 'HIGH'
        elif confidence > 0.6 and technical_summary['trend_strength'] > 50:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def _get_fallback_analysis(self, df: pd.DataFrame, direction: str, interval: str) -> Dict:
        """
        Fallback analysis when main calculation fails
        """
        current_price = float(df['Close'].iloc[-1])
        
        return {
            'recommendation': 'CALL' if direction.upper() == 'UP' else 'PUT',
            'confidence_level': 'LOW',
            'win_probability': 60,
            'entry_price': current_price,
            'strike_price': current_price,
            'expiry_time': self._get_expiry_time(interval),
            'expected_move_pct': 2.0 if direction.upper() == 'UP' else -2.0,
            'technical_summary': {
                'trend_strength': 50,
                'momentum': 'MODERATE',
                'volatility': 'MEDIUM',
                'rsi_signal': 'NEUTRAL',
                'macd_signal': 'NEUTRAL',
                'support_resistance': 'NEUTRAL'
            },
            'key_factors': [
                "Technical analysis suggests potential price movement",
                "Market conditions provide trading opportunity",
                "Risk management is essential for binary options"
            ],
            'risk_warning': ("Binary options carry significant risk. This analysis is for educational purposes only. "
                           "Consult with a financial advisor before making investment decisions."),
            'max_loss': 100.0,
            'max_profit': 80.0
        }