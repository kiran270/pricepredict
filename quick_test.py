#!/usr/bin/env python3
"""
Quick consistency test to demonstrate the testing framework
"""

import requests
import json
import time
from datetime import datetime

# Test a smaller set of stocks for demonstration
TEST_STOCKS = {
    "DEMO_STOCKS": ["AAPL", "TSLA", "BCH-USD", "RELIANCE.NS", "SOL-USD", "DOGE-USD"]
}
INTERVALS = ["1d", "1wk"]
API_BASE_URL = "http://localhost:8000"

def test_stock(symbol, interval):
    """Test a single stock for consistency"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/predict",
            json={"symbol": symbol, "interval": interval},
            timeout=15
        )
        
        if response.status_code != 200:
            return {"status": "ERROR", "error": f"HTTP {response.status_code}"}
        
        data = response.json()
        direction = data.get("direction", "UNKNOWN")
        current_price = data.get("current_price", 0)
        targets = data.get("target_prices", {}).get("target_prices", {})
        
        # Check consistency
        consistent = True
        issues = []
        
        for target_type, target_data in targets.items():
            if target_type != 'technical_disagreement':
                target_price = target_data.get('price', current_price)
                
                if direction == "UP" and target_price < current_price:
                    consistent = False
                    issues.append(f"{target_type}: ${target_price:.2f} (UP but below current)")
                elif direction == "DOWN" and target_price > current_price:
                    consistent = False
                    issues.append(f"{target_type}: ${target_price:.2f} (DOWN but above current)")
        
        return {
            "status": "SUCCESS",
            "direction": direction,
            "current_price": current_price,
            "consistent": consistent,
            "issues": issues,
            "targets": targets
        }
        
    except Exception as e:
        return {"status": "ERROR", "error": str(e)}

def main():
    print("🧪 Quick Consistency Test")
    print("=" * 40)
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    
    for category, stocks in TEST_STOCKS.items():
        print(f"\n📊 Testing {category}:")
        
        for symbol in stocks:
            for interval in INTERVALS:
                print(f"  {symbol} ({interval})...", end=" ")
                
                result = test_stock(symbol, interval)
                total_tests += 1
                
                if result["status"] == "SUCCESS":
                    if result["consistent"]:
                        print("✅ PASS")
                        passed_tests += 1
                    else:
                        print("❌ FAIL")
                        failed_tests += 1
                        for issue in result["issues"]:
                            print(f"    - {issue}")
                else:
                    print(f"⚠️ ERROR: {result['error']}")
                    failed_tests += 1
                
                time.sleep(0.2)  # Small delay
    
    print("\n" + "=" * 40)
    print(f"📊 Results: {passed_tests}/{total_tests} tests passed")
    print(f"✅ Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if failed_tests == 0:
        print("🎉 All tests passed! The consistency fix is working perfectly.")
    else:
        print(f"⚠️ {failed_tests} tests failed. There may still be some consistency issues.")

if __name__ == "__main__":
    main()