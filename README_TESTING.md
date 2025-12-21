# 🎯 Stock Prediction Consistency Testing Suite

This directory contains comprehensive testing tools to validate the consistency of stock predictions across multiple stocks and intervals.

## 📋 Overview

The testing suite addresses the critical issue where predictions could show:
- **UP (bullish) predictions** with target prices **below** current price
- **DOWN (bearish) predictions** with target prices **above** current price

## 🛠️ Testing Tools

### 1. `test_consistency.py` - Comprehensive Test Suite
**Full-featured testing script that:**
- Tests 40+ stocks across multiple categories (US Tech, Finance, Crypto, Indian stocks, etc.)
- Tests all intervals: 1h, 1d, 1wk
- Generates beautiful HTML report with detailed analysis
- Tracks success rates, identifies issues, and provides detailed diagnostics

**Categories Tested:**
- **US Tech**: AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META, NFLX
- **US Finance**: JPM, BAC, WFC, GS, MS, C
- **Crypto**: BTC-USD, ETH-USD, BCH-USD, LTC-USD, XRP-USD, ADA-USD, DOT-USD, LINK-USD, MATIC-USD, SOL-USD, AVAX-USD, ATOM-USD
- **DeFi Tokens**: UNI-USD, AAVE-USD, SUSHI-USD, CRV-USD, COMP-USD, MKR-USD, YFI-USD, SNX-USD, 1INCH-USD, BAL-USD
- **Altcoins**: DOGE-USD, SHIB-USD, TRX-USD, VET-USD, FIL-USD, THETA-USD, EOS-USD, XTZ-USD, ALGO-USD, HBAR-USD
- **Indian Stocks**: RELIANCE.NS, TCS.NS, INFY.NS, HDFCBANK.NS, etc.
- **Commodities**: GLD, SLV, USO, UNG
- **Indices**: SPY, QQQ, IWM, DIA

### 2. `run_consistency_test.sh` - Easy Runner Script
**Bash script that:**
- Checks prerequisites (Python, requests library, backend status)
- Runs the full test suite
- Automatically opens the HTML report in your browser
- Provides clear status messages and error handling

### 3. `quick_test.py` - Fast Demo Test
**Lightweight test for quick validation:**
- Tests 4 representative stocks (AAPL, TSLA, BCH-USD, RELIANCE.NS)
- Tests 2 intervals (1d, 1wk)
- Provides immediate console output
- Perfect for quick validation after code changes

## 🚀 How to Run Tests

### Prerequisites
1. **Backend must be running**: `cd backend && source venv/bin/activate && python main.py`
2. **Python 3 installed** with `requests` library: `pip install requests`

### Option 1: Full Test Suite (Recommended)
```bash
# Make script executable
chmod +x run_consistency_test.sh

# Run comprehensive tests
./run_consistency_test.sh
```

This will:
- Test 40+ stocks across 3 intervals (120+ total tests)
- Generate `consistency_test_report.html`
- Open the report in your browser automatically

### Option 2: Python Direct
```bash
# Run the comprehensive test suite directly
python3 test_consistency.py

# Or run the quick demo test
python3 quick_test.py
```

### Option 3: Manual API Testing
```bash
# Test a specific stock manually
curl -X POST "http://localhost:8000/predict" \
  -H "Content-Type: application/json" \
  -d '{"symbol": "AAPL", "interval": "1d"}'
```

## 📊 Understanding the Results

### HTML Report Features
The generated HTML report includes:

1. **Executive Summary**
   - Total tests run
   - Pass/Fail/Error counts
   - Overall success rate

2. **Category Breakdown**
   - Results grouped by stock category
   - Individual test results with details
   - Color-coded status indicators

3. **Detailed Analysis**
   - Direction vs target price consistency
   - Technical disagreement warnings
   - Error details for failed tests

### Status Indicators
- ✅ **PASS**: All target prices consistent with prediction direction
- ❌ **FAIL**: One or more target prices inconsistent
- ⚠️ **ERROR**: API error or timeout

### Consistency Rules
- **UP predictions**: ALL targets must be > current price
- **DOWN predictions**: ALL targets must be < current price
- **Equal prices**: Considered consistent (edge case)

## 🔧 Troubleshooting

### Common Issues

1. **"Cannot connect to API"**
   ```bash
   # Start the backend
   cd backend
   source venv/bin/activate
   python main.py
   ```

2. **"Module 'requests' not found"**
   ```bash
   pip install requests
   # or
   pip3 install requests
   ```

3. **Tests timing out**
   - Backend might be overloaded
   - Increase timeout in test scripts
   - Run smaller test batches

4. **Inconsistent results**
   - Clear API cache: `curl -X POST http://localhost:8000/clear-cache`
   - Restart backend to ensure latest code is loaded
   - Check logs for consistency warnings

### Debug Mode
Add debug logging to test scripts:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📈 Expected Results

### After the Fix
With the consistency fixes implemented, you should see:
- **Success Rate**: 95-100%
- **Failed Tests**: 0-5% (mostly due to API timeouts or data issues)
- **No consistency issues**: All UP predictions have targets above current price
- **No consistency issues**: All DOWN predictions have targets below current price

### Before the Fix
Without the consistency fixes, you would see:
- **Success Rate**: 60-80%
- **Failed Tests**: 20-40% due to inconsistent target prices
- **Common issues**: Bearish predictions with bullish targets and vice versa

## 🎯 Test Coverage

The test suite covers:
- **40+ different stocks** across various sectors and markets
- **3 time intervals** (1h, 1d, 1wk) for different trading strategies
- **Multiple market conditions** (trending, volatile, stable stocks)
- **Different asset classes** (stocks, crypto, commodities, indices)
- **Global markets** (US, Indian, crypto markets)

## 📝 Customization

### Adding New Stocks
Edit `TEST_STOCKS` in `test_consistency.py`:
```python
TEST_STOCKS = {
    "YOUR_CATEGORY": ["SYMBOL1", "SYMBOL2", "SYMBOL3"],
    # ... existing categories
}
```

### Changing Test Parameters
- **Intervals**: Modify `INTERVALS = ["1h", "1d", "1wk"]`
- **Timeout**: Adjust `timeout=30` in API calls
- **Delay**: Change `time.sleep(0.1)` between tests

### Custom Reports
The HTML report template can be customized by modifying the CSS and HTML generation in `test_consistency.py`.

## 🏆 Success Metrics

A successful test run should show:
1. **High Success Rate** (>95%)
2. **No Consistency Failures** (all targets align with direction)
3. **Fast Execution** (<5 minutes for full suite)
4. **Clear Reporting** (easy to identify any issues)

## 🔄 Continuous Testing

For ongoing validation:
1. Run tests after any prediction logic changes
2. Include in CI/CD pipeline
3. Monitor success rates over time
4. Set up alerts for consistency failures

---

**🎉 The testing suite ensures that the stock prediction system maintains logical consistency across all predictions, providing reliable trading signals to users.**