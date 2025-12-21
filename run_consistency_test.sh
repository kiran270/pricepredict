#!/bin/bash

# Stock Prediction Consistency Test Runner
# This script runs comprehensive consistency tests and generates an HTML report

echo "🎯 Stock Prediction Consistency Test Suite"
echo "=========================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if required Python packages are available
python3 -c "import requests" 2>/dev/null || {
    echo "❌ 'requests' package is required. Install with: pip install requests"
    exit 1
}

# Check if backend is running
echo "🔍 Checking if backend is running..."
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend is running"
else
    echo "❌ Backend is not running. Please start it first:"
    echo "   cd backend && source venv/bin/activate && python main.py"
    exit 1
fi

# Run the consistency tests
echo "🚀 Starting consistency tests..."
python3 test_consistency.py

# Check if HTML report was generated
if [ -f "consistency_test_report.html" ]; then
    echo ""
    echo "🎉 Test completed successfully!"
    echo "📄 Report generated: consistency_test_report.html"
    echo ""
    echo "🌐 Opening report in browser..."
    
    # Try to open the HTML file in the default browser
    if command -v open &> /dev/null; then
        # macOS
        open consistency_test_report.html
    elif command -v xdg-open &> /dev/null; then
        # Linux
        xdg-open consistency_test_report.html
    elif command -v start &> /dev/null; then
        # Windows
        start consistency_test_report.html
    else
        echo "💡 Please open consistency_test_report.html in your browser manually"
    fi
else
    echo "❌ Test failed - no report generated"
    exit 1
fi