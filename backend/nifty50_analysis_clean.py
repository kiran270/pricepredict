#!/usr/bin/env python3
"""
Nifty 50 Technical Analysis Report Generator with API Predictions
Generates technical scores for all Nifty 50 stocks and creates an HTML report
"""

import yfinance as yf
import pandas as pd
import numpy as np
import ta
from datetime import datetime, timedelta
import warnings
import requests
import json
warnings.filterwarnings('ignore')

# Nifty 50 stock symbols (with .NS suffix for Yahoo Finance)
NIFTY50_SYMBOLS = [
    'RELIANCE.NS', 'TCS.NS', 'HDFCBANK.NS', 'INFY.NS', 'HINDUNILVR.NS',
    'ICICIBANK.NS', 'KOTAKBANK.NS', 'SBIN.NS', 'BHARTIARTL.NS', 'ASIANPAINT.NS',
    'ITC.NS', 'AXISBANK.NS', 'LT.NS', 'DMART.NS', 'SUNPHARMA.NS',
    'ULTRACEMCO.NS', 'TITAN.NS', 'NESTLEIND.NS', 'WIPRO.NS', 'MARUTI.NS',
    'NTPC.NS', 'POWERGRID.NS', 'BAJFINANCE.NS', 'HCLTECH.NS', 'ONGC.NS',
    'COALINDIA.NS', 'TATASTEEL.NS', 'GRASIM.NS', 'ADANIENT.NS', 'JSWSTEEL.NS',
    'HINDALCO.NS', 'INDUSINDBK.NS', 'BAJAJFINSV.NS', 'HEROMOTOCO.NS', 'CIPLA.NS',
    'EICHERMOT.NS', 'TECHM.NS', 'DRREDDY.NS', 'BRITANNIA.NS', 'APOLLOHOSP.NS',
    'DIVISLAB.NS', 'TATACONSUM.NS', 'UPL.NS', 'BAJAJ-AUTO.NS', 'HDFCLIFE.NS',
    'SBILIFE.NS', 'BPCL.NS', 'TATAMOTORS.NS', 'ADANIPORTS.NS', 'LTIM.NS'
]

def get_prediction_from_api(symbol):
    """Get 1-week prediction from the backend API"""
    try:
        url = "http://localhost:8000/predict"
        payload = {
            "symbol": symbol,
            "interval": "1wk",
            "timestamp": int(datetime.now().timestamp() * 1000)
        }
        
        print(f"🔮 Getting prediction for {symbol}...")
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ API Response for {symbol}: Status {response.status_code}")
            
            # Extract the specific fields you requested
            current_price = data.get('current_price', 0)
            direction = data.get('direction', 'UNKNOWN')
            
            # Extract technical score from trading_metrics
            technical_score_api = 0
            if 'trading_metrics' in data and 'technicalScore' in data['trading_metrics']:
                technical_score_api = data['trading_metrics']['technicalScore']
            
            # Extract conservative target from target_prices
            conservative_price = None
            conservative_probability = None
            if 'target_prices' in data and 'target_prices' in data['target_prices']:
                targets = data['target_prices']['target_prices']
                if 'conservative' in targets:
                    conservative_data = targets['conservative']
                    conservative_price = conservative_data.get('price', 0)
                    conservative_probability = conservative_data.get('probability', 0) * 100
            
            # Calculate conservative change percentage
            conservative_change = None
            if conservative_price and conservative_price > 0 and current_price > 0:
                conservative_change = ((conservative_price - current_price) / current_price) * 100
            
            # Also get the main predicted price for aggressive target
            predicted_price = data.get('predicted_price', 0)
            predicted_change = None
            confidence = data.get('confidence', 0) * 100 if data.get('confidence', 0) < 1 else data.get('confidence', 0)
            
            if predicted_price > 0 and current_price > 0:
                predicted_change = ((predicted_price - current_price) / current_price) * 100
            
            print(f"📊 {symbol}: Current ₹{current_price:.2f} | Direction: {direction}")
            print(f"🎯 {symbol}: API Tech Score: {technical_score_api}")
            if conservative_price:
                print(f"🛡️ {symbol}: Conservative Target ₹{conservative_price:.2f} ({conservative_change:+.2f}%) Probability: {conservative_probability:.1f}%")
            if predicted_price:
                print(f"🚀 {symbol}: Aggressive Target ₹{predicted_price:.2f} ({predicted_change:+.2f}%) Confidence: {confidence:.1f}%")
            
            return {
                'current_price': current_price,
                'direction': direction,
                'technical_score_api': technical_score_api,
                'conservative_price': conservative_price,
                'conservative_change': conservative_change,
                'conservative_probability': conservative_probability,
                'predicted_price': predicted_price,
                'predicted_change': predicted_change,
                'confidence': confidence
            }
        else:
            print(f"❌ API Error for {symbol}: Status {response.status_code}")
            
        return None
        
    except Exception as e:
        print(f"❌ Error getting prediction for {symbol}: {e}")
        return None

def calculate_technical_indicators(df):
    """Calculate various technical indicators for a stock"""
    try:
        # RSI
        rsi = ta.momentum.RSIIndicator(df['Close']).rsi().iloc[-1]
        
        # MACD
        macd = ta.trend.MACD(df['Close'])
        macd_line = macd.macd().iloc[-1]
        macd_signal = macd.macd_signal().iloc[-1]
        macd_histogram = macd.macd_diff().iloc[-1]
        
        # Bollinger Bands
        bb = ta.volatility.BollingerBands(df['Close'])
        bb_upper = bb.bollinger_hband().iloc[-1]
        bb_lower = bb.bollinger_lband().iloc[-1]
        bb_middle = bb.bollinger_mavg().iloc[-1]
        current_price = df['Close'].iloc[-1]
        bb_position = (current_price - bb_lower) / (bb_upper - bb_lower) * 100
        
        # Moving Averages
        sma_20 = ta.trend.SMAIndicator(df['Close'], window=20).sma_indicator().iloc[-1]
        sma_50 = ta.trend.SMAIndicator(df['Close'], window=50).sma_indicator().iloc[-1]
        ema_12 = ta.trend.EMAIndicator(df['Close'], window=12).ema_indicator().iloc[-1]
        ema_26 = ta.trend.EMAIndicator(df['Close'], window=26).ema_indicator().iloc[-1]
        
        # Stochastic
        stoch = ta.momentum.StochasticOscillator(df['High'], df['Low'], df['Close'])
        stoch_k = stoch.stoch().iloc[-1]
        stoch_d = stoch.stoch_signal().iloc[-1]
        
        # ADX (Trend Strength)
        adx = ta.trend.ADXIndicator(df['High'], df['Low'], df['Close']).adx().iloc[-1]
        
        # Volume indicators
        volume_sma = df['Volume'].rolling(window=20).mean().iloc[-1]
        current_volume = df['Volume'].iloc[-1]
        
        # Price change
        price_change_1d = ((current_price - df['Close'].iloc[-2]) / df['Close'].iloc[-2]) * 100
        price_change_5d = ((current_price - df['Close'].iloc[-6]) / df['Close'].iloc[-6]) * 100
        
        return {
            'current_price': current_price,
            'price_change_1d': price_change_1d,
            'price_change_5d': price_change_5d,
            'rsi': rsi,
            'macd_line': macd_line,
            'macd_signal': macd_signal,
            'macd_histogram': macd_histogram,
            'bb_position': bb_position,
            'sma_20': sma_20,
            'sma_50': sma_50,
            'ema_12': ema_12,
            'ema_26': ema_26,
            'stoch_k': stoch_k,
            'stoch_d': stoch_d,
            'adx': adx,
            'volume_ratio': current_volume / volume_sma if volume_sma > 0 else 1
        }
    except Exception as e:
        print(f"Error calculating indicators: {e}")
        return None

def calculate_technical_score(indicators):
    """Calculate comprehensive technical score based on indicators"""
    if not indicators:
        return 0, "N/A"
    
    score = 0
    max_score = 100
    
    # RSI Score (20 points)
    rsi = indicators['rsi']
    if 40 <= rsi <= 60:
        score += 20  # Optimal zone
    elif 30 <= rsi < 40 or 60 < rsi <= 70:
        score += 15  # Good zone
    elif 20 <= rsi < 30 or 70 < rsi <= 80:
        score += 10  # Caution zone
    else:
        score += 5   # Extreme zone
    
    # MACD Score (15 points)
    if indicators['macd_histogram'] > 0:
        score += 15  # Bullish
    elif indicators['macd_histogram'] > -0.5:
        score += 8   # Slightly bearish
    else:
        score += 3   # Bearish
    
    # Bollinger Bands Score (15 points)
    bb_pos = indicators['bb_position']
    if 25 <= bb_pos <= 75:
        score += 15  # Normal range
    elif 15 <= bb_pos < 25 or 75 < bb_pos <= 85:
        score += 10  # Extended
    elif 5 <= bb_pos < 15 or 85 < bb_pos <= 95:
        score += 5   # Very extended
    else:
        score += 2   # Extreme
    
    # Moving Average Score (20 points)
    price = indicators['current_price']
    ma_score = 0
    if price > indicators['sma_20']:
        ma_score += 10
    if price > indicators['sma_50']:
        ma_score += 10
    score += ma_score
    
    # ADX Score (10 points) - Trend Strength
    adx = indicators['adx']
    if adx > 40:
        score += 10  # Very strong trend
    elif adx > 25:
        score += 8   # Strong trend
    elif adx > 20:
        score += 5   # Moderate trend
    else:
        score += 2   # Weak trend
    
    # Volume Score (10 points)
    vol_ratio = indicators['volume_ratio']
    if vol_ratio > 1.5:
        score += 10  # High volume
    elif vol_ratio > 1.2:
        score += 7   # Above average
    elif vol_ratio > 0.8:
        score += 5   # Normal
    else:
        score += 2   # Low volume
    
    # EMA Alignment Score (10 points)
    ema_12 = indicators['ema_12']
    ema_26 = indicators['ema_26']
    if ema_12 > ema_26 and price > ema_12:
        score += 10  # Perfect alignment
    elif ema_12 > ema_26:
        score += 6   # Partial alignment
    elif price > ema_12:
        score += 4   # Price above short EMA
    else:
        score += 1   # Poor alignment
    
    # Normalize score to 100
    score = min(score, max_score)
    
    # Determine signal based on enhanced scoring
    if score >= 85:
        signal = "Strong Buy"
    elif score >= 70:
        signal = "Buy"
    elif score >= 50:
        signal = "Hold"
    elif score >= 30:
        signal = "Sell"
    else:
        signal = "Strong Sell"
    
    return score, signal

def get_stock_data(symbol):
    """Fetch stock data and calculate technical indicators"""
    try:
        # Remove .NS for display name
        stock_name = symbol.replace('.NS', '')
        
        # Fetch data for last 60 days (need more data for indicators)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=60)
        
        stock = yf.Ticker(symbol)
        df = stock.history(start=start_date, end=end_date)
        
        if df.empty:
            return None
        
        indicators = calculate_technical_indicators(df)
        if not indicators:
            return None
        
        score, signal = calculate_technical_score(indicators)
        
        # Get 1-week price prediction from API
        prediction_data = get_prediction_from_api(symbol)
        
        # Extract prediction values
        if prediction_data:
            current_price_api = prediction_data.get('current_price', indicators['current_price'])
            direction = prediction_data.get('direction', 'UNKNOWN')
            api_technical_score = prediction_data.get('technical_score_api', 0)
            conservative_price = prediction_data.get('conservative_price')
            conservative_change = prediction_data.get('conservative_change')
            conservative_probability = prediction_data.get('conservative_probability')
            pred_price = prediction_data.get('predicted_price')
            pred_change = prediction_data.get('predicted_change')
            confidence = prediction_data.get('confidence')
        else:
            current_price_api = indicators['current_price']
            direction = 'UNKNOWN'
            api_technical_score = 0
            conservative_price = conservative_change = conservative_probability = None
            pred_price = pred_change = confidence = None
        
        # Combine local technical score with API technical score (weighted average)
        if api_technical_score > 0:
            combined_technical_score = (score * 0.6) + (api_technical_score * 0.4)
        else:
            combined_technical_score = score
        
        return {
            'symbol': stock_name,
            'name': stock_name,
            'current_price': indicators['current_price'],
            'current_price_api': current_price_api,
            'direction': direction,
            'price_change_1d': indicators['price_change_1d'],
            'price_change_5d': indicators['price_change_5d'],
            'technical_score': round(combined_technical_score, 1),
            'api_technical_score': api_technical_score,
            'signal': signal,
            'rsi': indicators['rsi'],
            'macd_histogram': indicators['macd_histogram'],
            'bb_position': indicators['bb_position'],
            'adx': indicators['adx'],
            'volume_ratio': indicators['volume_ratio'],
            'predicted_price_1w': pred_price,
            'predicted_change_1w': pred_change,
            'prediction_confidence': confidence,
            'conservative_price_1w': conservative_price,
            'conservative_change_1w': conservative_change,
            'conservative_confidence': conservative_probability
        }
    except Exception as e:
        print(f"Error processing {symbol}: {e}")
        return None

def generate_html_report(stocks_data):
    """Generate HTML report with technical analysis"""
    
    # Sort by technical score (descending)
    stocks_data.sort(key=lambda x: x['technical_score'], reverse=True)
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Nifty 50 Technical Analysis & 1-Week Predictions</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 1600px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                overflow: hidden;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 2.5em;
                font-weight: 300;
            }}
            .header p {{
                margin: 10px 0 0 0;
                opacity: 0.9;
                font-size: 1.1em;
            }}
            .summary {{
                padding: 20px 30px;
                background: #f8f9fa;
                border-bottom: 1px solid #e9ecef;
            }}
            .summary-stats {{
                display: flex;
                justify-content: space-around;
                flex-wrap: wrap;
                gap: 20px;
            }}
            .stat-card {{
                text-align: center;
                padding: 15px;
                background: white;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                min-width: 120px;
            }}
            .stat-number {{
                font-size: 2em;
                font-weight: bold;
                color: #667eea;
            }}
            .stat-label {{
                color: #666;
                font-size: 0.9em;
                margin-top: 5px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 0;
            }}
            th, td {{
                padding: 10px 6px;
                text-align: left;
                border-bottom: 1px solid #e9ecef;
                font-size: 0.9em;
            }}
            th {{
                background-color: #f8f9fa;
                font-weight: 600;
                color: #495057;
                position: sticky;
                top: 0;
                z-index: 10;
            }}
            tr:hover {{
                background-color: #f8f9fa;
            }}
            .symbol {{
                font-weight: bold;
                color: #495057;
            }}
            .price {{
                font-weight: 600;
            }}
            .positive {{
                color: #28a745;
            }}
            .negative {{
                color: #dc3545;
            }}
            .signal {{
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 0.8em;
                font-weight: 600;
                text-align: center;
            }}
            .strong-buy {{
                background-color: #d4edda;
                color: #155724;
            }}
            .buy {{
                background-color: #d1ecf1;
                color: #0c5460;
            }}
            .hold {{
                background-color: #fff3cd;
                color: #856404;
            }}
            .sell {{
                background-color: #f8d7da;
                color: #721c24;
            }}
            .strong-sell {{
                background-color: #f5c6cb;
                color: #491217;
            }}
            .score {{
                font-weight: bold;
                font-size: 1.1em;
            }}
            .score-high {{
                color: #28a745;
            }}
            .score-medium {{
                color: #ffc107;
            }}
            .score-low {{
                color: #dc3545;
            }}
            .table-container {{
                overflow-x: auto;
                max-height: 600px;
                overflow-y: auto;
            }}
            .footer {{
                padding: 20px 30px;
                background: #f8f9fa;
                text-align: center;
                color: #666;
                font-size: 0.9em;
            }}
            @media (max-width: 768px) {{
                .container {{
                    margin: 10px;
                }}
                .header {{
                    padding: 20px;
                }}
                .header h1 {{
                    font-size: 2em;
                }}
                th, td {{
                    padding: 6px 4px;
                    font-size: 0.8em;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Nifty 50 Enhanced Technical Analysis & Conservative Predictions</h1>
                <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
            </div>
            
            <div class="summary">
                <div class="summary-stats">
"""
    
    # Calculate summary statistics
    total_stocks = len(stocks_data)
    strong_buy = len([s for s in stocks_data if s['signal'] == 'Strong Buy'])
    buy = len([s for s in stocks_data if s['signal'] == 'Buy'])
    hold = len([s for s in stocks_data if s['signal'] == 'Hold'])
    sell = len([s for s in stocks_data if s['signal'] == 'Sell'])
    strong_sell = len([s for s in stocks_data if s['signal'] == 'Strong Sell'])
    
    avg_score = sum([s['technical_score'] for s in stocks_data]) / total_stocks if total_stocks > 0 else 0
    
    # Calculate prediction stats
    positive_predictions = len([s for s in stocks_data if s.get('predicted_change_1w') is not None and s.get('predicted_change_1w', 0) > 0])
    positive_conservative = len([s for s in stocks_data if s.get('conservative_change_1w') is not None and s.get('conservative_change_1w', 0) > 0])
    
    # Calculate average technical scores
    avg_tech_score = sum([s['technical_score'] for s in stocks_data]) / total_stocks if total_stocks > 0 else 0
    avg_api_score = sum([s.get('api_technical_score', 0) for s in stocks_data if s.get('api_technical_score', 0) > 0])
    api_score_count = len([s for s in stocks_data if s.get('api_technical_score', 0) > 0])
    avg_api_score = avg_api_score / api_score_count if api_score_count > 0 else 0
    
    html_content += f"""
                    <div class="stat-card">
                        <div class="stat-number">{total_stocks}</div>
                        <div class="stat-label">Total Stocks</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{strong_buy + buy}</div>
                        <div class="stat-label">Buy Signals</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{hold}</div>
                        <div class="stat-label">Hold Signals</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{sell + strong_sell}</div>
                        <div class="stat-label">Sell Signals</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{positive_conservative}</div>
                        <div class="stat-label">Conservative Bullish</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{positive_predictions}</div>
                        <div class="stat-label">Aggressive Bullish</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{avg_tech_score:.1f}</div>
                        <div class="stat-label">Avg Tech Score</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{avg_api_score:.1f}</div>
                        <div class="stat-label">Avg API Score</div>
                    </div>
                </div>
            </div>
            
            <div class="table-container">
                <table>
                    <thead>
                        <tr>
                            <th>Rank</th>
                            <th>Symbol</th>
                            <th>Price (₹)</th>
                            <th>Direction</th>
                            <th>1D Change (%)</th>
                            <th>5D Change (%)</th>
                            <th>Conservative Target (₹)</th>
                            <th>Conservative Change (%)</th>
                            <th>Conservative Probability (%)</th>
                            <th>Aggressive Target (₹)</th>
                            <th>Aggressive Change (%)</th>
                            <th>Prediction Confidence (%)</th>
                            <th>Technical Score</th>
                            <th>API Tech Score</th>
                            <th>Signal</th>
                            <th>RSI</th>
                            <th>MACD</th>
                            <th>BB Position</th>
                            <th>ADX</th>
                            <th>Volume Ratio</th>
                        </tr>
                    </thead>
                    <tbody>
"""
    
    # Add table rows
    for i, stock in enumerate(stocks_data, 1):
        # Determine score class
        score_class = "score-high" if stock['technical_score'] >= 70 else "score-medium" if stock['technical_score'] >= 40 else "score-low"
        
        # Determine signal class
        signal_class = stock['signal'].lower().replace(' ', '-')
        
        # Format price changes
        change_1d_class = "positive" if stock['price_change_1d'] >= 0 else "negative"
        change_5d_class = "positive" if stock['price_change_5d'] >= 0 else "negative"
        
        # Format predictions
        pred_price = stock['predicted_price_1w'] if stock['predicted_price_1w'] else 0
        pred_change = stock['predicted_change_1w'] if stock['predicted_change_1w'] else 0
        confidence = stock['prediction_confidence'] if stock['prediction_confidence'] else 0
        pred_change_class = "positive" if pred_change >= 0 else "negative"
        
        # Format conservative predictions
        cons_price = stock['conservative_price_1w'] if stock['conservative_price_1w'] else 0
        cons_change = stock['conservative_change_1w'] if stock['conservative_change_1w'] else 0
        cons_confidence = stock['conservative_confidence'] if stock['conservative_confidence'] else 0
        cons_change_class = "positive" if cons_change >= 0 else "negative"
        
        # Direction and API technical score
        direction = stock.get('direction', 'UNKNOWN')
        direction_class = "positive" if direction == 'UP' else "negative" if direction == 'DOWN' else ""
        api_tech_score = stock.get('api_technical_score', 0)
        
        html_content += f"""
                        <tr>
                            <td>{i}</td>
                            <td class="symbol">{stock['symbol']}</td>
                            <td class="price">₹{stock['current_price']:.2f}</td>
                            <td class="{direction_class}"><strong>{direction}</strong></td>
                            <td class="{change_1d_class}">{stock['price_change_1d']:+.2f}%</td>
                            <td class="{change_5d_class}">{stock['price_change_5d']:+.2f}%</td>
                            <td class="price">₹{cons_price:.2f}</td>
                            <td class="{cons_change_class}">{cons_change:+.2f}%</td>
                            <td>{cons_confidence:.1f}%</td>
                            <td class="price">₹{pred_price:.2f}</td>
                            <td class="{pred_change_class}">{pred_change:+.2f}%</td>
                            <td>{confidence:.1f}%</td>
                            <td class="score {score_class}">{stock['technical_score']:.1f}</td>
                            <td><strong>{api_tech_score}</strong></td>
                            <td><span class="signal {signal_class}">{stock['signal']}</span></td>
                            <td>{stock['rsi']:.1f}</td>
                            <td>{stock['macd_histogram']:+.3f}</td>
                            <td>{stock['bb_position']:.1f}%</td>
                            <td>{stock['adx']:.1f}</td>
                            <td>{stock['volume_ratio']:.2f}x</td>
                        </tr>
"""
    
    html_content += """
                    </tbody>
                </table>
            </div>
            
            <div class="footer">
                <p><strong>Disclaimer:</strong> This technical analysis and price predictions are for educational purposes only. 
                Please consult with a financial advisor before making investment decisions.</p>
                <p>Data source: Yahoo Finance | ML Predictions: Backend API | Indicators: RSI, MACD, Bollinger Bands, Moving Averages, ADX</p>
            </div>
        </div>
    </body>
    </html>
"""
    
    return html_content

def main():
    """Main function to generate the technical analysis report"""
    print("🚀 Starting Nifty 50 Technical Analysis with API Predictions...")
    print(f"📊 Analyzing {len(NIFTY50_SYMBOLS)} stocks...")
    
    stocks_data = []
    
    for i, symbol in enumerate(NIFTY50_SYMBOLS, 1):
        print(f"📈 Processing {symbol} ({i}/{len(NIFTY50_SYMBOLS)})...")
        
        stock_data = get_stock_data(symbol)
        if stock_data:
            stocks_data.append(stock_data)
        else:
            print(f"❌ Failed to process {symbol}")
    
    if not stocks_data:
        print("❌ No stock data could be retrieved!")
        return
    
    print(f"✅ Successfully processed {len(stocks_data)} stocks")
    print("🔧 Generating HTML report...")
    
    # Generate HTML report
    html_content = generate_html_report(stocks_data)
    
    # Save to file
    filename = f"nifty50_predictions_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Report generated successfully: {filename}")
    print(f"🌐 Open the file in your browser to view the results!")
    
    # Print summary
    print("\n📊 Summary:")
    print(f"Total stocks analyzed: {len(stocks_data)}")
    
    signals = {}
    for stock in stocks_data:
        signal = stock['signal']
        signals[signal] = signals.get(signal, 0) + 1
    
    for signal, count in signals.items():
        print(f"{signal}: {count} stocks")
    
    # Print prediction summary
    positive_preds = len([s for s in stocks_data if s.get('predicted_change_1w') is not None and s.get('predicted_change_1w', 0) > 0])
    total_with_predictions = len([s for s in stocks_data if s.get('predicted_change_1w') is not None])
    print(f"\n🔮 Predictions:")
    print(f"Stocks with predictions: {total_with_predictions} out of {len(stocks_data)}")
    print(f"Positive predictions: {positive_preds} stocks")
    print(f"Negative predictions: {total_with_predictions - positive_preds} stocks")

if __name__ == "__main__":
    main()