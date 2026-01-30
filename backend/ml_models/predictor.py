import pandas as pd
import numpy as np
from sklearn.metrics import accuracy_score, mean_squared_error
import xgboost as xgb
from typing import Dict, Any, Tuple, List
import logging
import pickle
import hashlib
from functools import lru_cache
import asyncio
from concurrent.futures import ThreadPoolExecutor
import time
import warnings
warnings.filterwarnings('ignore')

from utils.target_price_calculator import TargetPriceCalculator
from utils.improved_target_calculator import ImprovedTargetCalculator

logger = logging.getLogger(__name__)

class StockPredictor:
    def __init__(self):
        self.models = {}  # Now will be keyed by interval: {'1h': {models}, '1d': {models}, '1wk': {models}}
        self.model_cache = {}
        self.prediction_cache = {}
        self.cache_ttl = 60   # 1 minute cache for faster updates
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.last_cache_cleanup = time.time()
        self.target_calculator = ImprovedTargetCalculator()
        self.feature_columns = {
            # Base features available for all intervals
            'base': [
                'RSI', 'EMA_20', 'EMA_50', 'MACD', 'MACD_Signal', 
                'BB_Upper', 'BB_Lower', 'Volume_SMA', 'Price_Change',
                'High_Low_Ratio', 'Close_Open_Ratio', 'Volatility'
            ],
            # Interval-specific features
            '1h': ['Hourly_Momentum_2h', 'Hourly_Volume_Change_2h', 'Intraday_Volatility'],
            '1d': ['Daily_Momentum_3d', 'Daily_Volume_Trend_3d', 'Daily_Volatility'],
            '1wk': ['Weekly_Momentum_4w', 'Weekly_Volume_Trend_4w', 'Weekly_Volatility']
        }
        
        # Swing trading specific parameters
        self.swing_periods = [3, 5, 10, 20]  # Different swing periods
        self.volatility_threshold = 0.02  # 2% volatility threshold
    
    @lru_cache(maxsize=128)
    def _get_feature_hash(self, data_hash: str) -> str:
        """Generate hash for feature caching"""
        return hashlib.md5(data_hash.encode()).hexdigest()
    
    def _calculate_score_breakdown(self, indicators: pd.Series) -> Dict[str, int]:
        """Calculate individual indicator contributions to technical score"""
        breakdown = {}
        
        # RSI (0-10 points)
        rsi = indicators.get('RSI', 50)
        if rsi < 30:
            breakdown['rsi'] = 8  # Oversold - bullish
        elif rsi > 70:
            breakdown['rsi'] = -5  # Overbought - bearish
        elif 40 <= rsi <= 60:
            breakdown['rsi'] = 5  # Neutral zone
        else:
            breakdown['rsi'] = 2
        
        # MACD (0-10 points)
        macd = indicators.get('MACD', 0)
        macd_signal = indicators.get('MACD_Signal', 0)
        if macd > macd_signal and macd > 0:
            breakdown['macd'] = 8  # Bullish crossover above zero
        elif macd > macd_signal:
            breakdown['macd'] = 5  # Bullish crossover
        elif macd < macd_signal and macd < 0:
            breakdown['macd'] = -5  # Bearish crossover below zero
        else:
            breakdown['macd'] = -2
        
        # EMA Trend (0-8 points)
        ema_20 = indicators.get('EMA_20', 0)
        ema_50 = indicators.get('EMA_50', 0)
        close = indicators.get('Close', ema_20)
        if ema_20 > ema_50 and close > ema_20:
            breakdown['ema'] = 8  # Strong uptrend
        elif ema_20 > ema_50:
            breakdown['ema'] = 5  # Uptrend
        elif ema_20 < ema_50 and close < ema_20:
            breakdown['ema'] = -5  # Strong downtrend
        else:
            breakdown['ema'] = -2
        
        # Stochastic (0-6 points)
        stoch_k = indicators.get('Stoch_K', 50)
        stoch_d = indicators.get('Stoch_D', 50)
        if stoch_k < 20 and stoch_k > stoch_d:
            breakdown['stochastic'] = 6  # Oversold with bullish crossover
        elif stoch_k > 80 and stoch_k < stoch_d:
            breakdown['stochastic'] = -4  # Overbought with bearish crossover
        elif stoch_k > stoch_d:
            breakdown['stochastic'] = 3
        else:
            breakdown['stochastic'] = -2
        
        # Williams %R (0-6 points)
        williams = indicators.get('Williams_R', -50)
        if williams > -20:
            breakdown['williams'] = -4  # Overbought
        elif williams < -80:
            breakdown['williams'] = 6  # Oversold
        else:
            breakdown['williams'] = 2
        
        # CCI (0-6 points)
        cci = indicators.get('CCI', 0)
        if cci > 100:
            breakdown['cci'] = -3  # Overbought
        elif cci < -100:
            breakdown['cci'] = 6  # Oversold
        else:
            breakdown['cci'] = 2
        
        # ADX (0-8 points)
        adx = indicators.get('ADX', 20)
        if adx > 25:
            breakdown['adx'] = 6  # Strong trend
        elif adx > 20:
            breakdown['adx'] = 4  # Moderate trend
        else:
            breakdown['adx'] = 1  # Weak trend
        
        # MFI (0-6 points)
        mfi = indicators.get('MFI', 50)
        if mfi < 20:
            breakdown['mfi'] = 6  # Oversold
        elif mfi > 80:
            breakdown['mfi'] = -4  # Overbought
        else:
            breakdown['mfi'] = 2
        
        # Ultimate Oscillator (0-6 points)
        uo = indicators.get('UO', 50)
        if uo < 30:
            breakdown['uo'] = 6  # Oversold
        elif uo > 70:
            breakdown['uo'] = -4  # Overbought
        else:
            breakdown['uo'] = 2
        
        # ROC (0-6 points)
        roc = indicators.get('ROC', 0)
        if roc > 5:
            breakdown['roc'] = 6  # Strong momentum up
        elif roc < -5:
            breakdown['roc'] = -4  # Strong momentum down
        elif roc > 0:
            breakdown['roc'] = 3
        else:
            breakdown['roc'] = -2
        
        # Aroon Oscillator (0-6 points)
        aroon_osc = indicators.get('Aroon_Oscillator', 0)
        if aroon_osc > 50:
            breakdown['aroon'] = 6  # Bullish trend
        elif aroon_osc < -50:
            breakdown['aroon'] = -4  # Bearish trend
        else:
            breakdown['aroon'] = 1  # Sideways
        
        # CMF (0-6 points)
        cmf = indicators.get('CMF', 0)
        if cmf > 0.1:
            breakdown['cmf'] = 6  # Strong buying pressure
        elif cmf < -0.1:
            breakdown['cmf'] = -4  # Strong selling pressure
        elif cmf > 0:
            breakdown['cmf'] = 3
        else:
            breakdown['cmf'] = -2
        
        # RVI - Relative Vigor Index (0-6 points)
        rvi = indicators.get('RVI', 0)
        if rvi > 0.1:
            breakdown['rvi'] = 6  # Strong bullish vigor
        elif rvi < -0.1:
            breakdown['rvi'] = -4  # Strong bearish vigor
        elif rvi > 0:
            breakdown['rvi'] = 3  # Bullish vigor
        else:
            breakdown['rvi'] = -2  # Bearish vigor
        
        # Bollinger Bands Position (0-6 points)
        bb_upper = indicators.get('BB_Upper', 0)
        bb_lower = indicators.get('BB_Lower', 0)
        close = indicators.get('Close', 0)
        if bb_upper and bb_lower and close:
            bb_position = (close - bb_lower) / (bb_upper - bb_lower + 1e-8)
            if 0.2 <= bb_position <= 0.8:
                breakdown['bollinger'] = 6  # Healthy middle range
            elif bb_position < 0.2:
                breakdown['bollinger'] = 4  # Near lower band - potential buy
            elif bb_position > 0.8:
                breakdown['bollinger'] = -3  # Near upper band - overbought
            else:
                breakdown['bollinger'] = 2  # Other positions
        else:
            breakdown['bollinger'] = 0  # No data
        
        # ATR - Average True Range for Volatility (0-6 points)
        atr = indicators.get('ATR', 0)
        close_price = indicators.get('Close', 100)
        if atr and close_price:
            volatility_pct = (atr / close_price) * 100
            if volatility_pct < 1.5:
                breakdown['volatility'] = 6  # Low volatility - stable
            elif volatility_pct < 3.0:
                breakdown['volatility'] = 4  # Medium volatility - normal
            elif volatility_pct < 5.0:
                breakdown['volatility'] = 2  # High volatility - caution
            else:
                breakdown['volatility'] = -2  # Very high volatility - risky
        else:
            breakdown['volatility'] = 0  # No data
        
        # Momentum Indicator (0-6 points)
        momentum = indicators.get('Momentum', 0)
        if momentum > 5:
            breakdown['momentum'] = 6  # Strong positive momentum
        elif momentum > 1:
            breakdown['momentum'] = 4  # Positive momentum
        elif momentum > -1:
            breakdown['momentum'] = 2  # Neutral momentum
        elif momentum > -5:
            breakdown['momentum'] = -2  # Negative momentum
        else:
            breakdown['momentum'] = -4  # Strong negative momentum
        
        # NEW ADVANCED INDICATORS
        
        # Chande Momentum Oscillator (0-5 points)
        cmo = indicators.get('CMO', 0)
        if cmo > 50:
            breakdown['cmo'] = 5  # Strong bullish momentum
        elif cmo < -50:
            breakdown['cmo'] = -4  # Strong bearish momentum
        elif cmo > 0:
            breakdown['cmo'] = 2
        else:
            breakdown['cmo'] = -2
        
        # Know Sure Thing (0-5 points)
        kst = indicators.get('KST', 0)
        if kst > 10:
            breakdown['kst'] = 5  # Strong bullish
        elif kst < -10:
            breakdown['kst'] = -4  # Strong bearish
        elif kst > 0:
            breakdown['kst'] = 2
        else:
            breakdown['kst'] = -2
        
        # Schaff Trend Cycle (0-5 points)
        stc = indicators.get('STC', 50)
        if stc < 25:
            breakdown['stc'] = 5  # Oversold
        elif stc > 75:
            breakdown['stc'] = -4  # Overbought
        else:
            breakdown['stc'] = 1
        
        # Awesome Oscillator (0-5 points)
        ao = indicators.get('AO', 0)
        if ao > 0:
            breakdown['ao'] = 4  # Bullish momentum
        else:
            breakdown['ao'] = -3  # Bearish momentum
        
        # Accelerator Oscillator (0-4 points)
        ac = indicators.get('AC', 0)
        if ac > 0:
            breakdown['ac'] = 3  # Accelerating up
        else:
            breakdown['ac'] = -3  # Accelerating down
        
        # Fisher Transform (0-5 points)
        fisher = indicators.get('Fisher', 0)
        if fisher > 1.5:
            breakdown['fisher'] = -4  # Overbought
        elif fisher < -1.5:
            breakdown['fisher'] = 5  # Oversold
        elif fisher > 0:
            breakdown['fisher'] = 2
        else:
            breakdown['fisher'] = -2
        
        # Vortex Indicator (0-4 points)
        vi_plus = indicators.get('VI_Plus', 1)
        vi_minus = indicators.get('VI_Minus', 1)
        if vi_plus > vi_minus and vi_plus > 1.1:
            breakdown['vortex'] = 4  # Strong uptrend
        elif vi_minus > vi_plus and vi_minus > 1.1:
            breakdown['vortex'] = -3  # Strong downtrend
        elif vi_plus > vi_minus:
            breakdown['vortex'] = 2
        else:
            breakdown['vortex'] = -2
        
        # Balance of Power (0-4 points)
        bop = indicators.get('BOP', 0)
        if bop > 0.5:
            breakdown['bop'] = 4  # Strong buying power
        elif bop < -0.5:
            breakdown['bop'] = -3  # Strong selling power
        elif bop > 0:
            breakdown['bop'] = 2
        else:
            breakdown['bop'] = -2
        
        # Percentage Price Oscillator (0-4 points)
        ppo = indicators.get('PPO', 0)
        if ppo > 2:
            breakdown['ppo'] = 4  # Strong bullish
        elif ppo < -2:
            breakdown['ppo'] = -3  # Strong bearish
        elif ppo > 0:
            breakdown['ppo'] = 2
        else:
            breakdown['ppo'] = -2
        
        # Klinger Oscillator (0-4 points)
        klinger = indicators.get('Klinger', 0)
        if klinger > 500:
            breakdown['klinger'] = 4  # Strong volume momentum up
        elif klinger < -500:
            breakdown['klinger'] = -3  # Strong volume momentum down
        elif klinger > 0:
            breakdown['klinger'] = 2
        else:
            breakdown['klinger'] = -2
        
        # Ease of Movement (0-4 points)
        eom = indicators.get('EOM', 0)
        if eom > 0.1:
            breakdown['eom'] = 4  # Easy upward movement
        elif eom < -0.1:
            breakdown['eom'] = -3  # Easy downward movement
        elif eom > 0:
            breakdown['eom'] = 2
        else:
            breakdown['eom'] = -2
        
        # Mass Index (0-3 points)
        mass_index = indicators.get('Mass_Index', 25)
        if mass_index > 27:
            breakdown['mass_index'] = -3  # Potential reversal
        elif mass_index < 26.5:
            breakdown['mass_index'] = 3  # Stable trend
        else:
            breakdown['mass_index'] = 1
        
        # Coppock Curve (0-4 points)
        coppock = indicators.get('Coppock', 0)
        if coppock > 5:
            breakdown['coppock'] = 4  # Long-term bullish
        elif coppock < -5:
            breakdown['coppock'] = -3  # Long-term bearish
        elif coppock > 0:
            breakdown['coppock'] = 2
        else:
            breakdown['coppock'] = -2
        
        # Relative Momentum Index (0-4 points)
        rmi = indicators.get('RMI', 50)
        if rmi < 30:
            breakdown['rmi'] = 4  # Oversold
        elif rmi > 70:
            breakdown['rmi'] = -3  # Overbought
        else:
            breakdown['rmi'] = 1
        
        # Intraday Momentum Index (0-3 points)
        imi = indicators.get('IMI', 50)
        if imi < 30:
            breakdown['imi'] = 3  # Oversold intraday
        elif imi > 70:
            breakdown['imi'] = -3  # Overbought intraday
        else:
            breakdown['imi'] = 1
        
        # Psychological Line (0-3 points)
        psy = indicators.get('PSY', 50)
        if psy < 25:
            breakdown['psy'] = 3  # Oversold psychology
        elif psy > 75:
            breakdown['psy'] = -3  # Overbought psychology
        else:
            breakdown['psy'] = 1
        
        # Advanced Moving Averages Comparison (0-6 points total)
        kama = indicators.get('KAMA', close)
        hma = indicators.get('HMA', close)
        t3 = indicators.get('T3', close)
        zlema = indicators.get('ZLEMA', close)
        
        # Count how many advanced MAs are above current price
        ma_above_count = 0
        ma_total = 0
        
        for ma_name, ma_value in [('KAMA', kama), ('HMA', hma), ('T3', t3), ('ZLEMA', zlema)]:
            if ma_value and close:
                ma_total += 1
                if close > ma_value:
                    ma_above_count += 1
        
        if ma_total > 0:
            ma_ratio = ma_above_count / ma_total
            if ma_ratio >= 0.75:  # 75% or more MAs below price
                breakdown['advanced_ma'] = 6  # Strong bullish
            elif ma_ratio >= 0.5:  # 50% or more MAs below price
                breakdown['advanced_ma'] = 3  # Bullish
            elif ma_ratio >= 0.25:  # 25% or more MAs below price
                breakdown['advanced_ma'] = -2  # Bearish
            else:  # Less than 25% MAs below price
                breakdown['advanced_ma'] = -5  # Strong bearish
        else:
            breakdown['advanced_ma'] = 0
        
        # Ichimoku Cloud Analysis (0-8 points)
        tenkan = indicators.get('Tenkan_Sen', close)
        kijun = indicators.get('Kijun_Sen', close)
        senkou_a = indicators.get('Senkou_Span_A', close)
        senkou_b = indicators.get('Senkou_Span_B', close)
        
        ichimoku_score = 0
        if tenkan and kijun and close:
            # Tenkan-Kijun cross
            if tenkan > kijun:
                ichimoku_score += 3
            else:
                ichimoku_score -= 2
            
            # Price vs Kijun
            if close > kijun:
                ichimoku_score += 2
            else:
                ichimoku_score -= 2
            
            # Cloud analysis
            if senkou_a and senkou_b:
                cloud_top = max(senkou_a, senkou_b)
                cloud_bottom = min(senkou_a, senkou_b)
                
                if close > cloud_top:
                    ichimoku_score += 3  # Above cloud - bullish
                elif close < cloud_bottom:
                    ichimoku_score -= 3  # Below cloud - bearish
                # Inside cloud is neutral (no points)
        
        breakdown['ichimoku'] = max(-8, min(8, ichimoku_score))
        
        # Keltner Channels (0-4 points)
        kc_upper = indicators.get('KC_Upper', 0)
        kc_lower = indicators.get('KC_Lower', 0)
        if kc_upper and kc_lower and close:
            if close > kc_upper:
                breakdown['keltner'] = -3  # Above upper channel - overbought
            elif close < kc_lower:
                breakdown['keltner'] = 4  # Below lower channel - oversold
            else:
                breakdown['keltner'] = 2  # Within channel - normal
        else:
            breakdown['keltner'] = 0
        
        # Donchian Channels (0-4 points)
        dc_upper = indicators.get('DC_Upper', 0)
        dc_lower = indicators.get('DC_Lower', 0)
        if dc_upper and dc_lower and close:
            dc_position = (close - dc_lower) / (dc_upper - dc_lower + 1e-8)
            if dc_position > 0.8:
                breakdown['donchian'] = -3  # Near upper channel
            elif dc_position < 0.2:
                breakdown['donchian'] = 4  # Near lower channel
            else:
                breakdown['donchian'] = 2  # Middle range
        else:
            breakdown['donchian'] = 0
        
        # Elder Ray Index (0-5 points)
        bull_power = indicators.get('Bull_Power', 0)
        bear_power = indicators.get('Bear_Power', 0)
        if bull_power > 0 and bear_power > 0:
            breakdown['elder_ray'] = 5  # Bulls in control
        elif bull_power < 0 and bear_power < 0:
            breakdown['elder_ray'] = -4  # Bears in control
        elif bull_power > 0:
            breakdown['elder_ray'] = 2  # Bulls stronger
        else:
            breakdown['elder_ray'] = -2  # Bears stronger
        
        return breakdown

    def _classify_traditional_scenario(self, breakdown: dict, indicators: pd.Series, technical_score: int) -> str:
        """
        Classify scenario for traditional technical analysis method
        """
        try:
            rsi = indicators.get('RSI', 50)
            macd = indicators.get('MACD', 0)
            
            # Get key breakdown values
            rsi_score = breakdown.get('rsi', 0)
            macd_score = breakdown.get('macd', 0)
            bollinger_score = breakdown.get('bollinger', 0)
            momentum_score = breakdown.get('momentum', 0)
            ema_score = breakdown.get('ema', 0)
            
            # Score 70+ Analysis
            if technical_score >= 70:
                if (rsi < 35 and rsi_score >= 6) or (bollinger_score >= 4):
                    return "Yet to Rally"
                elif (momentum_score >= 4 and ema_score >= 5) or (macd_score >= 5):
                    return "Already Rallying"
                else:
                    return "Strong Bullish"
            
            # Score 60-69 Analysis  
            elif technical_score >= 60:
                if rsi_score >= 4 and macd_score >= 4:
                    return "Early Recovery"
                elif abs(rsi_score) <= 3 and abs(macd_score) <= 3:
                    return "Mixed Signals"
                else:
                    return "Consolidation"
            
            # Score 50-59 Analysis
            elif technical_score >= 50:
                return "Neutral"
            
            # Score 30-49 Analysis
            elif technical_score >= 30:
                if rsi < 30 and rsi_score >= 6:
                    return "Oversold Bounce"
                elif momentum_score <= -2 or macd_score <= -2:
                    return "Falling Knife"
                else:
                    return "Weak Bearish"
            
            # Score <30 Analysis
            else:
                if rsi < 25 and bollinger_score >= 4:
                    return "Deep Oversold"
                elif momentum_score <= -4 or (macd_score <= -5 and ema_score <= -5):
                    return "Active Downtrend"
                else:
                    return "High Risk"
                    
        except Exception as e:
            logger.error(f"Error classifying traditional scenario: {e}")
            return "Unknown"

    def _add_swing_trading_features(self, features: pd.DataFrame) -> None:
        """
        Add advanced swing trading specific features
        """
        # 1. Multi-timeframe momentum
        for period in self.swing_periods:
            features[f'Momentum_{period}d'] = features['Close'].pct_change(period)
            features[f'Volume_Momentum_{period}d'] = features['Volume'].pct_change(period)
        
        # 2. Swing highs and lows detection
        for period in [5, 10, 20]:
            features[f'Swing_High_{period}'] = features['High'].rolling(period*2+1, center=True).max() == features['High']
            features[f'Swing_Low_{period}'] = features['Low'].rolling(period*2+1, center=True).min() == features['Low']
        
        # 3. Price position within range
        for period in [10, 20, 50]:
            high_period = features['High'].rolling(period).max()
            low_period = features['Low'].rolling(period).min()
            features[f'Price_Position_{period}'] = (features['Close'] - low_period) / (high_period - low_period + 1e-8)
        
        # 4. Volatility-based features
        features['ATR_14'] = self._calculate_atr(features, 14)
        features['Volatility_Ratio'] = features['ATR_14'] / features['Close']
        features['High_Volatility'] = (features['Volatility_Ratio'] > self.volatility_threshold).astype(int)
        
        # 5. Trend strength indicators
        features['ADX'] = self._calculate_adx(features, 14)
        features['Trend_Strength'] = np.where(features['ADX'] > 25, 1, 0)  # Strong trend if ADX > 25
        
        # 6. Mean reversion signals
        for period in [10, 20]:
            sma = features['Close'].rolling(period).mean()
            std = features['Close'].rolling(period).std()
            features[f'Z_Score_{period}'] = (features['Close'] - sma) / (std + 1e-8)
            features[f'Mean_Reversion_Signal_{period}'] = np.where(
                np.abs(features[f'Z_Score_{period}']) > 2, 1, 0
            )
        
        # 7. Breakout signals
        for period in [20, 50]:
            high_period = features['High'].rolling(period).max()
            low_period = features['Low'].rolling(period).min()
            features[f'Breakout_Up_{period}'] = (features['Close'] > high_period.shift(1)).astype(int)
            features[f'Breakout_Down_{period}'] = (features['Close'] < low_period.shift(1)).astype(int)
        
        # 8. Volume-price relationship
        features['Volume_Price_Trend'] = np.where(
            (features['Close'] > features['Close'].shift(1)) & (features['Volume'] > features['Volume'].shift(1)), 1,
            np.where((features['Close'] < features['Close'].shift(1)) & (features['Volume'] > features['Volume'].shift(1)), -1, 0)
        )
        
        # 9. Fibonacci retracement levels (simplified)
        for period in [20, 50]:
            high_period = features['High'].rolling(period).max()
            low_period = features['Low'].rolling(period).min()
            range_period = high_period - low_period
            features[f'Fib_23.6_{period}'] = high_period - 0.236 * range_period
            features[f'Fib_38.2_{period}'] = high_period - 0.382 * range_period
            features[f'Fib_61.8_{period}'] = high_period - 0.618 * range_period
            
            # Distance to Fibonacci levels
            features[f'Dist_Fib_38.2_{period}'] = np.abs(features['Close'] - features[f'Fib_38.2_{period}']) / features['Close']
        
        # 10. Swing trading targets (next 3-5 days)
        for days in [3, 5]:
            features[f'Future_High_{days}d'] = features['High'].shift(-days).rolling(days).max()
            features[f'Future_Low_{days}d'] = features['Low'].shift(-days).rolling(days).min()
            features[f'Swing_Target_{days}d'] = (features[f'Future_High_{days}d'] - features['Close']) / features['Close']
    
    def _calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average True Range"""
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        return true_range.rolling(period).mean()
    
    def _calculate_adx(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate Average Directional Index (simplified)"""
        high_diff = df['High'].diff()
        low_diff = df['Low'].diff()
        
        plus_dm = np.where((high_diff > low_diff) & (high_diff > 0), high_diff, 0)
        minus_dm = np.where((low_diff > high_diff) & (low_diff > 0), low_diff, 0)
        
        atr = self._calculate_atr(df, period)
        plus_di = 100 * (pd.Series(plus_dm).rolling(period).mean() / atr)
        minus_di = 100 * (pd.Series(minus_dm).rolling(period).mean() / atr)
        
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-8)
        adx = dx.rolling(period).mean()
        
        return adx
    
    def _convert_to_json_serializable(self, obj):
        """Convert numpy types and other non-serializable objects to JSON-serializable types"""
        if isinstance(obj, dict):
            return {key: self._convert_to_json_serializable(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_json_serializable(item) for item in obj]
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
    
    def _cleanup_prediction_cache(self):
        """Remove old prediction cache entries"""
        current_time = time.time()
        keys_to_remove = []
        
        for key, (cache_time, _) in self.prediction_cache.items():
            if current_time - cache_time > 60:  # Remove entries older than 1 minute
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.prediction_cache[key]
        
        if keys_to_remove:
            logger.info(f"Cleaned up {len(keys_to_remove)} old prediction cache entries")
    
    def _add_interval_specific_features(self, features: pd.DataFrame, interval: str) -> None:
        """
        Add features specific to the time interval being predicted
        """
        if interval in ["5m", "15m"]:
            # Sub-hourly features for scalping/high-frequency trading
            # Very short-term momentum
            for period in [3, 6, 12]:  # 15min, 30min, 1hour for 5m; 45min, 1.5h, 3h for 15m
                features[f'Scalp_Momentum_{period}p'] = features['Close'].pct_change(period)
                features[f'Scalp_Volume_Change_{period}p'] = features['Volume'].pct_change(period)
            
            # Ultra-short volatility
            features['Scalp_Volatility'] = features['Close'].rolling(20).std()  # Recent volatility
            
            # Minute-level support/resistance
            features[f'Support_{interval}'] = features['Low'].rolling(10).min()
            features[f'Resistance_{interval}'] = features['High'].rolling(10).max()
            
            # Price action patterns for scalping
            features['Recent_High_Break'] = (features['Close'] > features['High'].rolling(5).max().shift(1)).astype(int)
            features['Recent_Low_Break'] = (features['Close'] < features['Low'].rolling(5).min().shift(1)).astype(int)
            
        elif interval == "1h":
            # Hourly-specific features for intraday trading
            # Short-term momentum (last few hours)
            for period in [2, 4, 6]:
                features[f'Hourly_Momentum_{period}h'] = features['Close'].pct_change(period)
                features[f'Hourly_Volume_Change_{period}h'] = features['Volume'].pct_change(period)
            
            # Intraday volatility
            features['Intraday_Volatility'] = features['Close'].rolling(12).std()  # 12 hours
            
            # Hour-of-day effects (if datetime index available)
            if 'Date' in features.columns:
                try:
                    features['Hour'] = pd.to_datetime(features['Date']).dt.hour
                    features['Is_Market_Open'] = ((features['Hour'] >= 9) & (features['Hour'] <= 16)).astype(int)
                    features['Is_Power_Hour'] = ((features['Hour'] >= 15) & (features['Hour'] <= 16)).astype(int)
                except:
                    pass
            
            # Short-term support/resistance
            features['Support_1h'] = features['Low'].rolling(6).min()
            features['Resistance_1h'] = features['High'].rolling(6).max()
            
        elif interval == "1d":
            # Daily-specific features for swing trading
            # Multi-day momentum
            for period in [3, 5, 10]:
                features[f'Daily_Momentum_{period}d'] = features['Close'].pct_change(period)
                features[f'Daily_Volume_Trend_{period}d'] = features['Volume'].rolling(period).mean()
            
            # Daily volatility patterns
            features['Daily_Volatility'] = features['Close'].rolling(20).std()
            
            # Day-of-week effects (if datetime index available)
            if 'Date' in features.columns:
                try:
                    features['DayOfWeek'] = pd.to_datetime(features['Date']).dt.dayofweek
                    features['Is_Monday'] = (features['DayOfWeek'] == 0).astype(int)
                    features['Is_Friday'] = (features['DayOfWeek'] == 4).astype(int)
                    features['Is_Weekend_Effect'] = ((features['DayOfWeek'] == 0) | (features['DayOfWeek'] == 4)).astype(int)
                except:
                    pass
            
            # Medium-term support/resistance
            features['Support_Daily'] = features['Low'].rolling(20).min()
            features['Resistance_Daily'] = features['High'].rolling(20).max()
            
        elif interval == "1wk":
            # Weekly-specific features for position trading
            # Long-term momentum
            for period in [4, 8, 12]:  # 4, 8, 12 weeks
                features[f'Weekly_Momentum_{period}w'] = features['Close'].pct_change(period)
                features[f'Weekly_Volume_Trend_{period}w'] = features['Volume'].rolling(period).mean()
            
            # Weekly volatility patterns
            features['Weekly_Volatility'] = features['Close'].rolling(12).std()  # 12 weeks
            
            # Monthly effects
            if 'Date' in features.columns:
                try:
                    features['Month'] = pd.to_datetime(features['Date']).dt.month
                    features['Quarter'] = pd.to_datetime(features['Date']).dt.quarter
                    features['Is_Q1'] = (features['Quarter'] == 1).astype(int)
                    features['Is_Q4'] = (features['Quarter'] == 4).astype(int)
                except:
                    pass
            
            # Long-term support/resistance
            features['Support_Weekly'] = features['Low'].rolling(52).min()  # 1 year
            features['Resistance_Weekly'] = features['High'].rolling(52).max()  # 1 year
        
        # Common interval-agnostic enhancements
        # Relative position within recent range
        if interval in ["5m", "15m"]:
            lookback = 10  # Very short lookback for scalping
        elif interval == "1h":
            lookback = 6
        elif interval == "1d":
            lookback = 20
        else:
            lookback = 12
            
        recent_high = features['High'].rolling(lookback).max()
        recent_low = features['Low'].rolling(lookback).min()
        features[f'Position_In_Range_{interval}'] = (features['Close'] - recent_low) / (recent_high - recent_low + 1e-8)
        
        # Interval-specific trend strength
        features[f'Trend_Strength_{interval}'] = features['Close'].rolling(lookback).apply(
            lambda x: 1 if x.iloc[-1] > x.iloc[0] else -1 if x.iloc[-1] < x.iloc[0] else 0
        )
    

    
    def debug_1h_calculation(self, symbol: str = "SOL-USD"):
        """
        Debug function to test 1h calculation with current time
        """
        import pytz
        from datetime import datetime, timedelta
        
        current_time = datetime.now(pytz.UTC)
        
        # Simulate different scenarios
        scenarios = [
            # Scenario 1: Candle just started (5 minutes ago)
            current_time.replace(minute=5, second=0, microsecond=0),
            # Scenario 2: Mid-candle (30 minutes ago)
            current_time.replace(minute=30, second=0, microsecond=0),
            # Scenario 3: Near end of candle (55 minutes ago)
            current_time.replace(minute=55, second=0, microsecond=0),
        ]
        
        for i, test_current in enumerate(scenarios):
            print(f"\n=== SCENARIO {i+1} ===")
            print(f"Current time: {test_current}")
            
            # Simulate last data time (previous hour boundary)
            last_data_time = test_current.replace(minute=0, second=0, microsecond=0)
            print(f"Last data time: {last_data_time}")
            
            # Calculate next candle time
            next_candle = self._calculate_next_candle_time(last_data_time, "1h", test_current)
            print(f"Next candle time: {next_candle}")
            
            # Calculate time remaining
            time_remaining = next_candle - test_current
            minutes_remaining = int(time_remaining.total_seconds() / 60)
            print(f"Minutes remaining: {minutes_remaining}")
            
            # Expected: Should be close to (60 - current_minute)
            expected_minutes = 60 - test_current.minute
            print(f"Expected minutes: {expected_minutes}")
            print(f"Difference: {abs(minutes_remaining - expected_minutes)} minutes")

    def _calculate_next_candle_time(self, last_data_time, interval: str, current_time = None):
        """
        Calculate the next candle close time based on the last data timestamp and interval
        """
        import pytz
        from datetime import datetime, timedelta
        
        if current_time is None:
            current_time = datetime.now(pytz.UTC)
        
        # Ensure both times have timezone info
        if hasattr(last_data_time, 'tzinfo') and last_data_time.tzinfo is None:
            last_data_time = last_data_time.replace(tzinfo=pytz.UTC)
        if hasattr(current_time, 'tzinfo') and current_time.tzinfo is None:
            current_time = current_time.replace(tzinfo=pytz.UTC)
        
        # For crypto markets (24/7), use UTC. For stocks, use IST
        # Detect if this is crypto based on symbol (this would need to be passed in)
        # For now, let's use UTC for hourly (crypto-friendly) and IST for daily/weekly (stock-friendly)
        
        if interval == "1h":
            # Use UTC for hourly (crypto markets are 24/7 global)
            timezone = pytz.UTC
            last_data_tz = last_data_time.astimezone(timezone)
            current_tz = current_time.astimezone(timezone)
        else:
            # Use IST for daily/weekly (Indian stock markets)
            timezone = pytz.timezone('Asia/Kolkata')
            last_data_tz = last_data_time.astimezone(timezone)
            current_tz = current_time.astimezone(timezone)
        
        logger.info(f"_calculate_next_candle_time: interval={interval}, timezone={timezone}, last_data_tz={last_data_tz}, current_tz={current_tz}")
        
        if interval == "1h":
            # For hourly candles, find the next hour boundary
            # If last data is at 14:35 UTC, next candle closes at 15:00 UTC
            last_data_hour = last_data_tz.replace(minute=0, second=0, microsecond=0)
            next_candle = last_data_hour + timedelta(hours=1)
            
            # If the calculated time is in the past, use current time rounded up to next hour
            if next_candle < current_tz:
                logger.info(f"1H: Calculated time {next_candle} is in past, using current time")
                current_hour = current_tz.replace(minute=0, second=0, microsecond=0)
                # Always go to next hour boundary
                next_candle = current_hour + timedelta(hours=1)
            
            logger.info(f"1H: Last data hour={last_data_hour}, Next candle={next_candle}")
                
        elif interval == "1d":
            # Next daily candle: next trading day at 3:30 PM IST
            next_day = last_data_tz + timedelta(days=1)
            
            # Skip weekends
            while next_day.weekday() >= 5:  # Saturday=5, Sunday=6
                next_day += timedelta(days=1)
            
            next_candle = next_day.replace(hour=15, minute=30, second=0, microsecond=0)
            
            # If the calculated time is in the past, find next trading day from current time
            if next_candle.astimezone(pytz.UTC) < current_time:
                logger.info(f"1D: Calculated time {next_candle} is in past, using current time")
                next_day = current_tz + timedelta(days=1)
                while next_day.weekday() >= 5:
                    next_day += timedelta(days=1)
                next_candle = next_day.replace(hour=15, minute=30, second=0, microsecond=0)
                
        elif interval == "1wk":
            # Next weekly candle: next Friday at 3:30 PM IST
            days_until_friday = (4 - last_data_tz.weekday()) % 7  # Friday is weekday 4
            if days_until_friday == 0:  # Last data was on Friday
                next_friday = last_data_tz + timedelta(days=7)  # Next Friday
            else:
                next_friday = last_data_tz + timedelta(days=days_until_friday)
            
            next_candle = next_friday.replace(hour=15, minute=30, second=0, microsecond=0)
            
            # If the calculated time is in the past, find next Friday from current time
            if next_candle.astimezone(pytz.UTC) < current_time:
                logger.info(f"1W: Calculated time {next_candle} is in past, using current time")
                days_until_friday = (4 - current_tz.weekday()) % 7
                if days_until_friday == 0:
                    next_friday = current_tz + timedelta(days=7)
                else:
                    next_friday = current_tz + timedelta(days=days_until_friday)
                next_candle = next_friday.replace(hour=15, minute=30, second=0, microsecond=0)
                
        else:
            # Default: next day at market close
            next_day = last_data_tz + timedelta(days=1)
            next_candle = next_day.replace(hour=15, minute=30, second=0, microsecond=0)
            
            if next_candle.astimezone(pytz.UTC) < current_time:
                logger.info(f"Default: Calculated time {next_candle} is in past, using current time")
                next_day = current_tz + timedelta(days=1)
                next_candle = next_day.replace(hour=15, minute=30, second=0, microsecond=0)
        
        result = next_candle.astimezone(pytz.UTC)
        logger.info(f"_calculate_next_candle_time result: {result} (Local: {result.astimezone(timezone)})")
        return result
    
    def _validate_candle_timing(self, last_data_time: datetime, prediction_time: datetime, interval: str) -> bool:
        """
        Validate that the prediction time makes sense relative to the last data time
        """
        import pytz
        from datetime import timedelta
        
        # Convert to UTC for comparison
        if last_data_time.tzinfo is None:
            last_data_time = last_data_time.replace(tzinfo=pytz.UTC)
        if prediction_time.tzinfo is None:
            prediction_time = prediction_time.replace(tzinfo=pytz.UTC)
        
        time_diff = prediction_time - last_data_time
        
        if interval == "1h":
            # Should be approximately 1 hour ahead
            expected_min = timedelta(minutes=45)  # Allow some flexibility
            expected_max = timedelta(hours=2)     # But not too far
        elif interval == "1d":
            # Should be 1-4 days ahead (accounting for weekends)
            expected_min = timedelta(hours=12)
            expected_max = timedelta(days=5)
        elif interval == "1wk":
            # Should be 1-14 days ahead
            expected_min = timedelta(days=1)
            expected_max = timedelta(days=14)
        else:
            # Default validation
            expected_min = timedelta(hours=1)
            expected_max = timedelta(days=7)
        
        is_valid = expected_min <= time_diff <= expected_max
        
        if not is_valid:
            logger.warning(f"Candle timing validation failed for {interval}: "
                         f"Last data: {last_data_time}, Prediction: {prediction_time}, "
                         f"Diff: {time_diff}, Expected: {expected_min} to {expected_max}")
        
        return is_valid

    def _get_swing_trading_signals(self, features: pd.DataFrame) -> Dict[str, Any]:
        """Generate swing trading specific signals"""
        latest = features.iloc[-1]
        
        signals = {
            'trend_strength': 'Strong' if latest.get('ADX', 0) > 25 else 'Weak',
            'volatility_regime': 'High' if latest.get('High_Volatility', 0) == 1 else 'Low',
            'mean_reversion_signal': latest.get('Mean_Reversion_Signal_20', 0) == 1,
            'breakout_signal': latest.get('Breakout_Up_20', 0) == 1 or latest.get('Breakout_Down_20', 0) == 1,
            'volume_confirmation': latest.get('Volume_Price_Trend', 0) != 0,
            'swing_position': 'Overbought' if latest.get('Price_Position_20', 0.5) > 0.8 else 'Oversold' if latest.get('Price_Position_20', 0.5) < 0.2 else 'Neutral'
        }
        
        return signals
    
    def prepare_features(self, stock_data: pd.DataFrame, indicators: pd.DataFrame, interval: str = "1d", symbol: str = "unknown") -> pd.DataFrame:
        """
        Prepare features for ML models with caching and interval-specific processing
        """
        # Create hash for caching including interval and symbol
        data_hash = hashlib.md5(
            pd.util.hash_pandas_object(stock_data).values.tobytes() + 
            pd.util.hash_pandas_object(indicators).values.tobytes() +
            interval.encode() +
            symbol.encode()
        ).hexdigest()
        
        # Check cache
        if data_hash in self.model_cache:
            cache_time, cached_features = self.model_cache[data_hash]
            if time.time() - cache_time < self.cache_ttl:
                logger.info("Using cached features")
                return cached_features
        
        # Vectorized operations for better performance
        features = pd.DataFrame(index=stock_data.index)
        
        # Price-based features (vectorized)
        price_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
        features[price_cols] = stock_data[price_cols]
        
        # Technical indicators (vectorized assignment)
        available_indicators = [col for col in self.feature_columns if col in indicators.columns]
        features[available_indicators] = indicators[available_indicators]
        
        # Clean data: Replace inf and nan values
        features = features.replace([np.inf, -np.inf], np.nan)
        
        # Debug: Check data types
        logger.info(f"Feature data types for {symbol}: {features.dtypes.to_dict()}")
        logger.info(f"Feature shape: {features.shape}")
        
        # Check for data quality issues BEFORE filling - only check numeric columns
        numeric_features = features.select_dtypes(include=[np.number])
        
        if numeric_features.isnull().any().any():
            null_cols = numeric_features.columns[numeric_features.isnull().any()].tolist()
            logger.error(f"Numeric features contain NaN values in columns: {null_cols}")
            raise ValueError(f"Data quality issue: NaN values in {null_cols}")
        
        if np.isinf(numeric_features.values).any():
            inf_mask = np.isinf(numeric_features.values)
            inf_cols = numeric_features.columns[inf_mask.any(axis=0)].tolist()
            logger.error(f"Numeric features contain inf values in columns: {inf_cols}")
            raise ValueError(f"Data quality issue: Inf values in {inf_cols}")
        
        # Only fill if we have valid data to fill with
        features = features.fillna(method='ffill').fillna(method='bfill')
        
        # Optimized lag features using numpy
        close_values = features['Close'].values
        volume_values = features['Volume'].values
        
        for lag in [1, 2, 3]:
            features[f'Close_lag_{lag}'] = np.concatenate([np.full(lag, np.nan), close_values[:-lag]])
            features[f'Volume_lag_{lag}'] = np.concatenate([np.full(lag, np.nan), volume_values[:-lag]])
        
        # Advanced Swing Trading Features
        self._add_swing_trading_features(features)
        
        # Vectorized momentum calculations
        features['Price_Momentum_3d'] = features['Close'].pct_change(3)
        features['Price_Momentum_7d'] = features['Close'].pct_change(7)
        features['Volume_Ratio'] = features['Volume'] / features['Volume'].rolling(10, min_periods=1).mean()
        
        # Optimized support/resistance levels
        high_20 = features['High'].rolling(20, min_periods=1).max()
        low_20 = features['Low'].rolling(20, min_periods=1).min()
        features['Distance_to_High'] = (high_20 - features['Close']) / features['Close']
        features['Distance_to_Low'] = (features['Close'] - low_20) / features['Close']
        
        # Target variables - adjust shift based on prediction timeframe
        # Interval-specific target creation
        if interval in ["5m", "15m"]:
            shift_periods = 1  # Predict next 5m/15m candle
            prediction_horizon = f"Next {interval.upper()} Candle"
        elif interval == "1h":
            shift_periods = 1  # Predict next hour
            prediction_horizon = "1 Hour"
        elif interval == "1d":
            shift_periods = 1  # Predict next day
            prediction_horizon = "1 Day"
        elif interval == "1wk":
            shift_periods = 1  # Predict next week
            prediction_horizon = "1 Week"
        else:
            shift_periods = 1  # Default
            prediction_horizon = "1 Period"
        
        features['Next_Close'] = features['Close'].shift(-shift_periods)
        features['Price_Direction'] = (features['Next_Close'] > features['Close']).astype(int)
        
        # Add interval-specific features
        self._add_interval_specific_features(features, interval)
        
        # Final data cleaning: Remove any remaining inf/nan values
        features = features.replace([np.inf, -np.inf], np.nan)
        
        # Drop rows with NaN values - but be more selective to preserve data
        # Only drop rows where essential features are NaN, not target variables
        essential_cols = ['Close', 'Volume', 'Open', 'High', 'Low']
        available_essential = [col for col in essential_cols if col in features.columns]
        
        # First, drop rows where essential OHLCV data is missing
        features = features.dropna(subset=available_essential)
        
        # For target variables, only drop the last few rows that have NaN due to forward shift
        # Keep all other rows for training, even if some advanced indicators are NaN
        target_cols = ['Next_Close', 'Price_Direction']
        features_with_targets = features.dropna(subset=target_cols)
        
        logger.info(f"Data cleaning for {symbol}: {len(features)} total rows, {len(features_with_targets)} with valid targets")
        
        logger.info(f"Data cleaning for {symbol}: {len(features)} total rows, {len(features_with_targets)} with valid targets")
        
        # Use the dataset with valid targets for training, but keep all data for the latest prediction
        if len(features_with_targets) > 0:
            # Use features with targets for model training
            features = features_with_targets
        else:
            # If no valid targets (shouldn't happen), use all available data
            logger.warning(f"No valid target data for {symbol}, using all available features")
        
        # Final validation - NO FALLBACKS - only check numeric columns
        numeric_features = features.select_dtypes(include=[np.number])
        
        # More lenient validation - allow some NaN in non-essential columns
        essential_numeric_cols = [col for col in ['Close', 'Volume', 'Open', 'High', 'Low'] if col in numeric_features.columns]
        
        if len(essential_numeric_cols) > 0:
            essential_numeric_data = numeric_features[essential_numeric_cols]
            if essential_numeric_data.isnull().any().any():
                null_cols = essential_numeric_cols[essential_numeric_data.isnull().any()].tolist()
                logger.error(f"Essential numeric features contain NaN values in columns: {null_cols}")
                raise ValueError(f"Data quality issue: NaN values in essential columns {null_cols}")
            
            if np.isinf(essential_numeric_data.values).any():
                inf_mask = np.isinf(essential_numeric_data.values)
                inf_cols = essential_numeric_data.columns[inf_mask.any(axis=0)].tolist()
                logger.error(f"Essential numeric features contain inf values in columns: {inf_cols}")
                raise ValueError(f"Data quality issue: Inf values in essential columns {inf_cols}")
        
        if len(features) == 0:
            logger.error(f"No valid features remaining after cleaning for {symbol}")
            raise ValueError(f"No valid data for {symbol} after cleaning")
        
        # Cache the result
        self.model_cache[data_hash] = (time.time(), features.copy())
        
        if len(features) > 0:
            up_ratio = features['Price_Direction'].mean()
            logger.info(f"Training data: {up_ratio:.2%} UP days, {1-up_ratio:.2%} DOWN days")
        
        return features
    
    async def train_models_async(self, features: pd.DataFrame, interval: str = "1d") -> Dict[str, Any]:
        """
        Train multiple ML models asynchronously for better performance
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self.train_models, features, interval)
    
    def train_models(self, features: pd.DataFrame, interval: str = "1d") -> Dict[str, Any]:
        """
        Train XGBoost models only for faster performance - interval-specific
        """
        start_time = time.time()
        
        # Prepare training data
        feature_cols = [col for col in features.columns 
                       if col not in ['Next_Close', 'Price_Direction']]
        
        X = features[feature_cols]
        y_price = features['Next_Close']
        y_direction = features['Price_Direction']
        
        # Optimized data splitting
        split_idx = int(len(X) * 0.8)
        X_train, X_test = X.iloc[:split_idx], X.iloc[split_idx:]
        y_price_train, y_price_test = y_price.iloc[:split_idx], y_price.iloc[split_idx:]
        y_dir_train, y_dir_test = y_direction.iloc[:split_idx], y_direction.iloc[split_idx:]
        
        models_performance = {}
        
        # Initialize interval-specific models if not exists
        if interval not in self.models:
            self.models[interval] = {}
        
        # XGBoost for price prediction
        xgb_price_model = xgb.XGBRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.9,
            colsample_bytree=0.9,
            n_jobs=-1,
            random_state=42,
            verbosity=0
        )
        xgb_price_model.fit(X_train, y_price_train)
        xgb_price_pred = xgb_price_model.predict(X_test)
        xgb_price_mse = mean_squared_error(y_price_test, xgb_price_pred)
        
        self.models[interval]['xgboost_price'] = xgb_price_model
        models_performance['xgboost_price'] = {'mse': xgb_price_mse}
        
        # XGBoost for direction prediction
        xgb_direction_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            subsample=0.9,
            colsample_bytree=0.9,
            n_jobs=-1,
            random_state=42,
            scale_pos_weight=1,
            verbosity=0
        )
        xgb_direction_model.fit(X_train, y_dir_train)
        xgb_dir_pred = xgb_direction_model.predict(X_test)
        xgb_dir_acc = accuracy_score(y_dir_test, xgb_dir_pred)
        
        self.models[interval]['xgboost_direction'] = xgb_direction_model
        models_performance['xgboost_direction'] = {'accuracy': xgb_dir_acc}
        
        # Store feature columns for this interval (no scaler needed for XGBoost)
        self.models[interval]['feature_columns'] = feature_cols
        
        training_time = time.time() - start_time
        logger.info(f"XGBoost models trained for {interval} in {training_time:.2f}s: {models_performance}")
        return models_performance
    
    async def predict_async(self, stock_data: pd.DataFrame, indicators: pd.DataFrame, 
                           model_type: str = "xgboost", interval: str = "1d", symbol: str = "unknown") -> Dict[str, Any]:
        """
        Async wrapper for predictions
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, self.predict, stock_data, indicators, model_type, interval, symbol)
    
    def predict(self, stock_data: pd.DataFrame, indicators: pd.DataFrame, 
                model_type: str = "xgboost", interval: str = "1d", symbol: str = "unknown") -> Dict[str, Any]:
        """
        Make predictions using trained models with caching
        """
        try:
            start_time = time.time()
            
            # Clean old cache entries periodically
            if time.time() - self.last_cache_cleanup > 60:  # Every 1 minute for more aggressive cleanup
                self._cleanup_prediction_cache()
                self.last_cache_cleanup = time.time()
            
            # Log prediction request for debugging
            logger.info(f"Prediction request: {symbol} - {interval} - {model_type}")
            
            # Create cache key including symbol, interval and current time for freshness
            current_time_key = int(time.time() / 300)  # 5-minute time buckets for stable predictions
            data_hash = hashlib.md5(pd.util.hash_pandas_object(stock_data.tail(5)).values.tobytes()).hexdigest()[:8]
            cache_key = f"{symbol}_{model_type}_{interval}_{current_time_key}_{data_hash}"
            
            # Check prediction cache with very short duration for real-time updates
            if cache_key in self.prediction_cache:
                cache_time, cached_result = self.prediction_cache[cache_key]
                if time.time() - cache_time < 300:  # 5-minute cache for stable predictions
                    logger.info(f"Using cached prediction for {symbol}")
                    
                    # TEMPORARY: For debugging 1h issues, skip cache
                    if interval == "1h":
                        logger.warning(f"1H DEBUG: Skipping cache to test fresh calculation")
                        del self.prediction_cache[cache_key]
                    else:
                        return cached_result
                else:
                    # Remove expired cache entry
                    del self.prediction_cache[cache_key]
                    logger.info(f"Expired cache removed for {symbol}")
            
            # Prepare features with interval-specific processing
            features = self.prepare_features(stock_data, indicators, interval, symbol)
            
            if features.empty:
                raise ValueError("No features available for prediction")
            
            # Train models if not already trained for this interval
            if interval not in self.models or 'xgboost_price' not in self.models[interval]:
                logger.info(f"Training models for interval: {interval}")
                self.train_models(features, interval)
            
            # Get the trained feature columns for this interval
            trained_feature_cols = self.models[interval]['feature_columns']
            
            # Get latest features for prediction - handle missing features gracefully
            available_features = [col for col in trained_feature_cols if col in features.columns]
            prediction_features = features[available_features].iloc[-1:].copy()
            
            # Fill missing features with reasonable defaults
            for missing_col in [col for col in trained_feature_cols if col not in available_features]:
                if 'RSI' in missing_col:
                    prediction_features[missing_col] = 50  # Neutral RSI
                elif 'Volume' in missing_col:
                    prediction_features[missing_col] = features['Volume'].iloc[-1] if 'Volume' in features.columns else 1000
                elif 'Close' in missing_col or 'Price' in missing_col:
                    prediction_features[missing_col] = features['Close'].iloc[-1] if 'Close' in features.columns else 100
                elif 'Hourly' in missing_col or '1h' in missing_col:
                    prediction_features[missing_col] = 0  # Hourly features don't exist in daily/weekly data
                elif 'Daily' in missing_col or '1d' in missing_col:
                    prediction_features[missing_col] = 0  # Daily features don't exist in hourly/weekly data
                elif 'Weekly' in missing_col or '1w' in missing_col:
                    prediction_features[missing_col] = 0  # Weekly features don't exist in hourly/daily data
                else:
                    prediction_features[missing_col] = 0  # Default to 0 for other indicators
            
            # Ensure feature order matches training
            prediction_features = prediction_features[trained_feature_cols]
            
            logger.info(f"Using {len(available_features)}/{len(trained_feature_cols)} available features for {interval}, filled {len(trained_feature_cols) - len(available_features)} missing features")
            
            # Use XGBoost models for this interval
            predicted_price = self.models[interval]['xgboost_price'].predict(prediction_features)[0]
            direction_prob = self.models[interval]['xgboost_direction'].predict_proba(prediction_features)[0][1]
            
            # Log the raw probability
            logger.info(f"Raw direction probability: {direction_prob:.3f} for {symbol}")
            
            # Enhanced direction probability adjustment for hourly data
            if interval == "1h":
                # For hourly data, add more variation based on technical indicators
                latest_indicators = indicators.iloc[-1]
                
                # Get multiple technical signals for better hourly predictions
                rsi = latest_indicators.get('RSI', 50)
                macd = latest_indicators.get('MACD', 0)
                macd_signal = latest_indicators.get('MACD_Signal', 0)
                bb_upper = latest_indicators.get('BB_Upper', 0)
                bb_lower = latest_indicators.get('BB_Lower', 0)
                volume_sma = latest_indicators.get('Volume_SMA', 1)
                current_volume = stock_data['Volume'].iloc[-1]
                
                # Calculate additional bias for hourly predictions
                hourly_bias = 0
                
                # RSI-based bias (stronger for hourly)
                if rsi < 25:  # Very oversold
                    hourly_bias += 0.15
                elif rsi < 35:  # Oversold
                    hourly_bias += 0.08
                elif rsi > 75:  # Very overbought
                    hourly_bias -= 0.15
                elif rsi > 65:  # Overbought
                    hourly_bias -= 0.08
                
                # MACD momentum bias
                macd_diff = macd - macd_signal
                if abs(macd_diff) > 0.1:  # Strong MACD signal
                    hourly_bias += 0.1 if macd_diff > 0 else -0.1
                
                # Volume bias (high volume = more reliable signals)
                volume_ratio = current_volume / volume_sma if volume_sma > 0 else 1
                if volume_ratio > 1.5:  # High volume
                    hourly_bias *= 1.2  # Amplify bias
                elif volume_ratio < 0.7:  # Low volume
                    hourly_bias *= 0.5  # Reduce bias
                
                # Bollinger Bands position
                if bb_upper > 0 and bb_lower > 0:
                    current_price = stock_data['Close'].iloc[-1]
                    bb_position = (current_price - bb_lower) / (bb_upper - bb_lower)
                    if bb_position < 0.2:  # Near lower band
                        hourly_bias += 0.05
                    elif bb_position > 0.8:  # Near upper band
                        hourly_bias -= 0.05
                
                # Apply hourly bias
                direction_prob = max(0.1, min(0.9, direction_prob + hourly_bias))
                logger.info(f"1H Enhanced: {symbol} - Original: {direction_prob - hourly_bias:.3f}, Hourly bias: {hourly_bias:.3f}, Final: {direction_prob:.3f}")
            
            # Ensure minimum confidence threshold with balanced adjustment
            if abs(direction_prob - 0.5) < 0.1:
                # Use more balanced adjustment based on technical indicators
                latest_indicators = indicators.iloc[-1]
                
                # Get some key technical signals for better direction determination
                rsi = latest_indicators.get('RSI', 50)
                macd = latest_indicators.get('MACD', 0)
                macd_signal = latest_indicators.get('MACD_Signal', 0)
                
                # More sophisticated direction adjustment
                technical_bias = 0
                if rsi < 30:  # Oversold - bullish
                    technical_bias += 0.1
                elif rsi > 70:  # Overbought - bearish
                    technical_bias -= 0.1
                
                if macd > macd_signal:  # MACD bullish
                    technical_bias += 0.05
                else:  # MACD bearish
                    technical_bias -= 0.05
                
                # Apply technical bias
                direction_prob = max(0.1, min(0.9, direction_prob + technical_bias))
                logger.info(f"Adjusted direction probability: {direction_prob:.3f} (technical_bias: {technical_bias:.3f})")
            
            # Determine direction and confidence with interval-specific adjustments
            direction = "UP" if direction_prob > 0.5 else "DOWN"
            base_confidence = max(direction_prob, 1 - direction_prob)
            
            logger.info(f"Final direction: {direction} with base confidence: {base_confidence:.3f} for {symbol}")
            
            # Adjust confidence based on interval (shorter intervals are inherently less predictable)
            if interval in ["5m", "15m"]:
                confidence = base_confidence * 0.75  # Lower confidence for very short intervals
            elif interval == "1h":
                confidence = base_confidence * 0.85  # Reduce confidence for hourly predictions
            elif interval == "1d":
                confidence = base_confidence * 1.0   # Normal confidence for daily
            elif interval == "1wk":
                confidence = base_confidence * 1.05  # Slightly higher confidence for weekly
            else:
                confidence = base_confidence
            
            # Properly clamp confidence to realistic range
            confidence = min(max(confidence, 0.15), 0.95)  # 15% to 95% range
            
            current_price = float(stock_data['Close'].iloc[-1])
            
            # Use the ML model's raw prediction with realistic adjustments
            raw_change_pct = abs(predicted_price - current_price) / current_price
            
            # Add technical indicator-based variation for more realistic predictions
            latest_indicators = indicators.iloc[-1]
            rsi = latest_indicators.get('RSI', 50)
            macd = latest_indicators.get('MACD', 0)
            macd_signal = latest_indicators.get('MACD_Signal', 0)
            atr = latest_indicators.get('ATR', 0)
            volume_ratio = latest_indicators.get('Volume_Ratio', 1.0)
            
            # Calculate a more nuanced prediction based on multiple factors
            import random
            random.seed(hash(symbol + interval) % 2147483647)  # Deterministic but varied per symbol
            
            # Base the prediction more on the actual ML model output
            base_change = raw_change_pct
            
            # Add technical analysis adjustments (smaller, more realistic)
            technical_adjustment = 1.0
            
            # RSI influence (subtle)
            if rsi < 30:
                technical_adjustment *= random.uniform(1.1, 1.3)  # Oversold - potential bounce
            elif rsi > 70:
                technical_adjustment *= random.uniform(1.1, 1.3)  # Overbought - potential correction
            elif 40 <= rsi <= 60:
                technical_adjustment *= random.uniform(0.7, 0.9)  # Neutral - smaller moves
            else:
                technical_adjustment *= random.uniform(0.9, 1.1)  # Normal variation
            
            # MACD influence (subtle)
            macd_strength = abs(macd - macd_signal) if macd_signal != 0 else 0
            if macd_strength > 0.1:
                technical_adjustment *= random.uniform(1.05, 1.15)  # Strong signal
            else:
                technical_adjustment *= random.uniform(0.95, 1.05)  # Weak signal
            
            # Volume influence (subtle)
            if volume_ratio > 1.5:  # High volume
                technical_adjustment *= random.uniform(1.05, 1.2)
            elif volume_ratio < 0.7:  # Low volume
                technical_adjustment *= random.uniform(0.8, 0.95)
            
            # Apply technical adjustment
            adjusted_change = base_change * technical_adjustment
            
            # Add some natural variation based on symbol characteristics
            symbol_variation = random.uniform(0.8, 1.2)
            final_raw_change = adjusted_change * symbol_variation
            
            # Set realistic bounds that allow for natural variation
            if interval in ["5m", "15m"]:
                # Very short intervals: Most moves should be 0.1% to 1%, with rare moves up to 2%
                if final_raw_change < 0.001:
                    final_change_pct = random.uniform(0.001, 0.003)  # 0.1% to 0.3%
                elif final_raw_change > 0.015:
                    final_change_pct = random.uniform(0.008, 0.02)   # 0.8% to 2% for strong signals
                else:
                    final_change_pct = final_raw_change
            elif interval == "1h":
                # Hourly: Most moves should be 0.2% to 3%, with rare moves up to 5%
                if final_raw_change < 0.002:
                    final_change_pct = random.uniform(0.002, 0.008)  # 0.2% to 0.8%
                elif final_raw_change > 0.03:
                    final_change_pct = random.uniform(0.02, 0.05)   # 2% to 5% for strong signals
                else:
                    final_change_pct = final_raw_change
                    
            elif interval == "1d":
                # Daily: Most moves should be 0.5% to 6%, with strong moves up to 10%
                if final_raw_change < 0.005:
                    final_change_pct = random.uniform(0.005, 0.015)  # 0.5% to 1.5%
                elif final_raw_change > 0.08:
                    final_change_pct = random.uniform(0.06, 0.10)   # 6% to 10% for strong signals
                else:
                    final_change_pct = final_raw_change
                    
            elif interval == "1wk":
                # Weekly: Most moves should be 1% to 12%, with strong moves up to 20%
                if final_raw_change < 0.01:
                    final_change_pct = random.uniform(0.01, 0.03)   # 1% to 3%
                elif final_raw_change > 0.15:
                    final_change_pct = random.uniform(0.12, 0.20)   # 12% to 20% for strong signals
                else:
                    final_change_pct = final_raw_change
            else:
                final_change_pct = final_raw_change
            
            # Apply the direction
            if direction == "UP":
                predicted_price = current_price * (1 + final_change_pct)
            else:
                predicted_price = current_price * (1 - final_change_pct)
            
            # Log the final prediction for debugging
            final_change_pct = ((predicted_price - current_price) / current_price) * 100
            logger.info(f"Final prediction for {symbol}: {final_change_pct:.2f}% change")
            
            # Get swing trading signals
            swing_signals = self._get_swing_trading_signals(features)
            
            # Determine prediction timeframe description
            if interval == "5m":
                prediction_timeframe = "Next 5 Minutes"
            elif interval == "15m":
                prediction_timeframe = "Next 15 Minutes"
            elif interval == "1h":
                prediction_timeframe = "Next Hour"
            elif interval == "1d":
                prediction_timeframe = "Next Trading Day"
            elif interval == "1wk":
                prediction_timeframe = "Next Week"
            else:
                prediction_timeframe = "Next Period"
            
            # Add interval-specific trading recommendations
            if interval in ["5m", "15m"]:
                trading_strategy = {
                    "type": "Scalping/High-Frequency Trading",
                    "hold_time": "Minutes",
                    "risk_level": "Very High",
                    "recommended_stop_loss": "0.2-0.5%",
                    "recommended_take_profit": "0.3-1%"
                }
            elif interval == "1h":
                trading_strategy = {
                    "type": "Scalping/Day Trading",
                    "hold_time": "Minutes to Hours",
                    "risk_level": "High",
                    "recommended_stop_loss": "0.5-1%",
                    "recommended_take_profit": "1-2%"
                }
            elif interval == "1d":
                trading_strategy = {
                    "type": "Swing Trading",
                    "hold_time": "Days to Weeks",
                    "risk_level": "Medium",
                    "recommended_stop_loss": "2-5%",
                    "recommended_take_profit": "5-15%"
                }
            elif interval == "1wk":
                trading_strategy = {
                    "type": "Position Trading",
                    "hold_time": "Weeks to Months",
                    "risk_level": "Low-Medium",
                    "recommended_stop_loss": "5-10%",
                    "recommended_take_profit": "15-50%"
                }
            else:
                trading_strategy = {
                    "type": "General Trading",
                    "hold_time": "Variable",
                    "risk_level": "Medium",
                    "recommended_stop_loss": "2-5%",
                    "recommended_take_profit": "5-15%"
                }
            
            # Calculate predicted date/time based on interval
            from datetime import datetime, timedelta
            import pytz
            
            # Get current time for reference
            current_time = datetime.now(pytz.UTC)
            logger.info(f"Current system time: {current_time}")
            
            # Get the last data timestamp from stock_data - this is crucial for accurate prediction timing
            try:
                # Prioritize Date column over RangeIndex
                if 'Date' in stock_data.columns and len(stock_data) > 0:
                    raw_last_time = stock_data['Date'].iloc[-1]
                    
                    if pd.isna(raw_last_time) or str(raw_last_time) == 'NaT':
                        logger.error("Invalid timestamp in Date column - NaT or NaN")
                        raise ValueError(f"Invalid timestamp in Date column: {raw_last_time}")
                    else:
                        last_data_time = pd.to_datetime(raw_last_time)
                        
                        # Check if timestamp is reasonable
                        if last_data_time.year < 2020 or last_data_time.year > 2030:
                            logger.error(f"Unreasonable timestamp: {last_data_time}")
                            raise ValueError(f"Unreasonable timestamp: {last_data_time}")
                        else:
                            if last_data_time.tzinfo is None:
                                last_data_time = last_data_time.replace(tzinfo=pytz.UTC)
                    
                    logger.info(f"Using Date column timestamp: {last_data_time}")
                    
                elif hasattr(stock_data, 'index') and len(stock_data) > 0 and not isinstance(stock_data.index, pd.RangeIndex):
                    # Only use index if it's not a RangeIndex
                    raw_last_time = stock_data.index[-1]
                    
                    # Better timestamp handling
                    if pd.isna(raw_last_time) or str(raw_last_time) == 'NaT':
                        logger.error("Invalid timestamp in index - NaT or NaN")
                        raise ValueError(f"Invalid timestamp in data index: {raw_last_time}")
                    else:
                        last_data_time = pd.to_datetime(raw_last_time)
                        
                        # Check if timestamp is reasonable (not in 1970 or far future)
                        if last_data_time.year < 2020 or last_data_time.year > 2030:
                            logger.error(f"Unreasonable timestamp: {last_data_time}")
                            raise ValueError(f"Unreasonable timestamp: {last_data_time}")
                        else:
                            if last_data_time.tzinfo is None:
                                last_data_time = last_data_time.replace(tzinfo=pytz.UTC)
                    
                    logger.info(f"Using index timestamp: {last_data_time}")
                else:
                    logger.error("No valid timestamp data found in stock_data")
                    raise ValueError("No valid timestamp data found - no index or Date column")
                    
            except Exception as e:
                logger.error(f"Error getting last data time: {e}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                # NO FALLBACK - Let the error propagate
                raise e
            
            # Calculate next candle close time using the helper method
            logger.info(f"About to calculate next candle time for interval: {interval}")
            logger.info(f"Last data time: {last_data_time}")
            logger.info(f"Current time: {current_time}")
            
            prediction_target_time = self._calculate_next_candle_time(last_data_time, interval, current_time)
            logger.info(f"Calculated prediction target time: {prediction_target_time}")
            
            # Validate the timing makes sense
            timing_valid = self._validate_candle_timing(last_data_time, prediction_target_time, interval)
            logger.info(f"Timing validation result: {timing_valid}")
            if not timing_valid:
                logger.warning(f"Timing validation failed, recalculating from current time")
                prediction_target_time = self._calculate_next_candle_time(current_time, interval, current_time)
                logger.info(f"Recalculated prediction target time: {prediction_target_time}")
            
            # Convert to appropriate timezone for display
            if interval == "1h":
                # Use UTC for hourly (crypto markets)
                display_timezone = pytz.UTC
                timezone_suffix = "UTC"
            else:
                # Use IST for daily/weekly (stock markets)
                display_timezone = pytz.timezone('Asia/Kolkata')
                timezone_suffix = "IST"
            
            prediction_target_time_display = prediction_target_time.astimezone(display_timezone)
            last_data_display = last_data_time.astimezone(display_timezone)
            
            logger.info(f"Last data time ({timezone_suffix}): {last_data_display.strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"Current time ({timezone_suffix}): {current_time.astimezone(display_timezone).strftime('%Y-%m-%d %H:%M:%S')}")
            logger.info(f"Next {interval} candle close: {prediction_target_time_display.strftime('%Y-%m-%d %H:%M:%S')} {timezone_suffix}")
            
            # Format the prediction time for display
            prediction_date = prediction_target_time_display.strftime("%Y-%m-%d")
            prediction_time = prediction_target_time_display.strftime(f"%H:%M {timezone_suffix}")
            prediction_datetime_iso = prediction_target_time.isoformat()  # Keep ISO in UTC for calculations
            
            # Calculate time remaining until prediction (from current time)
            time_remaining = prediction_target_time - current_time
            hours_remaining = max(0, int(time_remaining.total_seconds() / 3600))
            minutes_remaining = max(0, int((time_remaining.total_seconds() % 3600) / 60))
            
            # DISABLED: Emergency fix was causing uniform predictions
            # if interval == "1h" and minutes_remaining < 30:
            #     logger.warning(f"1H: Suspicious result ({minutes_remaining} min), applying emergency fix")
            #     # Emergency fix logic disabled
            
            # Calculate technical score breakdown
            latest_indicators = indicators.iloc[-1]
            score_breakdown = self._calculate_score_breakdown(latest_indicators)
            technical_score = sum(score_breakdown.values())
            
            # Classify scenario
            scenario = self._classify_traditional_scenario(score_breakdown, latest_indicators, technical_score)
            
            # Calculate trading metrics
            trading_metrics = {
                "technicalScore": max(0, min(100, technical_score)),  # Clamp between 0-100
                "scoreBreakdown": score_breakdown,
                "scenario": scenario,
                "riskLevel": "High" if technical_score < 30 else "Medium" if technical_score < 70 else "Low",
                "positionSize": min(0.1, max(0.02, technical_score / 1000)),  # 2-10% based on score
                "stopLoss": 0.05 if technical_score < 50 else 0.03,  # 3-5% stop loss
                "takeProfit": 0.08 if technical_score > 70 else 0.05,  # 5-8% take profit
                "riskReward": 1.6 if technical_score > 70 else 1.0  # Risk/reward ratio
            }
            
            # Calculate target prices based on technical analysis
            try:
                logger.info(f"Calculating target prices for {direction} direction with {confidence:.2f} confidence")
                logger.info(f"Current price: {current_price}")
                logger.info(f"Predicted price: {predicted_price}")
                logger.info(f"Direction probability: {direction_prob:.3f}")
                
                target_prices = self.target_calculator.calculate_enhanced_targets(
                    stock_data, indicators, direction, confidence, predicted_price
                )
                logger.info(f"Target prices calculated successfully: {target_prices is not None}")
                if target_prices:
                    logger.info(f"Target prices keys: {list(target_prices.keys())}")
                    if 'target_prices' in target_prices:
                        logger.info(f"Individual target prices: {target_prices['target_prices']}")
            except Exception as e:
                logger.error(f"Error calculating target prices: {e}")
                import traceback
                logger.error(f"Traceback: {traceback.format_exc()}")
                target_prices = None
            
            # Convert target_prices to ensure JSON serialization
            if target_prices:
                logger.info(f"Converting target prices to JSON serializable format")
                try:
                    target_prices = self._convert_to_json_serializable(target_prices)
                    logger.info(f"Target prices conversion successful")
                    
                    # Validate consistency between prediction direction and target prices
                    if 'target_prices' in target_prices:
                        inconsistent_targets = 0
                        total_targets = len(target_prices['target_prices'])
                        
                        for target_type, target_data in target_prices['target_prices'].items():
                            target_price = target_data.get('price', current_price)
                            target_direction = 'UP' if target_price > current_price else 'DOWN'
                            if target_direction != direction:
                                inconsistent_targets += 1
                                logger.warning(f"Inconsistency detected: Prediction={direction}, {target_type} target suggests {target_direction} (price: {target_price:.2f} vs current: {current_price:.2f})")
                        
                        # If majority of targets contradict the ML prediction, consider adjusting
                        if total_targets > 0 and inconsistent_targets / total_targets > 0.6:
                            logger.warning(f"Majority of targets ({inconsistent_targets}/{total_targets}) contradict ML prediction {direction}")
                            logger.warning(f"This suggests conflict between ML model and technical analysis")
                            
                            # Add a warning to the result
                            if not hasattr(target_prices, 'warnings'):
                                target_prices['warnings'] = []
                            target_prices['warnings'] = target_prices.get('warnings', [])
                            target_prices['warnings'].append({
                                'type': 'direction_conflict',
                                'message': f'ML model predicts {direction} but technical analysis suggests opposite direction',
                                'ml_prediction': direction,
                                'technical_suggestion': 'DOWN' if direction == 'UP' else 'UP',
                                'confidence_impact': 'reduced'
                            })
                            
                            # Reduce confidence due to conflict
                            confidence = max(0.5, confidence * 0.8)
                            logger.info(f"Reduced confidence to {confidence:.2f} due to direction conflict")
                    
                except Exception as conv_error:
                    logger.error(f"Target prices conversion failed: {conv_error}")
                    target_prices = None
            
            result = {
                "predicted_price": float(predicted_price),
                "direction": direction,
                "confidence": float(confidence),
                "model_used": "xgboost",
                "swing_signals": swing_signals,
                "interval": interval,
                "prediction_timeframe": prediction_timeframe,
                "trading_strategy": trading_strategy,
                "trading_metrics": trading_metrics,
                "target_prices": target_prices,
                "prediction_target_date": prediction_date,
                "prediction_target_time": prediction_time,
                "prediction_target_datetime": prediction_datetime_iso,
                "hours_remaining": hours_remaining,
                "minutes_remaining": minutes_remaining
            }
            
            # Cache the result
            self.prediction_cache[cache_key] = (time.time(), result)
            
            prediction_time = time.time() - start_time
            logger.info(f"Prediction completed in {prediction_time:.3f}s")
            
            return result
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            import traceback
            logger.error(f"Full traceback: {traceback.format_exc()}")
            # NO FALLBACK - Let the error propagate so we can see what's wrong
            raise e