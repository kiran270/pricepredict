#!/usr/bin/env python3
"""
Stock Prediction Consistency Test Suite
Tests multiple stocks across different intervals and generates an HTML report
"""

import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Any
import sys

# Configuration
API_BASE_URL = "http://localhost:8000"
OUTPUT_FILE = "consistency_test_report.html"

# Test stocks across different categories
TEST_STOCKS = {
    "US_TECH": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX"],
    "US_FINANCE": ["JPM", "BAC", "WFC", "GS", "MS", "C"],
    "US_HEALTHCARE": ["JNJ", "PFE", "UNH", "ABBV", "MRK"],
    "CRYPTO": ["BTC-USD", "ETH-USD", "BCH-USD", "LTC-USD", "XRP-USD", "ADA-USD", "DOT-USD", "LINK-USD", "MATIC-USD", "SOL-USD", "AVAX-USD", "ATOM-USD"],
    "DEFI_TOKENS": ["UNI-USD", "AAVE-USD", "SUSHI-USD", "CRV-USD", "COMP-USD", "MKR-USD", "YFI-USD", "SNX-USD", "1INCH-USD", "BAL-USD"],
    "ALTCOINS": ["DOGE-USD", "SHIB-USD", "TRX-USD", "VET-USD", "FIL-USD", "THETA-USD", "EOS-USD", "XTZ-USD", "ALGO-USD", "HBAR-USD"],
    "INDIAN_STOCKS": ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS", "ITC.NS"],
    "COMMODITIES": ["GLD", "SLV", "USO", "UNG"],
    "INDICES": ["SPY", "QQQ", "IWM", "DIA"]
}

INTERVALS = ["1h", "1d", "1wk"]

class ConsistencyTester:
    def __init__(self):
        self.results = []
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        self.errors = 0
        
    def test_stock_prediction(self, symbol: str, interval: str) -> Dict[str, Any]:
        """Test a single stock prediction for consistency"""
        try:
            # Make API call with cache busting
            response = requests.post(
                f"{API_BASE_URL}/predict",
                json={
                    "symbol": symbol,
                    "interval": interval,
                    "timestamp": int(time.time())
                },
                headers={
                    "Cache-Control": "no-cache, no-store, must-revalidate",
                    "Pragma": "no-cache"
                },
                timeout=30
            )
            
            if response.status_code != 200:
                return {
                    "symbol": symbol,
                    "interval": interval,
                    "status": "ERROR",
                    "error": f"HTTP {response.status_code}: {response.text}",
                    "consistent": False
                }
            
            data = response.json()
            
            # Extract key information
            direction = data.get("direction", "UNKNOWN")
            current_price = data.get("current_price", 0)
            targets = data.get("target_prices", {}).get("target_prices", {})
            
            # Check consistency
            inconsistent_targets = []
            all_consistent = True
            
            for target_type, target_data in targets.items():
                if target_type != 'technical_disagreement':
                    target_price = target_data.get('price', current_price)
                    distance_pct = target_data.get('distance_pct', 0)
                    
                    # Check for inconsistency
                    if direction == "UP" and target_price < current_price:
                        all_consistent = False
                        inconsistent_targets.append({
                            "type": target_type,
                            "price": target_price,
                            "distance": distance_pct,
                            "issue": "UP prediction but target below current price"
                        })
                    elif direction == "DOWN" and target_price > current_price:
                        all_consistent = False
                        inconsistent_targets.append({
                            "type": target_type,
                            "price": target_price,
                            "distance": distance_pct,
                            "issue": "DOWN prediction but target above current price"
                        })
            
            # Check for disagreement info
            disagreement_info = None
            if 'technical_disagreement' in targets:
                disagreement_info = targets['technical_disagreement']
            
            return {
                "symbol": symbol,
                "interval": interval,
                "status": "SUCCESS",
                "direction": direction,
                "current_price": current_price,
                "targets": {k: v for k, v in targets.items() if k != 'technical_disagreement'},
                "disagreement": disagreement_info,
                "consistent": all_consistent,
                "inconsistent_targets": inconsistent_targets,
                "confidence": data.get("confidence", 0),
                "price_change_pct": data.get("price_change_pct", 0)
            }
            
        except requests.exceptions.Timeout:
            return {
                "symbol": symbol,
                "interval": interval,
                "status": "TIMEOUT",
                "error": "Request timed out after 30 seconds",
                "consistent": False
            }
        except Exception as e:
            return {
                "symbol": symbol,
                "interval": interval,
                "status": "ERROR",
                "error": str(e),
                "consistent": False
            }
    
    def run_tests(self):
        """Run all consistency tests"""
        print("🚀 Starting Stock Prediction Consistency Test Suite")
        print(f"📊 Testing {sum(len(stocks) for stocks in TEST_STOCKS.values())} stocks across {len(INTERVALS)} intervals")
        print("=" * 80)
        
        start_time = time.time()
        
        for category, stocks in TEST_STOCKS.items():
            print(f"\n📈 Testing {category} stocks...")
            
            for symbol in stocks:
                for interval in INTERVALS:
                    print(f"  Testing {symbol} ({interval})...", end=" ")
                    
                    result = self.test_stock_prediction(symbol, interval)
                    self.results.append(result)
                    self.total_tests += 1
                    
                    if result["status"] == "SUCCESS":
                        if result["consistent"]:
                            print("✅ PASS")
                            self.passed_tests += 1
                        else:
                            print("❌ FAIL")
                            self.failed_tests += 1
                    else:
                        print(f"⚠️  ERROR ({result['status']})")
                        self.errors += 1
                    
                    # Small delay to avoid overwhelming the API
                    time.sleep(0.1)
        
        end_time = time.time()
        duration = end_time - start_time
        
        print("\n" + "=" * 80)
        print(f"🏁 Test Suite Completed in {duration:.2f} seconds")
        print(f"📊 Results: {self.passed_tests} PASS, {self.failed_tests} FAIL, {self.errors} ERROR")
        print(f"✅ Success Rate: {(self.passed_tests/self.total_tests)*100:.1f}%")
        
    def generate_html_report(self):
        """Generate comprehensive HTML report"""
        
        # Calculate statistics
        success_rate = (self.passed_tests / self.total_tests) * 100 if self.total_tests > 0 else 0
        
        # Group results by category
        results_by_category = {}
        for category, stocks in TEST_STOCKS.items():
            results_by_category[category] = [
                r for r in self.results 
                if r["symbol"] in stocks
            ]
        
        # Generate HTML
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Stock Prediction Consistency Test Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 40px rgba(0, 0, 0, 0.1);
        }}
        
        .header {{
            text-align: center;
            margin-bottom: 40px;
            padding-bottom: 20px;
            border-bottom: 3px solid #667eea;
        }}
        
        .header h1 {{
            color: #2d3748;
            font-size: 2.5rem;
            margin-bottom: 10px;
        }}
        
        .header .subtitle {{
            color: #718096;
            font-size: 1.2rem;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 40px;
        }}
        
        .stat-card {{
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
        }}
        
        .stat-card.success {{
            background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        }}
        
        .stat-card.fail {{
            background: linear-gradient(135deg, #ff416c 0%, #ff4b2b 100%);
        }}
        
        .stat-card.error {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }}
        
        .stat-number {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 5px;
        }}
        
        .stat-label {{
            font-size: 1rem;
            opacity: 0.9;
        }}
        
        .category-section {{
            margin-bottom: 40px;
        }}
        
        .category-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 25px;
            border-radius: 10px;
            margin-bottom: 20px;
            font-size: 1.3rem;
            font-weight: bold;
        }}
        
        .results-table {{
            width: 100%;
            border-collapse: collapse;
            background: white;
            border-radius: 10px;
            overflow: hidden;
            box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }}
        
        .results-table th {{
            background: #f7fafc;
            padding: 15px;
            text-align: left;
            font-weight: 600;
            color: #2d3748;
            border-bottom: 2px solid #e2e8f0;
        }}
        
        .results-table td {{
            padding: 12px 15px;
            border-bottom: 1px solid #e2e8f0;
        }}
        
        .results-table tr:hover {{
            background: #f7fafc;
        }}
        
        .status-badge {{
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
            text-transform: uppercase;
        }}
        
        .status-pass {{
            background: #c6f6d5;
            color: #22543d;
        }}
        
        .status-fail {{
            background: #fed7d7;
            color: #742a2a;
        }}
        
        .status-error {{
            background: #fbb6ce;
            color: #702459;
        }}
        
        .direction-up {{
            color: #38a169;
            font-weight: bold;
        }}
        
        .direction-down {{
            color: #e53e3e;
            font-weight: bold;
        }}
        
        .targets-list {{
            font-size: 0.9rem;
        }}
        
        .target-item {{
            margin-bottom: 2px;
        }}
        
        .target-consistent {{
            color: #38a169;
        }}
        
        .target-inconsistent {{
            color: #e53e3e;
            font-weight: bold;
        }}
        
        .disagreement-info {{
            background: #fff5b4;
            padding: 8px;
            border-radius: 5px;
            font-size: 0.85rem;
            color: #744210;
        }}
        
        .error-details {{
            background: #fed7d7;
            padding: 8px;
            border-radius: 5px;
            font-size: 0.85rem;
            color: #742a2a;
        }}
        
        .footer {{
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 2px solid #e2e8f0;
            color: #718096;
        }}
        
        .timestamp {{
            font-size: 0.9rem;
            margin-top: 10px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎯 Stock Prediction Consistency Test Report</h1>
            <div class="subtitle">Comprehensive analysis of prediction consistency across multiple stocks and intervals</div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-number">{self.total_tests}</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat-card success">
                <div class="stat-number">{self.passed_tests}</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat-card fail">
                <div class="stat-number">{self.failed_tests}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card error">
                <div class="stat-number">{self.errors}</div>
                <div class="stat-label">Errors</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{success_rate:.1f}%</div>
                <div class="stat-label">Success Rate</div>
            </div>
        </div>
"""

        # Add results by category
        for category, results in results_by_category.items():
            if not results:
                continue
                
            html_content += f"""
        <div class="category-section">
            <div class="category-header">
                📊 {category.replace('_', ' ').title()} ({len(results)} tests)
            </div>
            <table class="results-table">
                <thead>
                    <tr>
                        <th>Symbol</th>
                        <th>Interval</th>
                        <th>Status</th>
                        <th>Direction</th>
                        <th>Current Price</th>
                        <th>Target Prices</th>
                        <th>Confidence</th>
                        <th>Details</th>
                    </tr>
                </thead>
                <tbody>
"""
            
            for result in results:
                # Determine status badge
                if result["status"] == "SUCCESS":
                    status_class = "status-pass" if result["consistent"] else "status-fail"
                    status_text = "PASS" if result["consistent"] else "FAIL"
                else:
                    status_class = "status-error"
                    status_text = result["status"]
                
                # Format direction
                direction = result.get("direction", "UNKNOWN")
                direction_class = "direction-up" if direction == "UP" else "direction-down"
                
                # Format current price
                current_price = result.get("current_price", 0)
                price_str = f"${current_price:.2f}" if current_price > 0 else "N/A"
                
                # Format targets
                targets_html = ""
                if result["status"] == "SUCCESS" and "targets" in result:
                    targets_html = "<div class='targets-list'>"
                    for target_type, target_data in result["targets"].items():
                        price = target_data.get("price", 0)
                        distance = target_data.get("distance_pct", 0)
                        
                        # Check if this specific target is consistent
                        is_consistent = True
                        if direction == "UP" and price < current_price:
                            is_consistent = False
                        elif direction == "DOWN" and price > current_price:
                            is_consistent = False
                        
                        target_class = "target-consistent" if is_consistent else "target-inconsistent"
                        targets_html += f"<div class='target-item {target_class}'>{target_type}: ${price:.2f} ({distance:+.2f}%)</div>"
                    targets_html += "</div>"
                
                # Format confidence
                confidence = result.get("confidence", 0)
                confidence_str = f"{confidence:.1%}" if confidence > 0 else "N/A"
                
                # Format details
                details_html = ""
                if result["status"] != "SUCCESS":
                    details_html = f"<div class='error-details'>{result.get('error', 'Unknown error')}</div>"
                elif result.get("disagreement"):
                    disagreement = result["disagreement"]
                    ratio = disagreement.get("disagreement_ratio", 0)
                    tech_direction = disagreement.get("technical_direction", "UNKNOWN")
                    details_html = f"<div class='disagreement-info'>⚠️ {ratio:.1%} of technical indicators suggest {tech_direction}</div>"
                elif not result["consistent"]:
                    details_html = "<div class='error-details'>❌ Inconsistent target prices detected</div>"
                else:
                    details_html = "✅ All targets consistent"
                
                html_content += f"""
                    <tr>
                        <td><strong>{result['symbol']}</strong></td>
                        <td>{result['interval']}</td>
                        <td><span class="status-badge {status_class}">{status_text}</span></td>
                        <td><span class="{direction_class}">{direction}</span></td>
                        <td>{price_str}</td>
                        <td>{targets_html}</td>
                        <td>{confidence_str}</td>
                        <td>{details_html}</td>
                    </tr>
"""
            
            html_content += """
                </tbody>
            </table>
        </div>
"""
        
        # Add footer
        html_content += f"""
        <div class="footer">
            <div>🎯 Stock Prediction Consistency Test Suite</div>
            <div class="timestamp">Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
            <div class="timestamp">API Endpoint: {API_BASE_URL}</div>
        </div>
    </div>
</body>
</html>
"""
        
        # Write HTML file
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"📄 HTML report generated: {OUTPUT_FILE}")

def main():
    """Main function"""
    print("🎯 Stock Prediction Consistency Test Suite")
    print("=" * 50)
    
    # Check if API is accessible
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        if response.status_code != 200:
            print(f"❌ API health check failed: {response.status_code}")
            sys.exit(1)
        print("✅ API health check passed")
    except Exception as e:
        print(f"❌ Cannot connect to API at {API_BASE_URL}: {e}")
        print("💡 Make sure the backend is running on http://localhost:8000")
        sys.exit(1)
    
    # Run tests
    tester = ConsistencyTester()
    tester.run_tests()
    tester.generate_html_report()
    
    print(f"\n🎉 Testing complete! Open {OUTPUT_FILE} in your browser to view the results.")

if __name__ == "__main__":
    main()