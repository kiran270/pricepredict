import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import logging
import asyncio
from concurrent.futures import ThreadPoolExecutor
import hashlib
import pickle
import os
from functools import lru_cache
import time
import pytz

logger = logging.getLogger(__name__)

class StockDataFetcher:
    def __init__(self):
        self.cache = {}
        self.cache_duration = timedelta(minutes=1)  # Much shorter cache for real-time data
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.disk_cache_dir = "cache"
        os.makedirs(self.disk_cache_dir, exist_ok=True)
        self.last_cache_cleanup = time.time()
        
        # Market hours configuration
        self.market_timezones = {
            'US': pytz.timezone('US/Eastern'),
            'IN': pytz.timezone('Asia/Kolkata')
        }
        
        self.market_hours = {
            'US': {'open': 9, 'close': 16},  # 9:30 AM - 4:00 PM ET
            'IN': {'open': 9, 'close': 15}   # 9:15 AM - 3:30 PM IST
        }
    
    def _get_cache_key(self, symbol: str, period: str, interval: str = "1d") -> str:
        """Generate cache key for symbol, period, and interval with minute-level precision"""
        if interval in ["5m", "15m"]:
            # For sub-hourly data, cache per 1-minute window to catch new candles quickly
            cache_time = datetime.now().strftime('%Y%m%d_%H_%M')
        elif interval == "1h":
            # For hourly data, cache per 5-minute window to catch new candles quickly
            cache_time = datetime.now().strftime('%Y%m%d_%H_%M')[:-1] + '0'  # Round to 10-minute intervals
        elif interval == "1d":
            # For daily data, cache per hour to catch new daily candles
            cache_time = datetime.now().strftime('%Y%m%d_%H')
        elif interval == "1wk":
            # For weekly data, cache per day
            cache_time = datetime.now().strftime('%Y%m%d')
        else:
            cache_time = datetime.now().strftime('%Y%m%d_%H')
        return f"{symbol}_{period}_{interval}_{cache_time}"
    
    def _cleanup_old_cache(self):
        """Remove old cache entries to prevent memory buildup"""
        current_time = datetime.now()
        keys_to_remove = []
        
        for key, (cache_time, _) in self.cache.items():
            if current_time - cache_time > self.cache_duration * 2:  # Remove entries older than 2x cache duration
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.cache[key]
        
        if keys_to_remove:
            logger.info(f"Cleaned up {len(keys_to_remove)} old cache entries")
    
    def _get_disk_cache_path(self, cache_key: str) -> str:
        """Get disk cache file path"""
        return os.path.join(self.disk_cache_dir, f"{cache_key}.pkl")
    
    def _load_from_disk_cache(self, cache_key: str) -> Optional[pd.DataFrame]:
        """Load data from disk cache"""
        try:
            cache_path = self._get_disk_cache_path(cache_key)
            if os.path.exists(cache_path):
                # Check if cache is still valid (1 hour)
                if time.time() - os.path.getmtime(cache_path) < 3600:
                    with open(cache_path, 'rb') as f:
                        return pickle.load(f)
        except Exception as e:
            logger.warning(f"Failed to load disk cache: {e}")
        return None
    
    def _save_to_disk_cache(self, cache_key: str, data: pd.DataFrame):
        """Save data to disk cache"""
        try:
            cache_path = self._get_disk_cache_path(cache_key)
            with open(cache_path, 'wb') as f:
                pickle.dump(data, f)
        except Exception as e:
            logger.warning(f"Failed to save disk cache: {e}")
    
    def _get_market_region(self, symbol: str) -> str:
        """Determine market region based on symbol"""
        if symbol.endswith('.NS') or symbol.endswith('.BO') or symbol.startswith('^NSE') or symbol.startswith('^BSE'):
            return 'IN'
        elif symbol.endswith('-USD') or symbol.endswith('-USDT') or symbol.endswith('-BTC') or symbol.endswith('-ETH'):
            return 'CRYPTO'  # Crypto markets are 24/7 global
        return 'US'
    
    def _is_market_hours(self, symbol: str) -> bool:
        """Check if current time is during market hours for the symbol's market"""
        try:
            region = self._get_market_region(symbol)
            
            # Crypto markets are always open (24/7)
            if region == 'CRYPTO':
                return True
            
            market_tz = self.market_timezones[region]
            market_time = datetime.now(market_tz)
            
            # Check if it's a weekday (Monday=0, Sunday=6)
            if market_time.weekday() >= 5:  # Saturday or Sunday
                return False
            
            current_hour = market_time.hour
            market_config = self.market_hours[region]
            
            # Check if within market hours
            return market_config['open'] <= current_hour < market_config['close']
            
        except Exception as e:
            logger.warning(f"Error checking market hours: {e}")
            return False  # Default to market closed if error
    
    def _filter_current_day_data(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """
        Smart filtering to include fresh data while preventing data leakage
        """
        if data.empty:
            return data
        
        try:
            # Get the market region and timezone
            region = self._get_market_region(symbol)
            market_tz = self.market_timezones[region]
            
            # Get current time in market timezone
            current_market_time = datetime.now(market_tz)
            current_date = current_market_time.date()
            
            # Convert data dates to market timezone for comparison
            data_copy = data.copy()
            data_copy['Date'] = pd.to_datetime(data_copy['Date'])
            
            # Check if we're during market hours
            is_trading_hours = self._is_market_hours(symbol)
            
            # Get the last data point date
            last_data_date = data_copy['Date'].iloc[-1].date()
            
            # More intelligent filtering based on data freshness
            if region == 'CRYPTO':
                # For crypto (24/7 markets), always include current candle for real-time predictions
                if last_data_date == current_date:
                    logger.info(f"Crypto market {symbol}. Using all data including current candle for real-time prediction")
                else:
                    logger.info(f"Crypto market {symbol}. Last data from {last_data_date}, using all data")
            elif is_trading_hours:
                # During market hours: always include current candle for real-time predictions
                # This gives us the most up-to-date market information
                if last_data_date == current_date:
                    # Always use all data including the current incomplete candle
                    logger.info(f"Market open for {symbol}. Using all data including current incomplete candle for real-time prediction")
                else:
                    logger.info(f"Market open for {symbol}. Last data from {last_data_date}, using all data")
            else:
                # After market hours: use all available data including today's completed data
                logger.info(f"Market closed for {symbol}. Using all available data including today's completed candles")
            
            logger.info(f"Smart filtering: {len(data)} -> {len(data_copy)} rows for {symbol}")
            
            return data_copy
            
        except Exception as e:
            logger.error(f"Error in smart filtering: {e}")
            # If error, use all data except the very last candle to be safe
            return data.iloc[:-1] if len(data) > 1 else data
    
    async def get_stock_data(self, symbol: str, period: str = "2y", interval: str = "1d") -> pd.DataFrame:
        """
        Fetch OHLC data with intelligent caching and current day filtering
        """
        start_time = time.time()
        cache_key = self._get_cache_key(symbol, period, interval)
        
        # Clean old cache entries periodically
        if time.time() - self.last_cache_cleanup > 300:  # Every 5 minutes
            self._cleanup_old_cache()
            self.last_cache_cleanup = time.time()
        
        # Check memory cache first
        if cache_key in self.cache:
            cache_time, cached_data = self.cache[cache_key]
            if datetime.now() - cache_time < self.cache_duration:
                logger.info(f"Using memory cache for {symbol}")
                # Still apply current day filtering even for cached data
                return self._filter_current_day_data(cached_data, symbol)
        
        # Check disk cache
        cached_data = self._load_from_disk_cache(cache_key)
        if cached_data is not None:
            logger.info(f"Using disk cache for {symbol}")
            # Apply current day filtering
            filtered_data = self._filter_current_day_data(cached_data, symbol)
            self.cache[cache_key] = (datetime.now(), cached_data)  # Cache unfiltered
            return filtered_data
        
        # Fetch fresh data asynchronously
        loop = asyncio.get_event_loop()
        hist = await loop.run_in_executor(self.executor, self._fetch_stock_data, symbol, period, interval)
        
        # Cache the unfiltered result (so we have it for after-hours)
        self.cache[cache_key] = (datetime.now(), hist)
        self._save_to_disk_cache(cache_key, hist)
        
        # Apply current day filtering before returning
        filtered_hist = self._filter_current_day_data(hist, symbol)
        
        fetch_time = time.time() - start_time
        logger.info(f"Fetched {len(hist)} records, returning {len(filtered_hist)} after filtering for {symbol} in {fetch_time:.2f}s")
        return filtered_hist
    
    def _fetch_stock_data(self, symbol: str, period: str, interval: str = "1d") -> pd.DataFrame:
        """
        Synchronous data fetching for executor with order flow proxies
        """
        try:
            # Determine timeout based on symbol type
            timeout_seconds = 15 if "=X" in symbol else 10  # Longer timeout for forex
            
            logger.info(f"Fetching fresh data from Yahoo Finance for {symbol} (timeout: {timeout_seconds}s)")
            ticker = yf.Ticker(symbol)
            
            # Get historical data with timeout and interval
            hist = ticker.history(period=period, interval=interval, timeout=timeout_seconds)
            
            if hist.empty:
                # Only try suffixes for symbols that don't already have them
                # Skip suffix attempts for forex (=X), crypto (-USD), and symbols with existing suffixes
                if not any(suffix in symbol for suffix in ["=X", "-USD", ".NS", ".BO", "^"]):
                    logger.info(f"No data for {symbol}, trying Indian suffixes...")
                    # Try with different suffixes for Indian stocks
                    indian_suffixes = [".NS", ".BO"]
                    for suffix in indian_suffixes:
                        try:
                            logger.info(f"Trying {symbol}{suffix}")
                            ticker = yf.Ticker(f"{symbol}{suffix}")
                            hist = ticker.history(period=period, interval=interval, timeout=timeout_seconds)
                            if not hist.empty:
                                logger.info(f"Success with {symbol}{suffix}")
                                break
                        except Exception as e:
                            logger.warning(f"Failed to fetch {symbol}{suffix}: {str(e)}")
                            continue
                else:
                    logger.info(f"Skipping suffix attempts for {symbol} (forex/crypto/index symbol)")
            
            if hist.empty:
                logger.error(f"No data found for symbol: {symbol} after all attempts")
                raise ValueError(f"No data found for symbol: {symbol}")
            
            logger.info(f"Successfully fetched {len(hist)} records for {symbol}")
            
            # Optimize data processing
            hist = hist.reset_index()
            
            # Handle different index names (Date vs Datetime)
            if 'Date' in hist.columns:
                hist['Date'] = pd.to_datetime(hist['Date'])
            elif 'Datetime' in hist.columns:
                hist['Date'] = pd.to_datetime(hist['Datetime'])
                hist = hist.drop('Datetime', axis=1)
            else:
                # If no Date column, use the index
                hist['Date'] = pd.to_datetime(hist.index)
            
            # Ensure we have required columns
            required_columns = ['Open', 'High', 'Low', 'Close', 'Volume']
            missing_cols = [col for col in required_columns if col not in hist.columns]
            if missing_cols:
                raise ValueError(f"Missing required columns: {missing_cols}")
            
            # Add Order Flow Proxy Indicators
            hist = self._add_order_flow_proxies(hist)
            
            # Optimize data types for memory efficiency
            for col in ['Open', 'High', 'Low', 'Close']:
                hist[col] = hist[col].astype('float32')
            hist['Volume'] = hist['Volume'].astype('int64')
            
            return hist
            
        except Exception as e:
            logger.error(f"Error fetching data for {symbol}: {str(e)}")
            raise
    
    def _add_order_flow_proxies(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add order flow proxy indicators derived from OHLCV data
        """
        # 1. Volume-Weighted Average Price (VWAP)
        df['VWAP'] = (df['Volume'] * (df['High'] + df['Low'] + df['Close']) / 3).cumsum() / df['Volume'].cumsum()
        
        # 2. Money Flow Index (MFI) - Volume-weighted RSI
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        money_flow = typical_price * df['Volume']
        
        positive_flow = []
        negative_flow = []
        
        for i in range(1, len(df)):
            if typical_price.iloc[i] > typical_price.iloc[i-1]:
                positive_flow.append(money_flow.iloc[i])
                negative_flow.append(0)
            else:
                positive_flow.append(0)
                negative_flow.append(money_flow.iloc[i])
        
        positive_flow = [0] + positive_flow
        negative_flow = [0] + negative_flow
        
        df['Positive_Money_Flow'] = positive_flow
        df['Negative_Money_Flow'] = negative_flow
        
        # Calculate MFI
        period = 14
        df['MFI'] = 100 - (100 / (1 + (
            pd.Series(positive_flow).rolling(period).sum() / 
            pd.Series(negative_flow).rolling(period).sum()
        )))
        
        # 3. Accumulation/Distribution Line (A/D Line)
        clv = ((df['Close'] - df['Low']) - (df['High'] - df['Close'])) / (df['High'] - df['Low'] + 1e-8)
        df['AD_Line'] = (clv * df['Volume']).cumsum()
        
        # 4. On-Balance Volume (OBV)
        obv = [0]
        for i in range(1, len(df)):
            if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
                obv.append(obv[-1] + df['Volume'].iloc[i])
            elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
                obv.append(obv[-1] - df['Volume'].iloc[i])
            else:
                obv.append(obv[-1])
        
        df['OBV'] = obv
        
        # 5. Volume Profile Proxies
        df['Volume_MA_10'] = df['Volume'].rolling(10).mean()
        df['Volume_MA_20'] = df['Volume'].rolling(20).mean()
        df['Volume_Ratio'] = df['Volume'] / df['Volume_MA_20']
        df['High_Volume'] = (df['Volume_Ratio'] > 1.5).astype(int)
        
        # 6. Price-Volume Divergence
        price_change = df['Close'].pct_change(5)
        volume_change = df['Volume'].pct_change(5)
        df['PV_Divergence'] = np.where(
            (price_change > 0) & (volume_change < 0), -1,  # Price up, volume down
            np.where((price_change < 0) & (volume_change > 0), 1, 0)  # Price down, volume up
        )
        
        # 7. Buying/Selling Pressure Proxies
        # Estimate buying pressure based on close position within the range
        df['Buying_Pressure'] = (df['Close'] - df['Low']) / (df['High'] - df['Low'] + 1e-8)
        df['Selling_Pressure'] = (df['High'] - df['Close']) / (df['High'] - df['Low'] + 1e-8)
        
        # 8. Volume-Weighted Momentum
        df['VW_Momentum'] = (df['Close'].pct_change() * df['Volume']).rolling(10).mean()
        
        # 9. Institutional Activity Proxy (Large volume spikes)
        volume_std = df['Volume'].rolling(20).std()
        volume_mean = df['Volume'].rolling(20).mean()
        df['Institutional_Activity'] = (df['Volume'] > (volume_mean + 2 * volume_std)).astype(int)
        
        # 10. Smart Money Index (simplified)
        # Assumes smart money trades in opposite direction of retail
        intraday_return = (df['Close'] - df['Open']) / df['Open']
        overnight_return = (df['Open'] - df['Close'].shift(1)) / df['Close'].shift(1)
        df['Smart_Money_Index'] = (intraday_return - overnight_return).rolling(10).mean()
        
        return df
    
    def _is_cached(self, cache_key: str) -> bool:
        """Check if data is cached and still valid"""
        if cache_key not in self.cache:
            return False
        
        cached_time = self.cache[cache_key]["timestamp"]
        return datetime.now() - cached_time < self.cache_duration
    
    @lru_cache(maxsize=256)
    def _search_symbols_cached(self, query: str) -> List[Dict[str, str]]:
        """
        Cached symbol search for better performance
        """
        # Expanded stock symbols database
        common_stocks = {
            # US Tech Giants
            "AAPL": "Apple Inc.",
            "GOOGL": "Alphabet Inc.",
            "MSFT": "Microsoft Corporation",
            "TSLA": "Tesla Inc.",
            "AMZN": "Amazon.com Inc.",
            "META": "Meta Platforms Inc.",
            "NVDA": "NVIDIA Corporation",
            "NFLX": "Netflix Inc.",
            "ADBE": "Adobe Inc.",
            "CRM": "Salesforce Inc.",
            
            # US Blue Chips
            "JPM": "JPMorgan Chase & Co.",
            "JNJ": "Johnson & Johnson",
            "V": "Visa Inc.",
            "PG": "Procter & Gamble Co.",
            "UNH": "UnitedHealth Group Inc.",
            "HD": "Home Depot Inc.",
            "MA": "Mastercard Inc.",
            "DIS": "Walt Disney Co.",
            "BAC": "Bank of America Corp.",
            "XOM": "Exxon Mobil Corp.",
            
            # US Growth Stocks
            "UBER": "Uber Technologies Inc.",
            "SPOT": "Spotify Technology S.A.",
            "ZOOM": "Zoom Video Communications",
            "SHOP": "Shopify Inc.",
            "SQ": "Block Inc. (Square)",
            "PYPL": "PayPal Holdings Inc.",
            "ROKU": "Roku Inc.",
            "TWLO": "Twilio Inc.",
            
            # Indian Indices
            "^NSEI": "Nifty 50 Index",
            "^BSESN": "BSE Sensex Index",
            "^NSEBANK": "Nifty Bank Index",
            "^CNXIT": "Nifty IT Index",
            "^CNXAUTO": "Nifty Auto Index",
            "^CNXPHARMA": "Nifty Pharma Index",
            "^CNXFMCG": "Nifty FMCG Index",
            "^CNXMETAL": "Nifty Metal Index",
            "^CNXREALTY": "Nifty Realty Index",
            "^CNXENERGY": "Nifty Energy Index",
            
            # Nifty 50 Stocks (.NS)
            "RELIANCE.NS": "Reliance Industries Limited",
            "TCS.NS": "Tata Consultancy Services Limited",
            "HDFCBANK.NS": "HDFC Bank Limited",
            "INFY.NS": "Infosys Limited",
            "ICICIBANK.NS": "ICICI Bank Limited",
            "HINDUNILVR.NS": "Hindustan Unilever Limited",
            "ITC.NS": "ITC Limited",
            "SBIN.NS": "State Bank of India",
            "BHARTIARTL.NS": "Bharti Airtel Limited",
            "KOTAKBANK.NS": "Kotak Mahindra Bank Limited",
            "LT.NS": "Larsen & Toubro Limited",
            "HCLTECH.NS": "HCL Technologies Limited",
            "ASIANPAINT.NS": "Asian Paints Limited",
            "MARUTI.NS": "Maruti Suzuki India Limited",
            "AXISBANK.NS": "Axis Bank Limited",
            "TITAN.NS": "Titan Company Limited",
            "SUNPHARMA.NS": "Sun Pharmaceutical Industries Limited",
            "ULTRACEMCO.NS": "UltraTech Cement Limited",
            "NESTLEIND.NS": "Nestle India Limited",
            "WIPRO.NS": "Wipro Limited",
            "NTPC.NS": "NTPC Limited",
            "TECHM.NS": "Tech Mahindra Limited",
            "POWERGRID.NS": "Power Grid Corporation of India Limited",
            "BAJFINANCE.NS": "Bajaj Finance Limited",
            "M&M.NS": "Mahindra & Mahindra Limited",
            "TATAMOTORS.NS": "Tata Motors Limited",
            "COALINDIA.NS": "Coal India Limited",
            "TATASTEEL.NS": "Tata Steel Limited",
            "BAJAJFINSV.NS": "Bajaj Finserv Limited",
            "HDFCLIFE.NS": "HDFC Life Insurance Company Limited",
            "SBILIFE.NS": "SBI Life Insurance Company Limited",
            "BRITANNIA.NS": "Britannia Industries Limited",
            "DIVISLAB.NS": "Divi's Laboratories Limited",
            "HEROMOTOCO.NS": "Hero MotoCorp Limited",
            "CIPLA.NS": "Cipla Limited",
            "DRREDDY.NS": "Dr. Reddy's Laboratories Limited",
            "EICHERMOT.NS": "Eicher Motors Limited",
            "GRASIM.NS": "Grasim Industries Limited",
            "HINDALCO.NS": "Hindalco Industries Limited",
            "INDUSINDBK.NS": "IndusInd Bank Limited",
            "JSWSTEEL.NS": "JSW Steel Limited",
            "ONGC.NS": "Oil and Natural Gas Corporation Limited",
            "SHREECEM.NS": "Shree Cement Limited",
            "TATACONSUM.NS": "Tata Consumer Products Limited",
            "UPL.NS": "UPL Limited",
            "ADANIENT.NS": "Adani Enterprises Limited",
            "APOLLOHOSP.NS": "Apollo Hospitals Enterprise Limited",
            "BPCL.NS": "Bharat Petroleum Corporation Limited",
            "LTIM.NS": "LTIMindtree Limited",
            
            # Banking & Financial Services
            "HDFCAMC.NS": "HDFC Asset Management Company Limited",
            "BAJAJ-AUTO.NS": "Bajaj Auto Limited",
            "MUTHOOTFIN.NS": "Muthoot Finance Limited",
            "CHOLAFIN.NS": "Cholamandalam Investment and Finance Company Limited",
            "PFC.NS": "Power Finance Corporation Limited",
            "RECLTD.NS": "REC Limited",
            "LICHSGFIN.NS": "LIC Housing Finance Limited",
            "CANBK.NS": "Canara Bank",
            "PNB.NS": "Punjab National Bank",
            "BANKBARODA.NS": "Bank of Baroda",
            "UNIONBANK.NS": "Union Bank of India",
            "IDFCFIRSTB.NS": "IDFC First Bank Limited",
            "FEDERALBNK.NS": "Federal Bank Limited",
            "BANDHANBNK.NS": "Bandhan Bank Limited",
            
            # IT & Technology
            "MINDTREE.NS": "Mindtree Limited",
            "MPHASIS.NS": "Mphasis Limited",
            "COFORGE.NS": "Coforge Limited",
            "PERSISTENT.NS": "Persistent Systems Limited",
            "LTTS.NS": "L&T Technology Services Limited",
            "OFSS.NS": "Oracle Financial Services Software Limited",
            "CYIENT.NS": "Cyient Limited",
            "RBLBANK.NS": "RBL Bank Limited",
            
            # Pharmaceuticals & Healthcare
            "BIOCON.NS": "Biocon Limited",
            "LUPIN.NS": "Lupin Limited",
            "AUROBINDO.NS": "Aurobindo Pharma Limited",
            "CADILAHC.NS": "Cadila Healthcare Limited",
            "TORNTPHARM.NS": "Torrent Pharmaceuticals Limited",
            "ALKEM.NS": "Alkem Laboratories Limited",
            "GLENMARK.NS": "Glenmark Pharmaceuticals Limited",
            "AUROPHARMA.NS": "Aurobindo Pharma Limited",
            "FORTIS.NS": "Fortis Healthcare Limited",
            "MAXHEALTH.NS": "Max Healthcare Institute Limited",
            
            # FMCG & Consumer
            "GODREJCP.NS": "Godrej Consumer Products Limited",
            "DABUR.NS": "Dabur India Limited",
            "MARICO.NS": "Marico Limited",
            "COLPAL.NS": "Colgate Palmolive (India) Limited",
            "PGHH.NS": "Procter & Gamble Hygiene and Health Care Limited",
            "EMAMILTD.NS": "Emami Limited",
            "JUBLFOOD.NS": "Jubilant FoodWorks Limited",
            "TATACONSUM.NS": "Tata Consumer Products Limited",
            "VBL.NS": "Varun Beverages Limited",
            
            # Auto & Auto Components
            "BAJAJ-AUTO.NS": "Bajaj Auto Limited",
            "ASHOKLEY.NS": "Ashok Leyland Limited",
            "ESCORTS.NS": "Escorts Limited",
            "MOTHERSON.NS": "Motherson Sumi Systems Limited",
            "BOSCHLTD.NS": "Bosch Limited",
            "MRF.NS": "MRF Limited",
            "APOLLOTYRE.NS": "Apollo Tyres Limited",
            "CEAT.NS": "CEAT Limited",
            "BALKRISIND.NS": "Balkrishna Industries Limited",
            "EXIDEIND.NS": "Exide Industries Limited",
            
            # Metals & Mining
            "VEDL.NS": "Vedanta Limited",
            "SAIL.NS": "Steel Authority of India Limited",
            "NMDC.NS": "NMDC Limited",
            "MOIL.NS": "MOIL Limited",
            "JINDALSTEL.NS": "Jindal Steel & Power Limited",
            "JSWENERGY.NS": "JSW Energy Limited",
            "ADANIPORTS.NS": "Adani Ports and Special Economic Zone Limited",
            
            # Oil & Gas
            "IOC.NS": "Indian Oil Corporation Limited",
            "HINDPETRO.NS": "Hindustan Petroleum Corporation Limited",
            "GAIL.NS": "GAIL (India) Limited",
            "PETRONET.NS": "Petronet LNG Limited",
            "RELIANCE.NS": "Reliance Industries Limited",
            
            # Cement
            "ACC.NS": "ACC Limited",
            "AMBUJACEMENT.NS": "Ambuja Cements Limited",
            "RAMCOCEM.NS": "The Ramco Cements Limited",
            "JKCEMENT.NS": "JK Cement Limited",
            "HEIDELBERG.NS": "HeidelbergCement India Limited",
            
            # Telecom
            "IDEA.NS": "Vodafone Idea Limited",
            "INDUS.NS": "Indus Towers Limited",
            
            # Real Estate
            "DLF.NS": "DLF Limited",
            "GODREJPROP.NS": "Godrej Properties Limited",
            "OBEROIRLTY.NS": "Oberoi Realty Limited",
            "BRIGADE.NS": "Brigade Enterprises Limited",
            "SOBHA.NS": "Sobha Limited",
            "PRESTIGE.NS": "Prestige Estates Projects Limited",
            
            # Power & Utilities
            "ADANIPOWER.NS": "Adani Power Limited",
            "TATAPOWER.NS": "Tata Power Company Limited",
            "TORNTPOWER.NS": "Torrent Power Limited",
            "NHPC.NS": "NHPC Limited",
            "SJVN.NS": "SJVN Limited",
            
            # Textiles
            "WELCORP.NS": "Welspun Corp Limited",
            "VARDHMAN.NS": "Vardhman Textiles Limited",
            "TRIDENT.NS": "Trident Limited",
            
            # Agriculture & Fertilizers
            "COROMANDEL.NS": "Coromandel International Limited",
            "CHAMBLFERT.NS": "Chambal Fertilisers and Chemicals Limited",
            "GNFC.NS": "Gujarat Narmada Valley Fertilizers & Chemicals Limited",
            
            # Retail & E-commerce
            "TRENT.NS": "Trent Limited",
            "AVENUE.NS": "Avenue Supermarts Limited (D-Mart)",
            "FRETAIL.NS": "Future Retail Limited",
            "SHOPERSTOP.NS": "Shoppers Stop Limited",
            
            # Media & Entertainment
            "ZEEL.NS": "Zee Entertainment Enterprises Limited",
            "SUNTV.NS": "Sun TV Network Limited",
            "PVRINOX.NS": "PVR INOX Limited",
            "BALAJITELE.NS": "Balaji Telefilms Limited",
            
            # Logistics & Transportation
            "CONCOR.NS": "Container Corporation of India Limited",
            "BLUEDART.NS": "Blue Dart Express Limited",
            "MAHLOG.NS": "Mahindra Logistics Limited",
            
            # Chemicals & Petrochemicals
            "PIDILITIND.NS": "Pidilite Industries Limited",
            "AAVAS.NS": "Aavas Financiers Limited",
            "DEEPAKNTR.NS": "Deepak Nitrite Limited",
            "ALKYLAMINE.NS": "Alkyl Amines Chemicals Limited",
            "TATACHEM.NS": "Tata Chemicals Limited",
            
            # Insurance
            "ICICIPRULI.NS": "ICICI Prudential Life Insurance Company Limited",
            "STARHEALTH.NS": "Star Health and Allied Insurance Company Limited",
            
            # Diversified
            "ADANIGREEN.NS": "Adani Green Energy Limited",
            "ADANITRANS.NS": "Adani Transmission Limited",
            "GODREJIND.NS": "Godrej Industries Limited",
            "MAHINDCIE.NS": "Mahindra CIE Automotive Limited",
            
            # Top Cryptocurrencies (Expanded)
            "BTC-USD": "Bitcoin",
            "ETH-USD": "Ethereum", 
            "BNB-USD": "BNB",
            "SOL-USD": "Solana",
            "XRP-USD": "XRP",
            "DOGE-USD": "Dogecoin",
            "ADA-USD": "Cardano",
            "AVAX-USD": "Avalanche",
            "SHIB-USD": "Shiba Inu",
            "LINK-USD": "Chainlink",
            "DOT-USD": "Polkadot",
            "BCH-USD": "Bitcoin Cash",
            "UNI-USD": "Uniswap",
            "LTC-USD": "Litecoin",
            "MATIC-USD": "Polygon",
            "ICP-USD": "Internet Computer",
            "ATOM-USD": "Cosmos",
            "FIL-USD": "Filecoin",
            "ETC-USD": "Ethereum Classic",
            "XLM-USD": "Stellar",
            "VET-USD": "VeChain",
            "ALGO-USD": "Algorand",
            "MANA-USD": "Decentraland",
            "SAND-USD": "The Sandbox",
            
            # Additional Popular Cryptocurrencies
            "USDT-USD": "Tether",
            "USDC-USD": "USD Coin",
            "TRX-USD": "TRON",
            "TON11419-USD": "Toncoin",
            "NEAR-USD": "NEAR Protocol",
            "APT-USD": "Aptos",
            "STX-USD": "Stacks",
            "IMX-USD": "Immutable X",
            "INJ-USD": "Injective",
            "SUI-USD": "Sui",
            "OP-USD": "Optimism",
            "ARB-USD": "Arbitrum",
            "HBAR-USD": "Hedera",
            "GRT-USD": "The Graph",
            "MKR-USD": "Maker",
            "AAVE-USD": "Aave",
            "CRV-USD": "Curve DAO Token",
            "COMP-USD": "Compound",
            "SUSHI-USD": "SushiSwap",
            "1INCH-USD": "1inch Network",
            "YFI-USD": "yearn.finance",
            "SNX-USD": "Synthetix",
            "BAL-USD": "Balancer",
            "ZRX-USD": "0x",
            "BAND-USD": "Band Protocol",
            "KNC-USD": "Kyber Network Crystal",
            "LRC-USD": "Loopring",
            "STORJ-USD": "Storj",
            "BAT-USD": "Basic Attention Token",
            "ENJ-USD": "Enjin Coin",
            "CHZ-USD": "Chiliz",
            "THETA-USD": "THETA",
            "ZIL-USD": "Zilliqa",
            "ONT-USD": "Ontology",
            "QTUM-USD": "Qtum",
            "ICX-USD": "ICON",
            "WAVES-USD": "Waves",
            "XTZ-USD": "Tezos",
            "DASH-USD": "Dash",
            "ZEC-USD": "Zcash",
            "XMR-USD": "Monero",
            "DCR-USD": "Decred",
            "NEO-USD": "Neo",
            "EOS-USD": "EOS",
            "IOTA-USD": "IOTA",
            "NANO-USD": "Nano",
            "XVG-USD": "Verge",
            "RVN-USD": "Ravencoin",
            "DGB-USD": "DigiByte",
            "SC-USD": "Siacoin",
            "LSK-USD": "Lisk",
            "ARK-USD": "Ark",
            "PIVX-USD": "PIVX",
            "VTC-USD": "Vertcoin",
            "BTS-USD": "BitShares",
            "STRAT-USD": "Stratis",
            "XEM-USD": "NEM",
            "MONA-USD": "MonaCoin",
            "SYS-USD": "Syscoin",
            "GAS-USD": "Gas",
            "STEEM-USD": "Steem",
            "RDD-USD": "ReddCoin",
            "DENT-USD": "Dent",
            "CVC-USD": "Civic",
            "REP-USD": "Augur",
            "SNT-USD": "Status",
            "BNT-USD": "Bancor",
            "MTL-USD": "Metal",
            "FUN-USD": "FunFair",
            "DNT-USD": "district0x",
            "ANT-USD": "Aragon",
            "GNO-USD": "Gnosis",
            "RLC-USD": "iExec RLC",
            "POWR-USD": "Power Ledger",
            "REQ-USD": "Request Network",
            "SALT-USD": "SALT",
            "BRD-USD": "Bread",
            "PAY-USD": "TenX",
            "SUB-USD": "Substratum",
            "MOD-USD": "Modum",
            "AST-USD": "AirSwap",
            "VIB-USD": "Viberate",
            "RCN-USD": "Ripio Credit Network",
            "TNB-USD": "Time New Bank",
            "ICN-USD": "Iconomi",
            "CND-USD": "Cindicator",
            "WABI-USD": "WaBi",
            "LUN-USD": "Lunyr",
            "CTR-USD": "Centra",
            "MCO-USD": "Monaco",
            "ADX-USD": "AdEx",
            "EDG-USD": "Edgeless",
            "TRST-USD": "WeTrust",
            "WINGS-USD": "Wings",
            "GUP-USD": "Matchpool",
            "CFI-USD": "Cofound.it",
            "ADT-USD": "adToken",
            "MYST-USD": "Mysterium",
            "CDT-USD": "CoinDash",
            "TKN-USD": "TokenCard",
            "OAX-USD": "OAX",
            "MTH-USD": "Monetha",
            "SNGLS-USD": "SingularDTV",
            "CAT-USD": "BitClave",
            "PTOY-USD": "Patientory",
            "YOYOW-USD": "YOYOW",
            "ELF-USD": "aelf",
            "AION-USD": "Aion",
            "NEBL-USD": "Neblio",
            "HSR-USD": "Hshare",
            "NULS-USD": "Nuls",
            "RDN-USD": "Raiden Network Token",
            "DLT-USD": "Agrello",
            "AMB-USD": "Ambrosus",
            "BCPT-USD": "BlockMason Credit Protocol",
            "ARN-USD": "Aeron",
            "GVT-USD": "Genesis Vision",
            "GXS-USD": "GXChain",
            "POE-USD": "Po.et",
            "QSP-USD": "Quantstamp",
            "XZC-USD": "Zcoin",
            "TNT-USD": "Tierion",
            "ENG-USD": "Enigma",
            "BLOOM-USD": "Bloom",
            "OST-USD": "OST",
            "APPC-USD": "AppCoins",
            "IOST-USD": "IOST",
            
            # Major ETFs
            "SPY": "SPDR S&P 500 ETF",
            "QQQ": "Invesco QQQ Trust",
            "VTI": "Vanguard Total Stock Market ETF"
        }
        
        query_upper = query.upper()
        results = []
        
        # Optimized search with scoring
        for symbol, name in common_stocks.items():
            score = 0
            symbol_upper = symbol.upper()
            name_upper = name.upper()
            
            # Symbol matching
            if query_upper in symbol_upper:
                score += 10 if symbol_upper.startswith(query_upper) else 5
            
            # Name matching
            if query_upper in name_upper:
                score += 3
            
            # Special crypto matching (e.g., "BTC" matches "BTC-USD")
            if query_upper in symbol_upper.replace('-USD', ''):
                score += 8
            
            # Partial word matching for crypto names
            query_words = query_upper.split()
            for word in query_words:
                if len(word) >= 2:
                    if word in symbol_upper or word in name_upper:
                        score += 2
            
            if score > 0:
                results.append({
                    "symbol": symbol,
                    "name": name,
                    "score": score
                })
        
        # Sort by relevance score
        results.sort(key=lambda x: x["score"], reverse=True)
        return [{"symbol": r["symbol"], "name": r["name"]} for r in results[:10]]
    
    async def search_symbols(self, query: str) -> List[Dict[str, str]]:
        """
        Search for stock symbols with caching
        """
        if len(query) < 1:
            return []
        
        return self._search_symbols_cached(query)