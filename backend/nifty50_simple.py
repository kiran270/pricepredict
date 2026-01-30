#!/usr/bin/env python3
"""
Nifty 50 Simple API Data Extractor
Extracts only: technicalScore, direction, current_price, conservative price & probability
"""

import requests
import json
from datetime import datetime
import warnings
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

def get_api_data(symbol):
    """Get specific fields from API"""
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
            
            # Extract only the requested fields
            technical_score = 0
            if 'trading_metrics' in data and 'technicalScore' in data['trading_metrics']:
                technical_score = data['trading_metrics']['technicalScore']
            
            direction = data.get('direction', 'UNKNOWN')
            current_price = data.get('current_price', 0)
            
            conservative_price = 0
            conservative_probability = 0
            if 'target_prices' in data and 'target_prices' in data['target_prices']:
                targets = data['target_prices']['target_prices']
                if 'conservative' in targets:
                    conservative_data = targets['conservative']
                    conservative_price = conservative_data.get('price', 0)
                    conservative_probability = conservative_data.get('probability', 0) * 100
            
            return {
                'symbol': symbol.replace('.NS', ''),
                'technical_score': technical_score,
                'direction': direction,
                'current_price': current_price,
                'conservative_price': conservative_price,
                'conservative_probability': conservative_probability
            }
        
        return None
        
    except Exception as e:
        print(f"Error for {symbol}: {e}")
        return None

def generate_simple_html(stocks_data):
    """Generate simple HTML with only requested fields"""
    
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Nifty 50 - API Data Extract</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 20px;
                background-color: #f5f5f5;
            }}
            .container {{
                max-width: 1200px;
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
                font-size: 2.2em;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 0;
            }}
            th, td {{
                padding: 12px;
                text-align: left;
                border-bottom: 1px solid #e9ecef;
            }}
            th {{
                background-color: #f8f9fa;
                font-weight: 600;
                color: #495057;
                position: sticky;
                top: 0;
            }}
            tr:hover {{
                background-color: #f8f9fa;
            }}
            .symbol {{
                font-weight: bold;
                color: #495057;
            }}
            .up {{
                color: #28a745;
                font-weight: bold;
            }}
            .down {{
                color: #dc3545;
                font-weight: bold;
            }}
            .score-high {{
                color: #28a745;
                font-weight: bold;
            }}
            .score-medium {{
                color: #ffc107;
                font-weight: bold;
            }}
            .score-low {{
                color: #dc3545;
                font-weight: bold;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Nifty 50 API Data Extract</h1>
                <p>Generated on {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</p>
                <p>Fields: Technical Score | Direction | Current Price | Conservative Target | Conservative Probability</p>
            </div>
            
            <table>
                <thead>
                    <tr>
                        <th>Symbol</th>
                        <th>Technical Score</th>
                        <th>Direction</th>
                        <th>Current Price (₹)</th>
                        <th>Conservative Price (₹)</th>
                        <th>Conservative Probability (%)</th>
                    </tr>
                </thead>
                <tbody>
"""
    
    for stock in stocks_data:
        # Determine classes
        direction_class = "up" if stock['direction'] == 'UP' else "down" if stock['direction'] == 'DOWN' else ""
        
        score = stock['technical_score']
        score_class = "score-high" if score >= 70 else "score-medium" if score >= 40 else "score-low"
        
        html_content += f"""
                    <tr>
                        <td class="symbol">{stock['symbol']}</td>
                        <td class="{score_class}">{score}</td>
                        <td class="{direction_class}">{stock['direction']}</td>
                        <td>₹{stock['current_price']:.2f}</td>
                        <td>₹{stock['conservative_price']:.2f}</td>
                        <td>{stock['conservative_probability']:.1f}%</td>
                    </tr>
"""
    
    html_content += """
                </tbody>
            </table>
        </div>
    </body>
    </html>
"""
    
    return html_content

def main():
    """Main function"""
    print("🚀 Extracting Nifty 50 API Data...")
    print("📊 Fields: Technical Score, Direction, Current Price, Conservative Price & Probability")
    
    stocks_data = []
    
    for i, symbol in enumerate(NIFTY50_SYMBOLS, 1):
        print(f"📈 Processing {symbol} ({i}/{len(NIFTY50_SYMBOLS)})...")
        
        stock_data = get_api_data(symbol)
        if stock_data:
            stocks_data.append(stock_data)
            print(f"✅ {stock_data['symbol']}: Score={stock_data['technical_score']}, Direction={stock_data['direction']}, Price=₹{stock_data['current_price']:.2f}")
        else:
            print(f"❌ Failed to get data for {symbol}")
    
    if not stocks_data:
        print("❌ No data retrieved!")
        return
    
    print(f"✅ Successfully processed {len(stocks_data)} stocks")
    
    # Generate HTML report
    html_content = generate_simple_html(stocks_data)
    
    # Save to file
    filename = f"nifty50_simple_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ Simple report generated: {filename}")
    
    # Print summary
    print(f"\n📊 Summary:")
    print(f"Total stocks: {len(stocks_data)}")
    
    # Count directions
    up_count = len([s for s in stocks_data if s['direction'] == 'UP'])
    down_count = len([s for s in stocks_data if s['direction'] == 'DOWN'])
    
    print(f"UP direction: {up_count}")
    print(f"DOWN direction: {down_count}")
    
    # Average scores
    avg_score = sum([s['technical_score'] for s in stocks_data]) / len(stocks_data)
    print(f"Average Technical Score: {avg_score:.1f}")

if __name__ == "__main__":
    main()