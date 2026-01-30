# BTST Dashboard - Buy Today Sell Tomorrow

## Overview
The BTST (Buy Today Sell Tomorrow) Dashboard is a specialized tool designed to identify short-term trading opportunities using XGBoost machine learning models. It filters stocks specifically for overnight or short-term positions.

## Features

### 🚀 BTST-Specific Scoring
- **BTST Score**: Custom weighted score optimizing for short-term momentum
  - Technical Score (30%)
  - Volume Score (25%) 
  - Momentum Score (25%)
  - RSI Score (10%)
  - MACD Score (10%)

### 📊 Key Metrics
- **Technical Score**: Overall technical strength (0-100)
- **Volume Score**: Trading volume analysis (0-100)
- **Momentum Score**: Price momentum indicators (0-100)
- **Risk Level**: LOW/MEDIUM/HIGH based on volatility
- **Target Change %**: Expected price movement
- **Probability**: Confidence in prediction

### 🎯 Smart Filtering
- **Minimum Technical Score**: Default 60+ (adjustable)
- **Target Change Range**: Default 2-20% (adjustable)
- **Risk Level Filter**: Filter by LOW/MEDIUM/HIGH risk
- **Direction Filter**: Bullish stocks only (BTST focus)

### 📈 Stock Universe
- **150+ Liquid Stocks**: Nifty 50, Bank Nifty, and high-volume mid-caps
- **Real-time Analysis**: 15-minute to daily timeframes
- **Scenario Classification**: 13 different market scenarios

## How to Use

### 1. Access the Dashboard
- Navigate to Trading Dashboard → BTST tab
- Select your preferred timeframe (15m, 1h, 1d recommended for BTST)
- Click "Find BTST Stocks" to scan opportunities

### 2. Filter Opportunities
- **Risk Level**: Start with LOW risk for conservative BTST
- **Technical Score**: Keep minimum at 60+ for quality signals
- **Target Change**: Set 2-8% for realistic BTST targets
- **Search**: Look for specific stocks you're monitoring

### 3. Analyze Results
- **BTST Score 80+**: Excellent opportunities
- **BTST Score 70-79**: Good opportunities  
- **BTST Score 60-69**: Moderate opportunities
- **Target %**: Expected overnight/short-term move
- **Probability**: Model confidence in the prediction

### 4. Risk Management
- **Low Risk**: Volatility-adjusted safe picks
- **Medium Risk**: Balanced risk-reward
- **High Risk**: Higher volatility, higher potential returns

## BTST Strategy Tips

### ✅ Best Practices
1. **Focus on High Volume**: Look for Volume Score 70+
2. **Strong Momentum**: Momentum Score 60+ preferred
3. **Reasonable Targets**: 2-5% targets for overnight holds
4. **Risk Management**: Never risk more than 2% per trade
5. **Market Timing**: Avoid BTST during high volatility periods

### ⚠️ Risk Considerations
- **Gap Risk**: Stocks can gap up/down overnight
- **News Risk**: Unexpected news can affect overnight positions
- **Liquidity Risk**: Ensure sufficient volume for easy exit
- **Market Risk**: Overall market sentiment affects individual stocks

## Timeframe Recommendations

### 15 Minutes
- **Best for**: Intraday momentum continuation
- **Risk**: Higher noise, more false signals
- **Use case**: Quick scalping opportunities

### 1 Hour  
- **Best for**: Short-term trend confirmation
- **Risk**: Balanced signal quality
- **Use case**: Standard BTST analysis

### 1 Day
- **Best for**: Swing trading setups
- **Risk**: Lower noise, stronger signals
- **Use case**: Multi-day position holds

## Scenario Interpretation

### Bullish Scenarios (Good for BTST)
- **"Yet to Rally"**: High potential, oversold bounce
- **"Already Rallying"**: Momentum continuation
- **"Strong Bullish"**: High confidence uptrend
- **"Early Recovery"**: Emerging from oversold

### Neutral/Caution Scenarios
- **"Mixed Signals"**: Wait for clearer direction
- **"Consolidation"**: Range-bound, limited upside
- **"Neutral"**: No clear directional bias

## Performance Monitoring

### Track Your Results
- **Win Rate**: Aim for 60%+ success rate
- **Average Return**: Target 2-4% per successful trade
- **Risk-Adjusted Returns**: Monitor Sharpe ratio
- **Maximum Drawdown**: Keep under 10%

### Dashboard Statistics
- **BTST Stocks**: Total opportunities found
- **Avg BTST Score**: Quality of opportunities
- **Avg Target**: Expected move magnitude
- **Low Risk Count**: Conservative opportunities
- **High BTST Score**: Premium opportunities (80+)

## Technical Implementation

### Backend Integration
- Uses XGBoost machine learning models
- Real-time technical indicator calculation
- Volume and momentum analysis
- Risk assessment algorithms

### Data Sources
- Yahoo Finance API for price data
- Real-time technical indicators
- Volume analysis
- Market sentiment indicators

## Disclaimer
This tool is for educational and research purposes. Always:
- Do your own research
- Use proper risk management
- Never invest more than you can afford to lose
- Consider market conditions and news events
- Backtest strategies before live trading

---
**Happy Trading! 🚀📈**