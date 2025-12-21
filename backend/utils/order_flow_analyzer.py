import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
import logging

logger = logging.getLogger(__name__)

class OrderFlowAnalyzer:
    """
    Advanced Order Flow Analysis using proxy indicators
    """
    
    def __init__(self):
        self.volume_profile_bins = 20
        self.poc_threshold = 0.7  # Point of Control threshold
    
    def analyze_order_flow(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Comprehensive order flow analysis
        """
        try:
            analysis = {}
            
            # 1. Volume Profile Analysis
            analysis['volume_profile'] = self._calculate_volume_profile(df)
            
            # 2. Market Microstructure
            analysis['microstructure'] = self._analyze_microstructure(df)
            
            # 3. Institutional vs Retail Activity
            analysis['flow_classification'] = self._classify_order_flow(df)
            
            # 4. Liquidity Analysis
            analysis['liquidity'] = self._analyze_liquidity(df)
            
            # 5. Order Flow Momentum
            analysis['flow_momentum'] = self._calculate_flow_momentum(df)
            
            return analysis
            
        except Exception as e:
            logger.error(f"Order flow analysis error: {e}")
            return {}
    
    def _calculate_volume_profile(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate Volume Profile (VPOC, VAH, VAL)"""
        try:
            recent_data = df.tail(50)  # Last 50 days
            
            # Create price bins
            price_min = recent_data['Low'].min()
            price_max = recent_data['High'].max()
            price_bins = np.linspace(price_min, price_max, self.volume_profile_bins)
            
            # Calculate volume at each price level
            volume_at_price = np.zeros(len(price_bins) - 1)
            
            for _, row in recent_data.iterrows():
                # Distribute volume across the day's price range
                day_range = row['High'] - row['Low']
                if day_range > 0:
                    for i in range(len(price_bins) - 1):
                        bin_low = price_bins[i]
                        bin_high = price_bins[i + 1]
                        
                        # Check if this price bin intersects with the day's range
                        if bin_low <= row['High'] and bin_high >= row['Low']:
                            # Calculate overlap and distribute volume proportionally
                            overlap = min(bin_high, row['High']) - max(bin_low, row['Low'])
                            volume_fraction = overlap / day_range
                            volume_at_price[i] += row['Volume'] * volume_fraction
            
            # Find Point of Control (POC) - price with highest volume
            poc_index = np.argmax(volume_at_price)
            poc_price = (price_bins[poc_index] + price_bins[poc_index + 1]) / 2
            
            # Calculate Value Area (70% of volume)
            total_volume = np.sum(volume_at_price)
            target_volume = total_volume * self.poc_threshold
            
            # Find Value Area High (VAH) and Value Area Low (VAL)
            cumulative_volume = 0
            val_index = poc_index
            vah_index = poc_index
            
            while cumulative_volume < target_volume and (val_index > 0 or vah_index < len(volume_at_price) - 1):
                if val_index > 0:
                    val_index -= 1
                    cumulative_volume += volume_at_price[val_index]
                if vah_index < len(volume_at_price) - 1 and cumulative_volume < target_volume:
                    vah_index += 1
                    cumulative_volume += volume_at_price[vah_index]
            
            val_price = (price_bins[val_index] + price_bins[val_index + 1]) / 2
            vah_price = (price_bins[vah_index] + price_bins[vah_index + 1]) / 2
            
            current_price = df['Close'].iloc[-1]
            
            return {
                'poc_price': float(poc_price),
                'val_price': float(val_price),
                'vah_price': float(vah_price),
                'current_vs_poc': 'Above' if current_price > poc_price else 'Below',
                'in_value_area': bool(val_price <= current_price <= vah_price),
                'volume_distribution': volume_at_price.tolist()
            }
            
        except Exception as e:
            logger.error(f"Volume profile calculation error: {e}")
            return {}
    
    def _analyze_microstructure(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze market microstructure patterns"""
        try:
            recent_data = df.tail(20)
            
            # 1. Bid-Ask Spread Proxy (High-Low as proxy)
            spread_proxy = (recent_data['High'] - recent_data['Low']) / recent_data['Close']
            avg_spread = spread_proxy.mean()
            
            # 2. Price Impact (Volume vs Price Change relationship)
            price_change = recent_data['Close'].pct_change()
            volume_normalized = recent_data['Volume'] / recent_data['Volume'].rolling(10).mean()
            
            # Calculate correlation between volume and price impact
            price_impact_corr = price_change.corr(volume_normalized)
            
            # 3. Market Efficiency (Price reversals after large moves)
            large_moves = np.abs(price_change) > price_change.std() * 2
            reversals = (price_change.shift(-1) * price_change < 0) & large_moves
            reversal_rate = reversals.sum() / large_moves.sum() if large_moves.sum() > 0 else 0
            
            return {
                'avg_spread_proxy': float(avg_spread),
                'price_impact_correlation': float(price_impact_corr) if not np.isnan(price_impact_corr) else 0.0,
                'reversal_rate': float(reversal_rate),
                'market_efficiency': 'High' if reversal_rate > 0.6 else 'Low'
            }
            
        except Exception as e:
            logger.error(f"Microstructure analysis error: {e}")
            return {}
    
    def _classify_order_flow(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Classify order flow as institutional vs retail"""
        try:
            recent_data = df.tail(30)
            
            # 1. Large Block Detection (Volume spikes)
            volume_mean = recent_data['Volume'].mean()
            volume_std = recent_data['Volume'].std()
            large_blocks = recent_data['Volume'] > (volume_mean + 2 * volume_std)
            
            # 2. Time-based patterns (Institutional activity often at open/close)
            # This is a proxy - we can't get exact timestamps from daily data
            gap_activity = np.abs(recent_data['Open'] - recent_data['Close'].shift(1)) / recent_data['Close'].shift(1)
            high_gap_activity = gap_activity > gap_activity.std() * 1.5
            
            # 3. Price-Volume Relationship Analysis
            price_up = recent_data['Close'] > recent_data['Close'].shift(1)
            volume_up = recent_data['Volume'] > recent_data['Volume'].shift(1)
            
            # Institutional buying: Price up + Volume up
            institutional_buying = (price_up & volume_up).sum()
            # Institutional selling: Price down + Volume up  
            institutional_selling = (~price_up & volume_up).sum()
            
            # Retail activity: Price movement without volume confirmation
            retail_activity = ((price_up & ~volume_up) | (~price_up & ~volume_up)).sum()
            
            total_days = len(recent_data)
            
            return {
                'institutional_buying_days': int(institutional_buying),
                'institutional_selling_days': int(institutional_selling),
                'retail_activity_days': int(retail_activity),
                'institutional_ratio': float((institutional_buying + institutional_selling) / total_days),
                'net_institutional_flow': 'Buying' if institutional_buying > institutional_selling else 'Selling',
                'large_block_frequency': float(large_blocks.sum() / total_days),
                'flow_classification': 'Institutional Dominated' if (institutional_buying + institutional_selling) / total_days > 0.4 else 'Retail Dominated'
            }
            
        except Exception as e:
            logger.error(f"Order flow classification error: {e}")
            return {}
    
    def _analyze_liquidity(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze market liquidity indicators"""
        try:
            recent_data = df.tail(20)
            
            # 1. Liquidity Proxy (Inverse of spread and volume)
            spread_proxy = (recent_data['High'] - recent_data['Low']) / recent_data['Close']
            volume_normalized = recent_data['Volume'] / recent_data['Volume'].mean()
            
            # Higher volume and lower spread = higher liquidity
            liquidity_score = volume_normalized / (spread_proxy + 1e-8)
            avg_liquidity = liquidity_score.mean()
            
            # 2. Market Depth Proxy (Volume at different price levels)
            price_levels = np.percentile(recent_data['Close'], [25, 50, 75])
            volume_at_levels = []
            
            for level in price_levels:
                # Find days where price was near this level
                near_level = np.abs(recent_data['Close'] - level) / level < 0.02  # Within 2%
                avg_volume_at_level = recent_data[near_level]['Volume'].mean() if near_level.any() else 0
                volume_at_levels.append(avg_volume_at_level)
            
            # 3. Liquidity Stress Indicators
            volume_volatility = recent_data['Volume'].std() / recent_data['Volume'].mean()
            price_volatility = recent_data['Close'].pct_change().std()
            
            return {
                'liquidity_score': float(avg_liquidity),
                'liquidity_rating': 'High' if avg_liquidity > 2 else 'Medium' if avg_liquidity > 1 else 'Low',
                'volume_at_25th': float(volume_at_levels[0]) if not np.isnan(volume_at_levels[0]) else 0.0,
                'volume_at_50th': float(volume_at_levels[1]) if not np.isnan(volume_at_levels[1]) else 0.0,
                'volume_at_75th': float(volume_at_levels[2]) if not np.isnan(volume_at_levels[2]) else 0.0,
                'volume_volatility': float(volume_volatility),
                'liquidity_stress': 'High' if volume_volatility > 1 else 'Low'
            }
            
        except Exception as e:
            logger.error(f"Liquidity analysis error: {e}")
            return {}
    
    def _calculate_flow_momentum(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate order flow momentum indicators"""
        try:
            recent_data = df.tail(10)
            
            # 1. Volume-Weighted Price Momentum
            vwap_momentum = (recent_data['VWAP'].iloc[-1] - recent_data['VWAP'].iloc[0]) / recent_data['VWAP'].iloc[0]
            
            # 2. Money Flow Momentum
            mfi_momentum = recent_data['MFI'].iloc[-1] - recent_data['MFI'].iloc[0]
            
            # 3. OBV Momentum
            obv_momentum = (recent_data['OBV'].iloc[-1] - recent_data['OBV'].iloc[0]) / abs(recent_data['OBV'].iloc[0] + 1e-8)
            
            # 4. A/D Line Momentum
            ad_momentum = (recent_data['AD_Line'].iloc[-1] - recent_data['AD_Line'].iloc[0]) / abs(recent_data['AD_Line'].iloc[0] + 1e-8)
            
            # 5. Overall Flow Direction
            positive_indicators = sum([
                vwap_momentum > 0,
                mfi_momentum > 0,
                obv_momentum > 0,
                ad_momentum > 0
            ])
            
            flow_direction = 'Bullish' if positive_indicators >= 3 else 'Bearish' if positive_indicators <= 1 else 'Neutral'
            
            return {
                'vwap_momentum': float(vwap_momentum),
                'mfi_momentum': float(mfi_momentum),
                'obv_momentum': float(obv_momentum),
                'ad_momentum': float(ad_momentum),
                'flow_direction': flow_direction,
                'flow_strength': float(positive_indicators / 4)
            }
            
        except Exception as e:
            logger.error(f"Flow momentum calculation error: {e}")
            return {}
    
    def get_order_flow_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get comprehensive order flow summary"""
        analysis = self.analyze_order_flow(df)
        
        if not analysis:
            return {'status': 'unavailable'}
        
        # Create summary
        summary = {
            'overall_flow': analysis.get('flow_momentum', {}).get('flow_direction', 'Neutral'),
            'institutional_activity': analysis.get('flow_classification', {}).get('flow_classification', 'Unknown'),
            'liquidity_condition': analysis.get('liquidity', {}).get('liquidity_rating', 'Medium'),
            'volume_profile_signal': 'Above POC' if analysis.get('volume_profile', {}).get('current_vs_poc') == 'Above' else 'Below POC',
            'market_efficiency': analysis.get('microstructure', {}).get('market_efficiency', 'Medium'),
            'key_levels': {
                'poc': analysis.get('volume_profile', {}).get('poc_price', 0),
                'vah': analysis.get('volume_profile', {}).get('vah_price', 0),
                'val': analysis.get('volume_profile', {}).get('val_price', 0)
            }
        }
        
        return summary