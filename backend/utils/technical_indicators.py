import pandas as pd
import numpy as np
from typing import Dict
import ta
from functools import lru_cache
import hashlib
import time
import logging

logger = logging.getLogger(__name__)

class TechnicalIndicators:
    def __init__(self):
        self.cache = {}
        self.cache_ttl = 300  # 5 minutes cache
    
    def calculate_all(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate all technical indicators with caching and optimization
        """
        start_time = time.time()
        
        # Create cache key
        cache_key = hashlib.md5(pd.util.hash_pandas_object(df).values.tobytes()).hexdigest()
        
        # Check cache
        if cache_key in self.cache:
            cache_time, cached_indicators = self.cache[cache_key]
            if time.time() - cache_time < self.cache_ttl:
                logger.info("Using cached technical indicators")
                return cached_indicators
        
        # Pre-allocate DataFrame for better performance
        indicators_df = pd.DataFrame(index=df.index)
        
        # Extract price series once for reuse
        close = df['Close'].values
        high = df['High'].values
        low = df['Low'].values
        volume = df['Volume'].values
        
        # Optimized RSI calculation
        indicators_df['RSI'] = self._calculate_rsi_optimized(close)
        
        # Optimized EMA calculations
        indicators_df['EMA_20'] = self._calculate_ema_optimized(close, 20)
        indicators_df['EMA_50'] = self._calculate_ema_optimized(close, 50)
        
        # Optimized MACD
        macd_line, macd_signal, macd_histogram = self._calculate_macd_optimized(close)
        indicators_df['MACD'] = macd_line
        indicators_df['MACD_Signal'] = macd_signal
        indicators_df['MACD_Histogram'] = macd_histogram
        
        # Optimized Bollinger Bands
        bb_upper, bb_middle, bb_lower = self._calculate_bollinger_optimized(close)
        indicators_df['BB_Upper'] = bb_upper
        indicators_df['BB_Middle'] = bb_middle
        indicators_df['BB_Lower'] = bb_lower
        
        # Vectorized calculations for better performance
        indicators_df['Volume_SMA'] = pd.Series(volume).rolling(window=20, min_periods=1).mean()
        indicators_df['Price_Change'] = pd.Series(close).pct_change()
        indicators_df['High_Low_Ratio'] = high / low
        indicators_df['Close_Open_Ratio'] = close / df['Open'].values
        indicators_df['Volatility'] = pd.Series(close).rolling(window=20, min_periods=1).std()
        indicators_df['Support'] = pd.Series(low).rolling(window=20, min_periods=1).min()
        indicators_df['Resistance'] = pd.Series(high).rolling(window=20, min_periods=1).max()
        
        # Additional Technical Indicators
        # Stochastic Oscillator
        stoch_k, stoch_d = self._calculate_stochastic(high, low, close)
        indicators_df['Stoch_K'] = stoch_k
        indicators_df['Stoch_D'] = stoch_d
        
        # Williams %R
        indicators_df['Williams_R'] = self._calculate_williams_r(high, low, close)
        
        # Commodity Channel Index (CCI)
        indicators_df['CCI'] = self._calculate_cci(high, low, close)
        
        # Average True Range (ATR)
        indicators_df['ATR'] = self._calculate_atr(high, low, close, df['Open'].values)
        
        # Average Directional Index (ADX)
        indicators_df['ADX'] = self._calculate_adx(high, low, close)
        
        # Money Flow Index (MFI)
        indicators_df['MFI'] = self._calculate_mfi(high, low, close, volume)
        
        # Parabolic SAR
        indicators_df['PSAR'] = self._calculate_parabolic_sar(high, low, close)
        
        # Ultimate Oscillator
        indicators_df['UO'] = self._calculate_ultimate_oscillator(high, low, close)
        
        # Rate of Change (ROC)
        indicators_df['ROC'] = self._calculate_roc(close)
        
        # Momentum Indicator
        indicators_df['Momentum'] = self._calculate_momentum(close)
        
        # Aroon Oscillator
        aroon_up, aroon_down = self._calculate_aroon(high, low)
        indicators_df['Aroon_Up'] = aroon_up
        indicators_df['Aroon_Down'] = aroon_down
        indicators_df['Aroon_Oscillator'] = aroon_up - aroon_down
        
        # Chaikin Money Flow (CMF)
        indicators_df['CMF'] = self._calculate_cmf(high, low, close, volume)
        
        # Relative Vigor Index (RVI)
        indicators_df['RVI'] = self._calculate_rvi(df['Open'].values, high, low, close)
        
        # Detrended Price Oscillator (DPO)
        indicators_df['DPO'] = self._calculate_dpo(close)
        
        # Trix Indicator
        indicators_df['TRIX'] = self._calculate_trix(close)
        
        # Additional Advanced Indicators
        # Keltner Channels
        kc_upper, kc_middle, kc_lower = self._calculate_keltner_channels(high, low, close)
        indicators_df['KC_Upper'] = kc_upper
        indicators_df['KC_Middle'] = kc_middle
        indicators_df['KC_Lower'] = kc_lower
        
        # Donchian Channels
        dc_upper, dc_lower = self._calculate_donchian_channels(high, low)
        indicators_df['DC_Upper'] = dc_upper
        indicators_df['DC_Lower'] = dc_lower
        
        # Ichimoku Cloud Components
        tenkan, kijun, senkou_a, senkou_b, chikou = self._calculate_ichimoku(high, low, close)
        indicators_df['Tenkan_Sen'] = tenkan
        indicators_df['Kijun_Sen'] = kijun
        indicators_df['Senkou_Span_A'] = senkou_a
        indicators_df['Senkou_Span_B'] = senkou_b
        indicators_df['Chikou_Span'] = chikou
        
        # Elder Ray Index
        bull_power, bear_power = self._calculate_elder_ray(high, low, close)
        indicators_df['Bull_Power'] = bull_power
        indicators_df['Bear_Power'] = bear_power
        
        # Chande Momentum Oscillator
        indicators_df['CMO'] = self._calculate_cmo(close)
        
        # Know Sure Thing (KST)
        indicators_df['KST'] = self._calculate_kst(close)
        
        # Price Volume Trend (PVT)
        indicators_df['PVT'] = self._calculate_pvt(close, volume)
        
        # Ease of Movement (EOM)
        indicators_df['EOM'] = self._calculate_eom(high, low, volume)
        
        # Volume Price Confirmation Indicator (VPCI)
        indicators_df['VPCI'] = self._calculate_vpci(close, volume)
        
        # Negative Volume Index (NVI) and Positive Volume Index (PVI)
        nvi, pvi = self._calculate_nvi_pvi(close, volume)
        indicators_df['NVI'] = nvi
        indicators_df['PVI'] = pvi
        
        # Accumulation/Distribution Oscillator
        indicators_df['AD_Oscillator'] = self._calculate_ad_oscillator(high, low, close, volume)
        
        # Klinger Oscillator
        indicators_df['Klinger'] = self._calculate_klinger_oscillator(high, low, close, volume)
        
        # Mass Index
        indicators_df['Mass_Index'] = self._calculate_mass_index(high, low)
        
        # Coppock Curve
        indicators_df['Coppock'] = self._calculate_coppock_curve(close)
        
        # Vortex Indicator
        vi_plus, vi_minus = self._calculate_vortex_indicator(high, low, close)
        indicators_df['VI_Plus'] = vi_plus
        indicators_df['VI_Minus'] = vi_minus
        
        # Balance of Power (BOP)
        indicators_df['BOP'] = self._calculate_balance_of_power(df['Open'].values, high, low, close)
        
        # Percentage Price Oscillator (PPO)
        indicators_df['PPO'] = self._calculate_ppo(close)
        
        # Schaff Trend Cycle (STC)
        indicators_df['STC'] = self._calculate_schaff_trend_cycle(close)
        
        # Awesome Oscillator (AO)
        indicators_df['AO'] = self._calculate_awesome_oscillator(high, low)
        
        # Accelerator Oscillator (AC)
        indicators_df['AC'] = self._calculate_accelerator_oscillator(high, low)
        
        # Gator Oscillator
        gator_upper, gator_lower = self._calculate_gator_oscillator(high, low, close)
        indicators_df['Gator_Upper'] = gator_upper
        indicators_df['Gator_Lower'] = gator_lower
        
        # Fractal Adaptive Moving Average (FRAMA)
        indicators_df['FRAMA'] = self._calculate_frama(high, low, close)
        
        # Kaufman's Adaptive Moving Average (KAMA)
        indicators_df['KAMA'] = self._calculate_kama(close)
        
        # Zero Lag Exponential Moving Average (ZLEMA)
        indicators_df['ZLEMA'] = self._calculate_zlema(close)
        
        # Hull Moving Average (HMA)
        indicators_df['HMA'] = self._calculate_hma(close)
        
        # T3 Moving Average
        indicators_df['T3'] = self._calculate_t3(close)
        
        # Triangular Moving Average (TRIMA)
        indicators_df['TRIMA'] = self._calculate_trima(close)
        
        # Variable Index Dynamic Average (VIDYA)
        indicators_df['VIDYA'] = self._calculate_vidya(close)
        
        # McGinley Dynamic
        indicators_df['McGinley'] = self._calculate_mcginley_dynamic(close)
        
        # Jurik Moving Average (JMA) - Simplified version
        indicators_df['JMA'] = self._calculate_jma(close)
        
        # Laguerre Filter
        indicators_df['Laguerre'] = self._calculate_laguerre_filter(close)
        
        # Ehlers Fisher Transform
        indicators_df['Fisher'] = self._calculate_fisher_transform(high, low)
        
        # Ehlers Instantaneous Trendline
        indicators_df['ITrend'] = self._calculate_instantaneous_trendline(close)
        
        # Ehlers Cyber Cycle
        indicators_df['Cyber_Cycle'] = self._calculate_cyber_cycle(close)
        
        # Rainbow Oscillator
        indicators_df['Rainbow'] = self._calculate_rainbow_oscillator(close)
        
        # Relative Momentum Index (RMI)
        indicators_df['RMI'] = self._calculate_rmi(close)
        
        # Intraday Momentum Index (IMI)
        indicators_df['IMI'] = self._calculate_imi(df['Open'].values, close)
        
        # Psychological Line (PSY)
        indicators_df['PSY'] = self._calculate_psychological_line(close)
        
        # Fill NaN and infinite values efficiently
        indicators_df = indicators_df.replace([np.inf, -np.inf], np.nan)
        indicators_df = indicators_df.fillna(method='bfill').fillna(method='ffill')
        indicators_df = indicators_df.fillna(0)  # Final fallback to 0
        
        # Cache the result
        self.cache[cache_key] = (time.time(), indicators_df.copy())
        
        calc_time = time.time() - start_time
        logger.info(f"Technical indicators calculated in {calc_time:.3f}s")
        
        return indicators_df
    
    def _calculate_rsi_optimized(self, close: np.ndarray, window: int = 14) -> pd.Series:
        """Optimized RSI calculation using numpy"""
        delta = np.diff(close)
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        
        # Use pandas for rolling calculations
        gain_series = pd.Series(np.concatenate([[0], gain]))
        loss_series = pd.Series(np.concatenate([[0], loss]))
        
        avg_gain = gain_series.rolling(window=window, min_periods=1).mean()
        avg_loss = loss_series.rolling(window=window, min_periods=1).mean()
        
        rs = avg_gain / (avg_loss + 1e-10)  # Avoid division by zero
        rsi = 100 - (100 / (1 + rs))
        
        return rsi
    
    def _calculate_ema_optimized(self, close: np.ndarray, window: int) -> pd.Series:
        """Optimized EMA calculation"""
        alpha = 2.0 / (window + 1.0)
        ema = np.zeros_like(close)
        ema[0] = close[0]
        
        for i in range(1, len(close)):
            ema[i] = alpha * close[i] + (1 - alpha) * ema[i-1]
        
        return pd.Series(ema)
    
    def _calculate_macd_optimized(self, close: np.ndarray, fast: int = 12, slow: int = 26, signal: int = 9):
        """Optimized MACD calculation"""
        ema_fast = self._calculate_ema_optimized(close, fast)
        ema_slow = self._calculate_ema_optimized(close, slow)
        
        macd_line = ema_fast - ema_slow
        macd_signal = self._calculate_ema_optimized(macd_line.values, signal)
        macd_histogram = macd_line - macd_signal
        
        return macd_line, macd_signal, macd_histogram
    
    def _calculate_stochastic(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, k_period: int = 14, d_period: int = 3):
        """Calculate Stochastic Oscillator"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        lowest_low = low_series.rolling(window=k_period, min_periods=1).min()
        highest_high = high_series.rolling(window=k_period, min_periods=1).max()
        
        k_percent = 100 * ((close_series - lowest_low) / (highest_high - lowest_low + 1e-10))
        d_percent = k_percent.rolling(window=d_period, min_periods=1).mean()
        
        return k_percent, d_percent
    
    def _calculate_williams_r(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14):
        """Calculate Williams %R"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        highest_high = high_series.rolling(window=period, min_periods=1).max()
        lowest_low = low_series.rolling(window=period, min_periods=1).min()
        
        williams_r = -100 * ((highest_high - close_series) / (highest_high - lowest_low + 1e-10))
        
        return williams_r
    
    def _calculate_cci(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 20):
        """Calculate Commodity Channel Index"""
        typical_price = (high + low + close) / 3
        tp_series = pd.Series(typical_price)
        
        sma_tp = tp_series.rolling(window=period, min_periods=1).mean()
        mean_deviation = tp_series.rolling(window=period, min_periods=1).apply(
            lambda x: np.mean(np.abs(x - x.mean())), raw=True
        )
        
        cci = (tp_series - sma_tp) / (0.015 * mean_deviation + 1e-10)
        
        return cci
    
    def _calculate_atr(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, open_prices: np.ndarray, period: int = 14):
        """Calculate Average True Range"""
        high_low = high - low
        high_close = np.abs(high - np.roll(close, 1))
        low_close = np.abs(low - np.roll(close, 1))
        
        # Set first values to avoid NaN
        high_close[0] = high_low[0]
        low_close[0] = high_low[0]
        
        true_range = np.maximum(high_low, np.maximum(high_close, low_close))
        atr = pd.Series(true_range).rolling(window=period, min_periods=1).mean()
        
        return atr
    
    def _calculate_adx(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14):
        """Calculate Average Directional Index"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        # Calculate directional movement
        plus_dm = high_series.diff()
        minus_dm = -low_series.diff()
        
        plus_dm = np.where((plus_dm > minus_dm) & (plus_dm > 0), plus_dm, 0)
        minus_dm = np.where((minus_dm > plus_dm) & (minus_dm > 0), minus_dm, 0)
        
        # Calculate True Range
        tr1 = high_series - low_series
        tr2 = np.abs(high_series - close_series.shift(1))
        tr3 = np.abs(low_series - close_series.shift(1))
        true_range = np.maximum(tr1, np.maximum(tr2, tr3))
        
        # Calculate smoothed values
        plus_dm_smooth = pd.Series(plus_dm).rolling(window=period, min_periods=1).mean()
        minus_dm_smooth = pd.Series(minus_dm).rolling(window=period, min_periods=1).mean()
        tr_smooth = true_range.rolling(window=period, min_periods=1).mean()
        
        # Calculate DI+ and DI-
        plus_di = 100 * (plus_dm_smooth / (tr_smooth + 1e-10))
        minus_di = 100 * (minus_dm_smooth / (tr_smooth + 1e-10))
        
        # Calculate DX and ADX
        dx = 100 * np.abs(plus_di - minus_di) / (plus_di + minus_di + 1e-10)
        adx = dx.rolling(window=period, min_periods=1).mean()
        
        return adx
    
    def _calculate_mfi(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray, period: int = 14):
        """Calculate Money Flow Index"""
        typical_price = (high + low + close) / 3
        money_flow = typical_price * volume
        
        tp_series = pd.Series(typical_price)
        mf_series = pd.Series(money_flow)
        
        positive_flow = np.where(tp_series.diff() > 0, mf_series, 0)
        negative_flow = np.where(tp_series.diff() < 0, mf_series, 0)
        
        positive_flow_sum = pd.Series(positive_flow).rolling(window=period, min_periods=1).sum()
        negative_flow_sum = pd.Series(negative_flow).rolling(window=period, min_periods=1).sum()
        
        money_ratio = positive_flow_sum / (negative_flow_sum + 1e-10)
        mfi = 100 - (100 / (1 + money_ratio))
        
        return mfi
    
    def _calculate_parabolic_sar(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, af_start: float = 0.02, af_increment: float = 0.02, af_max: float = 0.2):
        """Calculate Parabolic SAR"""
        length = len(close)
        psar = np.zeros(length)
        trend = np.ones(length)  # 1 for uptrend, -1 for downtrend
        af = np.full(length, af_start)
        ep = np.zeros(length)  # Extreme point
        
        # Initialize
        psar[0] = low[0]
        trend[0] = 1
        ep[0] = high[0]
        
        for i in range(1, length):
            if trend[i-1] == 1:  # Uptrend
                psar[i] = psar[i-1] + af[i-1] * (ep[i-1] - psar[i-1])
                
                if low[i] <= psar[i]:  # Trend reversal
                    trend[i] = -1
                    psar[i] = ep[i-1]
                    ep[i] = low[i]
                    af[i] = af_start
                else:
                    trend[i] = 1
                    if high[i] > ep[i-1]:
                        ep[i] = high[i]
                        af[i] = min(af[i-1] + af_increment, af_max)
                    else:
                        ep[i] = ep[i-1]
                        af[i] = af[i-1]
            else:  # Downtrend
                psar[i] = psar[i-1] + af[i-1] * (ep[i-1] - psar[i-1])
                
                if high[i] >= psar[i]:  # Trend reversal
                    trend[i] = 1
                    psar[i] = ep[i-1]
                    ep[i] = high[i]
                    af[i] = af_start
                else:
                    trend[i] = -1
                    if low[i] < ep[i-1]:
                        ep[i] = low[i]
                        af[i] = min(af[i-1] + af_increment, af_max)
                    else:
                        ep[i] = ep[i-1]
                        af[i] = af[i-1]
        
        return pd.Series(psar)
    
    def _calculate_ultimate_oscillator(self, high: np.ndarray, low: np.ndarray, close: np.ndarray):
        """Calculate Ultimate Oscillator"""
        close_series = pd.Series(close)
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        # True Range and Buying Pressure
        tr = np.maximum(high - low, np.maximum(np.abs(high - np.roll(close, 1)), np.abs(low - np.roll(close, 1))))
        bp = close - np.minimum(low, np.roll(close, 1))
        
        tr_series = pd.Series(tr)
        bp_series = pd.Series(bp)
        
        # Calculate for 3 periods
        avg7_bp = bp_series.rolling(7).sum()
        avg7_tr = tr_series.rolling(7).sum()
        avg14_bp = bp_series.rolling(14).sum()
        avg14_tr = tr_series.rolling(14).sum()
        avg28_bp = bp_series.rolling(28).sum()
        avg28_tr = tr_series.rolling(28).sum()
        
        uo = 100 * ((4 * (avg7_bp / (avg7_tr + 1e-10))) + (2 * (avg14_bp / (avg14_tr + 1e-10))) + (avg28_bp / (avg28_tr + 1e-10))) / 7
        
        return uo
    
    def _calculate_roc(self, close: np.ndarray, period: int = 12):
        """Calculate Rate of Change"""
        close_series = pd.Series(close)
        roc = ((close_series - close_series.shift(period)) / close_series.shift(period)) * 100
        return roc
    
    def _calculate_momentum(self, close: np.ndarray, period: int = 10):
        """Calculate Momentum Indicator"""
        close_series = pd.Series(close)
        momentum = close_series - close_series.shift(period)
        return momentum
    
    def _calculate_aroon(self, high: np.ndarray, low: np.ndarray, period: int = 14):
        """Calculate Aroon Up and Aroon Down"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        aroon_up = high_series.rolling(period + 1).apply(lambda x: ((period - x.argmax()) / period) * 100, raw=False)
        aroon_down = low_series.rolling(period + 1).apply(lambda x: ((period - x.argmin()) / period) * 100, raw=False)
        
        return aroon_up, aroon_down
    
    def _calculate_cmf(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray, period: int = 20):
        """Calculate Chaikin Money Flow"""
        mfv = ((close - low) - (high - close)) / (high - low + 1e-10) * volume
        mfv_series = pd.Series(mfv)
        volume_series = pd.Series(volume)
        
        cmf = mfv_series.rolling(period).sum() / volume_series.rolling(period).sum()
        return cmf
    
    def _calculate_rvi(self, open_prices: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 10):
        """Calculate Relative Vigor Index"""
        numerator = (close - open_prices) + 2 * (np.roll(close, 1) - np.roll(open_prices, 1)) + \
                   2 * (np.roll(close, 2) - np.roll(open_prices, 2)) + (np.roll(close, 3) - np.roll(open_prices, 3))
        denominator = (high - low) + 2 * (np.roll(high, 1) - np.roll(low, 1)) + \
                     2 * (np.roll(high, 2) - np.roll(low, 2)) + (np.roll(high, 3) - np.roll(low, 3))
        
        numerator_series = pd.Series(numerator)
        denominator_series = pd.Series(denominator)
        
        rvi = numerator_series.rolling(period).sum() / (denominator_series.rolling(period).sum() + 1e-10)
        return rvi
    
    def _calculate_dpo(self, close: np.ndarray, period: int = 20):
        """Calculate Detrended Price Oscillator"""
        close_series = pd.Series(close)
        sma = close_series.rolling(period).mean()
        dpo = close_series.shift(int(period/2) + 1) - sma
        return dpo
    
    def _calculate_trix(self, close: np.ndarray, period: int = 14):
        """Calculate TRIX Indicator"""
        close_series = pd.Series(close)
        
        # Triple smoothed EMA
        ema1 = close_series.ewm(span=period).mean()
        ema2 = ema1.ewm(span=period).mean()
        ema3 = ema2.ewm(span=period).mean()
        
        # Rate of change of triple smoothed EMA
        trix = ema3.pct_change() * 10000  # Multiply by 10000 for better scale
        return trix
    
    def _calculate_keltner_channels(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 20, multiplier: float = 2.0):
        """Calculate Keltner Channels"""
        close_series = pd.Series(close)
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        # Middle line is EMA of close
        middle = close_series.ewm(span=period).mean()
        
        # True Range for ATR calculation
        tr1 = high_series - low_series
        tr2 = np.abs(high_series - close_series.shift(1))
        tr3 = np.abs(low_series - close_series.shift(1))
        true_range = np.maximum(tr1, np.maximum(tr2, tr3))
        atr = true_range.ewm(span=period).mean()
        
        upper = middle + (multiplier * atr)
        lower = middle - (multiplier * atr)
        
        return upper, middle, lower
    
    def _calculate_donchian_channels(self, high: np.ndarray, low: np.ndarray, period: int = 20):
        """Calculate Donchian Channels"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        upper = high_series.rolling(period).max()
        lower = low_series.rolling(period).min()
        
        return upper, lower
    
    def _calculate_ichimoku(self, high: np.ndarray, low: np.ndarray, close: np.ndarray):
        """Calculate Ichimoku Cloud components"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        # Tenkan-sen (Conversion Line): (9-period high + 9-period low)/2
        tenkan = (high_series.rolling(9).max() + low_series.rolling(9).min()) / 2
        
        # Kijun-sen (Base Line): (26-period high + 26-period low)/2
        kijun = (high_series.rolling(26).max() + low_series.rolling(26).min()) / 2
        
        # Senkou Span A (Leading Span A): (Conversion Line + Base Line)/2
        senkou_a = ((tenkan + kijun) / 2).shift(26)
        
        # Senkou Span B (Leading Span B): (52-period high + 52-period low)/2
        senkou_b = ((high_series.rolling(52).max() + low_series.rolling(52).min()) / 2).shift(26)
        
        # Chikou Span (Lagging Span): Close shifted back 26 periods
        chikou = close_series.shift(-26)
        
        return tenkan, kijun, senkou_a, senkou_b, chikou
    
    def _calculate_elder_ray(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 13):
        """Calculate Elder Ray Index"""
        close_series = pd.Series(close)
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        ema = close_series.ewm(span=period).mean()
        bull_power = high_series - ema
        bear_power = low_series - ema
        
        return bull_power, bear_power
    
    def _calculate_cmo(self, close: np.ndarray, period: int = 14):
        """Calculate Chande Momentum Oscillator"""
        close_series = pd.Series(close)
        momentum = close_series.diff()
        
        positive_sum = momentum.where(momentum > 0, 0).rolling(period).sum()
        negative_sum = momentum.where(momentum < 0, 0).abs().rolling(period).sum()
        
        cmo = 100 * ((positive_sum - negative_sum) / (positive_sum + negative_sum + 1e-10))
        return cmo
    
    def _calculate_kst(self, close: np.ndarray):
        """Calculate Know Sure Thing (KST)"""
        close_series = pd.Series(close)
        
        # Rate of Change for different periods
        roc1 = close_series.pct_change(10) * 100
        roc2 = close_series.pct_change(15) * 100
        roc3 = close_series.pct_change(20) * 100
        roc4 = close_series.pct_change(30) * 100
        
        # Smoothed ROCs
        roc1_ma = roc1.rolling(10).mean()
        roc2_ma = roc2.rolling(10).mean()
        roc3_ma = roc3.rolling(10).mean()
        roc4_ma = roc4.rolling(15).mean()
        
        # KST calculation
        kst = (roc1_ma * 1) + (roc2_ma * 2) + (roc3_ma * 3) + (roc4_ma * 4)
        return kst
    
    def _calculate_pvt(self, close: np.ndarray, volume: np.ndarray):
        """Calculate Price Volume Trend"""
        close_series = pd.Series(close)
        volume_series = pd.Series(volume)
        
        price_change = close_series.pct_change()
        pvt = (price_change * volume_series).cumsum()
        return pvt
    
    def _calculate_eom(self, high: np.ndarray, low: np.ndarray, volume: np.ndarray, period: int = 14):
        """Calculate Ease of Movement"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        volume_series = pd.Series(volume)
        
        # Distance moved
        distance = ((high_series + low_series) / 2) - ((high_series.shift(1) + low_series.shift(1)) / 2)
        
        # Box height
        box_height = (volume_series / 100000000) / (high_series - low_series + 1e-10)
        
        # 1-period EMV
        emv = distance / (box_height + 1e-10)
        
        # N-period EOM
        eom = emv.rolling(period).mean()
        return eom
    
    def _calculate_vpci(self, close: np.ndarray, volume: np.ndarray, period: int = 25):
        """Calculate Volume Price Confirmation Indicator"""
        close_series = pd.Series(close)
        volume_series = pd.Series(volume)
        
        vpc = close_series * volume_series
        vpci = vpc.rolling(period).mean()
        return vpci
    
    def _calculate_nvi_pvi(self, close: np.ndarray, volume: np.ndarray):
        """Calculate Negative Volume Index and Positive Volume Index"""
        close_series = pd.Series(close)
        volume_series = pd.Series(volume)
        
        nvi = pd.Series(index=close_series.index, dtype=float)
        pvi = pd.Series(index=close_series.index, dtype=float)
        
        nvi.iloc[0] = 1000
        pvi.iloc[0] = 1000
        
        for i in range(1, len(close_series)):
            if volume_series.iloc[i] < volume_series.iloc[i-1]:
                nvi.iloc[i] = nvi.iloc[i-1] * (1 + close_series.pct_change().iloc[i])
                pvi.iloc[i] = pvi.iloc[i-1]
            elif volume_series.iloc[i] > volume_series.iloc[i-1]:
                pvi.iloc[i] = pvi.iloc[i-1] * (1 + close_series.pct_change().iloc[i])
                nvi.iloc[i] = nvi.iloc[i-1]
            else:
                nvi.iloc[i] = nvi.iloc[i-1]
                pvi.iloc[i] = pvi.iloc[i-1]
        
        return nvi, pvi
    
    def _calculate_ad_oscillator(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray, fast: int = 3, slow: int = 10):
        """Calculate Accumulation/Distribution Oscillator"""
        # Money Flow Multiplier
        mfm = ((close - low) - (high - close)) / (high - low + 1e-10)
        
        # Money Flow Volume
        mfv = mfm * volume
        
        # Accumulation/Distribution Line
        ad_line = pd.Series(mfv).cumsum()
        
        # AD Oscillator
        ad_oscillator = ad_line.ewm(span=fast).mean() - ad_line.ewm(span=slow).mean()
        return ad_oscillator
    
    def _calculate_klinger_oscillator(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, volume: np.ndarray, fast: int = 34, slow: int = 55):
        """Calculate Klinger Oscillator"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        volume_series = pd.Series(volume)
        
        # Typical Price
        hlc3 = (high_series + low_series + close_series) / 3
        
        # Determine trend
        trend = np.where(hlc3 > hlc3.shift(1), 1, -1)
        
        # Volume Force
        vf = volume_series * trend * np.abs(2 * ((close_series - low_series) / (high_series - low_series + 1e-10)) - 1)
        
        # Klinger Oscillator
        ko = vf.ewm(span=fast).mean() - vf.ewm(span=slow).mean()
        return ko
    
    def _calculate_mass_index(self, high: np.ndarray, low: np.ndarray, period: int = 25):
        """Calculate Mass Index"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        # High-Low range
        hl_range = high_series - low_series
        
        # 9-period EMA of High-Low range
        ema9 = hl_range.ewm(span=9).mean()
        
        # 9-period EMA of the 9-period EMA
        ema9_ema9 = ema9.ewm(span=9).mean()
        
        # Mass Index
        mass_index = (ema9 / (ema9_ema9 + 1e-10)).rolling(period).sum()
        return mass_index
    
    def _calculate_coppock_curve(self, close: np.ndarray, wma_period: int = 10, roc_long: int = 14, roc_short: int = 11):
        """Calculate Coppock Curve"""
        close_series = pd.Series(close)
        
        # Rate of Change calculations
        roc1 = close_series.pct_change(roc_long) * 100
        roc2 = close_series.pct_change(roc_short) * 100
        
        # Sum of ROCs
        roc_sum = roc1 + roc2
        
        # Weighted Moving Average
        weights = np.arange(1, wma_period + 1)
        coppock = roc_sum.rolling(wma_period).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)
        
        return coppock
    
    def _calculate_vortex_indicator(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 14):
        """Calculate Vortex Indicator"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        # Vortex Movement
        vm_plus = np.abs(high_series - low_series.shift(1))
        vm_minus = np.abs(low_series - high_series.shift(1))
        
        # True Range
        tr1 = high_series - low_series
        tr2 = np.abs(high_series - close_series.shift(1))
        tr3 = np.abs(low_series - close_series.shift(1))
        true_range = np.maximum(tr1, np.maximum(tr2, tr3))
        
        # Vortex Indicator
        vi_plus = vm_plus.rolling(period).sum() / (true_range.rolling(period).sum() + 1e-10)
        vi_minus = vm_minus.rolling(period).sum() / (true_range.rolling(period).sum() + 1e-10)
        
        return vi_plus, vi_minus
    
    def _calculate_balance_of_power(self, open_prices: np.ndarray, high: np.ndarray, low: np.ndarray, close: np.ndarray):
        """Calculate Balance of Power"""
        bop = (close - open_prices) / (high - low + 1e-10)
        return pd.Series(bop)
    
    def _calculate_ppo(self, close: np.ndarray, fast: int = 12, slow: int = 26):
        """Calculate Percentage Price Oscillator"""
        close_series = pd.Series(close)
        
        ema_fast = close_series.ewm(span=fast).mean()
        ema_slow = close_series.ewm(span=slow).mean()
        
        ppo = ((ema_fast - ema_slow) / ema_slow) * 100
        return ppo
    
    def _calculate_schaff_trend_cycle(self, close: np.ndarray, fast: int = 23, slow: int = 50, cycle: int = 10):
        """Calculate Schaff Trend Cycle"""
        close_series = pd.Series(close)
        
        # MACD
        ema_fast = close_series.ewm(span=fast).mean()
        ema_slow = close_series.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        
        # Stochastic of MACD
        macd_min = macd.rolling(cycle).min()
        macd_max = macd.rolling(cycle).max()
        stoch_macd = 100 * ((macd - macd_min) / (macd_max - macd_min + 1e-10))
        
        # Smoothed Stochastic
        stc = stoch_macd.ewm(span=3).mean()
        
        return stc
    
    def _calculate_awesome_oscillator(self, high: np.ndarray, low: np.ndarray):
        """Calculate Awesome Oscillator"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        median_price = (high_series + low_series) / 2
        ao = median_price.rolling(5).mean() - median_price.rolling(34).mean()
        
        return ao
    
    def _calculate_accelerator_oscillator(self, high: np.ndarray, low: np.ndarray):
        """Calculate Accelerator Oscillator"""
        ao = self._calculate_awesome_oscillator(high, low)
        ao_sma = ao.rolling(5).mean()
        ac = ao - ao_sma
        
        return ac
    
    def _calculate_gator_oscillator(self, high: np.ndarray, low: np.ndarray, close: np.ndarray):
        """Calculate Gator Oscillator"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        close_series = pd.Series(close)
        
        # Alligator lines
        jaw = close_series.shift(8).rolling(13).mean()  # Blue line
        teeth = close_series.shift(5).rolling(8).mean()  # Red line
        lips = close_series.shift(3).rolling(5).mean()   # Green line
        
        # Gator Oscillator
        gator_upper = np.abs(jaw - teeth)
        gator_lower = -np.abs(teeth - lips)
        
        return gator_upper, gator_lower
    
    def _calculate_frama(self, high: np.ndarray, low: np.ndarray, close: np.ndarray, period: int = 16):
        """Calculate Fractal Adaptive Moving Average"""
        close_series = pd.Series(close)
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        frama = pd.Series(index=close_series.index, dtype=float)
        frama.iloc[0] = close_series.iloc[0]
        
        for i in range(period, len(close_series)):
            # Calculate fractal dimension
            n1 = (high_series.iloc[i-period//2:i].max() - low_series.iloc[i-period//2:i].min()) / (period // 2)
            n2 = (high_series.iloc[i-period:i-period//2].max() - low_series.iloc[i-period:i-period//2].min()) / (period // 2)
            n3 = (high_series.iloc[i-period:i].max() - low_series.iloc[i-period:i].min()) / period
            
            if n1 > 0 and n2 > 0 and n3 > 0:
                d = (np.log(n1 + n2) - np.log(n3)) / np.log(2)
                alpha = np.exp(-4.6 * (d - 1))
                alpha = max(0.01, min(1, alpha))
            else:
                alpha = 0.5
            
            frama.iloc[i] = alpha * close_series.iloc[i] + (1 - alpha) * frama.iloc[i-1]
        
        return frama
    
    def _calculate_kama(self, close: np.ndarray, period: int = 10, fast_sc: int = 2, slow_sc: int = 30):
        """Calculate Kaufman's Adaptive Moving Average"""
        close_series = pd.Series(close)
        
        # Efficiency Ratio
        change = np.abs(close_series - close_series.shift(period))
        volatility = np.abs(close_series.diff()).rolling(period).sum()
        er = change / (volatility + 1e-10)
        
        # Smoothing Constant
        fastest_sc = 2.0 / (fast_sc + 1)
        slowest_sc = 2.0 / (slow_sc + 1)
        sc = (er * (fastest_sc - slowest_sc) + slowest_sc) ** 2
        
        # KAMA
        kama = pd.Series(index=close_series.index, dtype=float)
        kama.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            kama.iloc[i] = kama.iloc[i-1] + sc.iloc[i] * (close_series.iloc[i] - kama.iloc[i-1])
        
        return kama
    
    def _calculate_zlema(self, close: np.ndarray, period: int = 21):
        """Calculate Zero Lag Exponential Moving Average"""
        close_series = pd.Series(close)
        
        # Lag calculation
        lag = int((period - 1) / 2)
        
        # Zero lag data
        zldata = close_series + (close_series - close_series.shift(lag))
        
        # EMA of zero lag data
        zlema = zldata.ewm(span=period).mean()
        
        return zlema
    
    def _calculate_hma(self, close: np.ndarray, period: int = 21):
        """Calculate Hull Moving Average"""
        close_series = pd.Series(close)
        
        # Weighted moving averages
        wma_half = close_series.rolling(period // 2).apply(lambda x: np.dot(x, np.arange(1, len(x) + 1)) / np.arange(1, len(x) + 1).sum(), raw=True)
        wma_full = close_series.rolling(period).apply(lambda x: np.dot(x, np.arange(1, len(x) + 1)) / np.arange(1, len(x) + 1).sum(), raw=True)
        
        # Hull calculation
        hull_data = 2 * wma_half - wma_full
        sqrt_period = int(np.sqrt(period))
        hma = hull_data.rolling(sqrt_period).apply(lambda x: np.dot(x, np.arange(1, len(x) + 1)) / np.arange(1, len(x) + 1).sum(), raw=True)
        
        return hma
    
    def _calculate_t3(self, close: np.ndarray, period: int = 21, volume_factor: float = 0.7):
        """Calculate T3 Moving Average"""
        close_series = pd.Series(close)
        
        # T3 calculation
        alpha = 2.0 / (period + 1)
        c1 = -volume_factor ** 3
        c2 = 3 * volume_factor ** 2 + 3 * volume_factor ** 3
        c3 = -6 * volume_factor ** 2 - 3 * volume_factor - 3 * volume_factor ** 3
        c4 = 1 + 3 * volume_factor + volume_factor ** 3 + 3 * volume_factor ** 2
        
        # First EMA
        ema1 = close_series.ewm(alpha=alpha).mean()
        
        # Second EMA
        ema2 = ema1.ewm(alpha=alpha).mean()
        
        # Third EMA
        ema3 = ema2.ewm(alpha=alpha).mean()
        
        # Fourth EMA
        ema4 = ema3.ewm(alpha=alpha).mean()
        
        # Fifth EMA
        ema5 = ema4.ewm(alpha=alpha).mean()
        
        # Sixth EMA
        ema6 = ema5.ewm(alpha=alpha).mean()
        
        # T3
        t3 = c1 * ema6 + c2 * ema5 + c3 * ema4 + c4 * ema3
        
        return t3
    
    def _calculate_trima(self, close: np.ndarray, period: int = 21):
        """Calculate Triangular Moving Average"""
        close_series = pd.Series(close)
        
        # First SMA
        sma1 = close_series.rolling(period).mean()
        
        # Second SMA of first SMA
        trima = sma1.rolling(period).mean()
        
        return trima
    
    def _calculate_vidya(self, close: np.ndarray, period: int = 21):
        """Calculate Variable Index Dynamic Average"""
        close_series = pd.Series(close)
        
        # Chande Momentum Oscillator for volatility
        cmo = self._calculate_cmo(close, period)
        
        # VIDYA
        alpha = 2.0 / (period + 1)
        vidya = pd.Series(index=close_series.index, dtype=float)
        vidya.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            vi = np.abs(cmo.iloc[i]) / 100.0
            vidya.iloc[i] = (alpha * vi * close_series.iloc[i]) + ((1 - alpha * vi) * vidya.iloc[i-1])
        
        return vidya
    
    def _calculate_mcginley_dynamic(self, close: np.ndarray, period: int = 14):
        """Calculate McGinley Dynamic"""
        close_series = pd.Series(close)
        
        md = pd.Series(index=close_series.index, dtype=float)
        md.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            if md.iloc[i-1] != 0:
                md.iloc[i] = md.iloc[i-1] + ((close_series.iloc[i] - md.iloc[i-1]) / (period * (close_series.iloc[i] / md.iloc[i-1]) ** 4))
            else:
                md.iloc[i] = close_series.iloc[i]
        
        return md
    
    def _calculate_jma(self, close: np.ndarray, period: int = 14, phase: int = 0):
        """Calculate Jurik Moving Average (Simplified)"""
        close_series = pd.Series(close)
        
        # Simplified JMA using adaptive smoothing
        alpha = 2.0 / (period + 1)
        jma = pd.Series(index=close_series.index, dtype=float)
        jma.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            # Adaptive factor based on price volatility
            volatility = np.abs(close_series.iloc[i] - close_series.iloc[i-1])
            adaptive_alpha = alpha * (1 + volatility / close_series.iloc[i-1] if close_series.iloc[i-1] != 0 else alpha)
            adaptive_alpha = min(1, max(0, adaptive_alpha))
            
            jma.iloc[i] = adaptive_alpha * close_series.iloc[i] + (1 - adaptive_alpha) * jma.iloc[i-1]
        
        return jma
    
    def _calculate_laguerre_filter(self, close: np.ndarray, gamma: float = 0.8):
        """Calculate Laguerre Filter"""
        close_series = pd.Series(close)
        
        l0 = pd.Series(index=close_series.index, dtype=float)
        l1 = pd.Series(index=close_series.index, dtype=float)
        l2 = pd.Series(index=close_series.index, dtype=float)
        l3 = pd.Series(index=close_series.index, dtype=float)
        
        # Initialize
        l0.iloc[0] = l1.iloc[0] = l2.iloc[0] = l3.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            l0.iloc[i] = (1 - gamma) * close_series.iloc[i] + gamma * l0.iloc[i-1]
            l1.iloc[i] = -gamma * l0.iloc[i] + l0.iloc[i-1] + gamma * l1.iloc[i-1]
            l2.iloc[i] = -gamma * l1.iloc[i] + l1.iloc[i-1] + gamma * l2.iloc[i-1]
            l3.iloc[i] = -gamma * l2.iloc[i] + l2.iloc[i-1] + gamma * l3.iloc[i-1]
        
        laguerre = (l0 + 2 * l1 + 2 * l2 + l3) / 6
        return laguerre
    
    def _calculate_fisher_transform(self, high: np.ndarray, low: np.ndarray, period: int = 10):
        """Calculate Ehlers Fisher Transform"""
        high_series = pd.Series(high)
        low_series = pd.Series(low)
        
        # Normalize price to -1 to 1 range
        min_low = low_series.rolling(period).min()
        max_high = high_series.rolling(period).max()
        
        raw_value = 2 * ((high_series + low_series) / 2 - min_low) / (max_high - min_low + 1e-10) - 1
        raw_value = raw_value.clip(-0.999, 0.999)  # Prevent infinity
        
        # Fisher Transform
        fisher = pd.Series(index=high_series.index, dtype=float)
        fisher.iloc[0] = 0
        
        for i in range(1, len(raw_value)):
            smooth_value = 0.33 * raw_value.iloc[i] + 0.67 * (raw_value.iloc[i-1] if i > 0 else raw_value.iloc[i])
            fisher.iloc[i] = 0.5 * np.log((1 + smooth_value) / (1 - smooth_value + 1e-10)) + 0.5 * fisher.iloc[i-1]
        
        return fisher
    
    def _calculate_instantaneous_trendline(self, close: np.ndarray, alpha: float = 0.07):
        """Calculate Ehlers Instantaneous Trendline"""
        close_series = pd.Series(close)
        
        itrend = pd.Series(index=close_series.index, dtype=float)
        itrend.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            if i >= 7:
                itrend.iloc[i] = (alpha - alpha**2/4) * close_series.iloc[i] + \
                               0.5 * alpha**2 * close_series.iloc[i-1] - \
                               (alpha - 0.75 * alpha**2) * close_series.iloc[i-2] + \
                               2 * (1 - alpha) * itrend.iloc[i-1] - \
                               (1 - alpha)**2 * itrend.iloc[i-2]
            else:
                itrend.iloc[i] = close_series.iloc[i]
        
        return itrend
    
    def _calculate_cyber_cycle(self, close: np.ndarray, alpha: float = 0.07):
        """Calculate Ehlers Cyber Cycle"""
        close_series = pd.Series(close)
        
        smooth = pd.Series(index=close_series.index, dtype=float)
        cycle = pd.Series(index=close_series.index, dtype=float)
        
        # Initialize
        smooth.iloc[0] = cycle.iloc[0] = close_series.iloc[0]
        
        for i in range(1, len(close_series)):
            if i >= 7:
                smooth.iloc[i] = (close_series.iloc[i] + 2*close_series.iloc[i-1] + 2*close_series.iloc[i-2] + close_series.iloc[i-3]) / 6
                cycle.iloc[i] = (1 - 0.5*alpha)**2 * (smooth.iloc[i] - 2*smooth.iloc[i-1] + smooth.iloc[i-2]) + \
                               2*(1-alpha)*cycle.iloc[i-1] - (1-alpha)**2*cycle.iloc[i-2]
            else:
                smooth.iloc[i] = close_series.iloc[i]
                cycle.iloc[i] = 0
        
        return cycle
    
    def _calculate_rainbow_oscillator(self, close: np.ndarray, period: int = 2):
        """Calculate Rainbow Oscillator"""
        close_series = pd.Series(close)
        
        # Calculate 10 SMAs
        sma_values = []
        current_sma = close_series
        
        for i in range(10):
            current_sma = current_sma.rolling(period).mean()
            sma_values.append(current_sma)
        
        # Rainbow value is average of all SMAs
        rainbow = sum(sma_values) / len(sma_values)
        
        # Rainbow Oscillator
        rainbow_osc = ((close_series - rainbow) / rainbow) * 100
        
        return rainbow_osc
    
    def _calculate_rmi(self, close: np.ndarray, period: int = 14, momentum_period: int = 5):
        """Calculate Relative Momentum Index"""
        close_series = pd.Series(close)
        
        # Momentum
        momentum = close_series.diff(momentum_period)
        
        # Positive and negative momentum
        positive_momentum = momentum.where(momentum > 0, 0)
        negative_momentum = momentum.where(momentum < 0, 0).abs()
        
        # Average gains and losses
        avg_gain = positive_momentum.rolling(period).mean()
        avg_loss = negative_momentum.rolling(period).mean()
        
        # RMI
        rs = avg_gain / (avg_loss + 1e-10)
        rmi = 100 - (100 / (1 + rs))
        
        return rmi
    
    def _calculate_imi(self, open_prices: np.ndarray, close: np.ndarray, period: int = 14):
        """Calculate Intraday Momentum Index"""
        open_series = pd.Series(open_prices)
        close_series = pd.Series(close)
        
        # Intraday returns
        intraday_return = close_series - open_series
        
        # Positive and negative returns
        positive_return = intraday_return.where(intraday_return > 0, 0)
        negative_return = intraday_return.where(intraday_return < 0, 0).abs()
        
        # IMI calculation
        positive_sum = positive_return.rolling(period).sum()
        negative_sum = negative_return.rolling(period).sum()
        
        imi = 100 * positive_sum / (positive_sum + negative_sum + 1e-10)
        
        return imi
    
    def _calculate_psychological_line(self, close: np.ndarray, period: int = 12):
        """Calculate Psychological Line"""
        close_series = pd.Series(close)
        
        # Count rising periods
        rising = (close_series > close_series.shift(1)).astype(int)
        
        # Psychological Line
        psy = rising.rolling(period).sum() / period * 100
        
        return psy
    
    def _calculate_bollinger_optimized(self, close: np.ndarray, window: int = 20, std_dev: int = 2):
        """Optimized Bollinger Bands calculation"""
        close_series = pd.Series(close)
        sma = close_series.rolling(window=window, min_periods=1).mean()
        std = close_series.rolling(window=window, min_periods=1).std()
        
        bb_upper = sma + (std * std_dev)
        bb_lower = sma - (std * std_dev)
        
        return bb_upper, sma, bb_lower
    
    def get_trading_signals(self, indicators: pd.DataFrame) -> Dict[str, str]:
        """
        Generate trading signals based on technical indicators
        """
        latest = indicators.iloc[-1]
        signals = {}
        
        # RSI Signal
        if latest['RSI'] > 70:
            signals['RSI'] = 'SELL'
        elif latest['RSI'] < 30:
            signals['RSI'] = 'BUY'
        else:
            signals['RSI'] = 'NEUTRAL'
        
        # MACD Signal
        if latest['MACD'] > latest['MACD_Signal']:
            signals['MACD'] = 'BUY'
        else:
            signals['MACD'] = 'SELL'
        
        # EMA Signal
        if latest['EMA_20'] > latest['EMA_50']:
            signals['EMA'] = 'BUY'
        else:
            signals['EMA'] = 'SELL'
        
        return signals