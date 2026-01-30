#!/usr/bin/env python3
"""
Nifty 50 Technical Analysis Report Generator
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
        
        response = requests.post(url, json=payload, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            
            # Extract prediction data from API response
            if 'prediction' in data:
                prediction = data['prediction']
                current_price = data.get('current_price', 0)
                predicted_price = prediction.get('predicted_price', 0)
                confidence = prediction.get('confidence', 0)
                
                if current_price > 0 and predicted_price > 0:
                    change_percent = ((predicted_price - current_price) / current_price) * 100
                    return predicted_price, change_percent, confidence
                
        return None, None, None
        
    except Exception as e:
        print(f"Error getting prediction for {symbol}: {e}")
        return None, None, None
            df[f'volume_lag_{lag}'] = df['Volume'].shift(lag)
        
        # Rolling statistics
        df['close_mean_5'] = df['Close'].rolling(5).mean()
        df['close_std_5'] = df['Close'].rolling(5).std()
        df['volume_mean_5'] = df['Volume'].rolling(5).mean()
        
        return df
    except Exception as e:
        print(f"Error creating features: {e}")
        return df

def predict_next_week_price(df, symbol):
    """Predict stock price for next week using ML"""
    try:
        # Create features
        df_features = create_features(df.copy())
        
        # Define feature columns
        feature_cols = [
            'price_change', 'high_low_ratio', 'volume_change', 'rsi', 'macd',
            'sma_5', 'sma_10', 'ema_5', 'close_lag_1', 'close_lag_2', 'close_lag_3',
            'close_lag_5', 'volume_lag_1', 'volume_lag_2', 'close_mean_5', 'close_std_5',
            'volume_mean_5'
        ]
        
        # Prepare data
        df_features = df_features.dropna()
        if len(df_features) < 20:  # Need minimum data
            return None, None, None
        
        # Create target (next day's closing price)
        df_features['target'] = df_features['Close'].shift(-1)
        df_features = df_features.dropna()
        
        if len(df_features) < 10:
            return None, None, None
        
        # Split data
        X = df_features[feature_cols].values
        y = df_features['target'].values
        
        # Use last 80% for training, 20% for validation
        split_idx = int(len(X) * 0.8)
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_val_scaled = scaler.transform(X_val)
        
        # Train model
        model = RandomForestRegressor(n_estimators=100, random_state=42, max_depth=10)
        model.fit(X_train_scaled, y_train)
        
        # Predict next week (7 days)
        current_price = df['Close'].iloc[-1]
        predictions = []
        
        # Use last available features for prediction
        last_features = df_features[feature_cols].iloc[-1:].values
        last_features_scaled = scaler.transform(last_features)
        
        # Predict next 7 days
        for day in range(7):
            pred_price = model.predict(last_features_scaled)[0]
            predictions.append(pred_price)
            
            # Update features for next prediction (simplified)
            # In practice, you'd update all features based on the predicted price
            last_features_scaled[0, 0] = (pred_price - current_price) / current_price  # price_change
        
        # Calculate prediction metrics
        week_end_price = predictions[-1]
        week_change_percent = ((week_end_price - current_price) / current_price) * 100
        
        # Calculate confidence based on model performance on validation set
        val_predictions = model.predict(X_val_scaled)
        val_accuracy = 1 - np.mean(np.abs(val_predictions - y_val) / y_val)
        confidence = max(0, min(100, val_accuracy * 100))
        
        return week_end_price, week_change_percent, confidence
        
    except Exception as e:
        print(f"Error predicting for {symbol}: {e}")
        return None, None, None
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
    """Calculate overall technical score based on indicators"""
    if not indicators:
        return 0, "N/A"
    
    score = 0
    max_score = 100
    
    # RSI Score (30 points)
    rsi = indicators['rsi']
    if 30 <= rsi <= 70:
        score += 30  # Neutral zone
    elif 20 <= rsi < 30 or 70 < rsi <= 80:
        score += 20  # Caution zone
    else:
        score += 10  # Extreme zone
    
    # MACD Score (20 points)
    if indicators['macd_histogram'] > 0:
        score += 20  # Bullish
    elif indicators['macd_histogram'] > -0.5:
        score += 10  # Slightly bearish
    
    # Bollinger Bands Score (20 points)
    bb_pos = indicators['bb_position']
    if 20 <= bb_pos <= 80:
        score += 20  # Normal range
    elif 10 <= bb_pos < 20 or 80 < bb_pos <= 90:
        score += 10  # Extended
    
    # Moving Average Score (20 points)
    price = indicators['current_price']
    if price > indicators['sma_20'] and price > indicators['sma_50']:
        score += 20  # Above both MAs
    elif price > indicators['sma_20'] or price > indicators['sma_50']:
        score += 10  # Above one MA
    
    # ADX Score (10 points)
    if indicators['adx'] > 25:
        score += 10  # Strong trend
    elif indicators['adx'] > 20:
        score += 5   # Moderate trend
    
    # Determine signal
    if score >= 80:
        signal = "Strong Buy"
    elif score >= 60:
        signal = "Buy"
    elif score >= 40:
        signal = "Hold"
    elif score >= 20:
        signal = "Sell"
    else:
        signal = "Strong Sell"
    
    return score, signal

def get_stock_data(symbol):
    """Fetch stock data and calculate technical indicators"""
    try:
        # Remove .NS for display name
        stock_name = symbol.replace('.NS', '')
        
        # Fetch data for last 60 days (need more data for predictions)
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
        pred_price, pred_change, confidence = get_prediction_from_api(symbol)
        
        return {
            'symbol': stock_name,
            'name': stock_name,
            'current_price': indicators['current_price'],
            'price_change_1d': indicators['price_change_1d'],
            'price_change_5d': indicators['price_change_5d'],
            'technical_score': score,
            'signal': signal,
            'rsi': indicators['rsi'],
            'macd_histogram': indicators['macd_histogram'],
            'bb_position': indicators['bb_position'],
            'adx': indicators['adx'],
            'volume_ratio': indicators['volume_ratio'],
            'predicted_price_1w': pred_price,
            'predicted_change_1w': pred_change,
            'prediction_confidence': confidence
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
        <title>Nifty 50 Technical Analysis Report</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 1400px;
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
                padding: 12px 8px;
                text-align: left;
                border-bottom: 1px solid #e9ecef;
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
                font-size: 0.85em;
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
                    padding: 8px 4px;
                    font-size: 0.9em;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Nifty 50 Technical Analysis & 1-Week Predictions</h1>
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
                        <div class="stat-number">{avg_score:.1f}</div>
                        <div class="stat-label">Avg Score</div>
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
                            <th>1D Change (%)</th>
                            <th>5D Change (%)</th>
                            <th>1W Prediction (₹)</th>
                            <th>1W Change (%)</th>
                            <th>Confidence (%)</th>
                            <th>Technical Score</th>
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
        
        html_content += f"""
                        <tr>
                            <td>{i}</td>
                            <td class="symbol">{stock['symbol']}</td>
                            <td class="price">₹{stock['current_price']:.2f}</td>
                            <td class="{change_1d_class}">{stock['price_change_1d']:+.2f}%</td>
                            <td class="{change_5d_class}">{stock['price_change_5d']:+.2f}%</td>
                            <td class="price">₹{pred_price:.2f}</td>
                            <td class="{pred_change_class}">{pred_change:+.2f}%</td>
                            <td>{confidence:.1f}%</td>
                            <td class="score {score_class}">{stock['technical_score']}</td>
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
                <p>Data source: Yahoo Finance | ML Model: Random Forest | Indicators: RSI, MACD, Bollinger Bands, Moving Averages, ADX</p>
            </div>
        </div>
    </body>
    </html>
"""
    
    return html_content

def main():
    """Main function to generate the technical analysis report"""
    print("🚀 Starting Nifty 50 Technical Analysis...")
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
    filename = f"nifty50_technical_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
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

if __name__ == "__main__":
    main()