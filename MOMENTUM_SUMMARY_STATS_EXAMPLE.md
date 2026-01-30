# Momentum Summary Statistics - Visual Examples

## Overview
Each dashboard now displays momentum summary statistics at the bottom, showing how many stocks are moving towards vs away from their predicted targets.

---

## Dashboard Examples

### 1. Nifty50Dashboard
```
┌─────────────────────────────────────────────────────────────────────┐
│                        Summary Statistics                            │
├──────────┬──────────┬──────────┬──────────────┬─────────────────────┤
│ Bullish  │ Avg Score│High Score│  ✓ Towards   │     ✗ Away          │
│    32    │   68.5   │    18    │      24      │        8            │
├──────────┴──────────┴──────────┴──────────────┴─────────────────────┤
│  Green   │   Blue   │  Purple  │    Green     │       Red           │
└─────────────────────────────────────────────────────────────────────┘
```

### 2. BankNiftyDashboard
```
┌─────────────────────────────────────────────────────────────────────┐
│                        Summary Statistics                            │
├──────────┬──────────┬──────────┬──────────────┬─────────────────────┤
│Bullish   │ Avg Score│High Score│  ✓ Towards   │     ✗ Away          │
│  Banks   │          │          │              │                     │
│    8     │   72.3   │    5     │      6       │        2            │
├──────────┴──────────┴──────────┴──────────────┴─────────────────────┤
│  Green   │   Blue   │  Purple  │    Green     │       Red           │
└─────────────────────────────────────────────────────────────────────┘
```

### 3. Nifty500Dashboard
```
┌─────────────────────────────────────────────────────────────────────┐
│                        Summary Statistics                            │
├──────────┬──────────┬──────────┬──────────────┬─────────────────────┤
│ Bullish  │ Avg Score│High Score│  ✓ Towards   │     ✗ Away          │
│   287    │   65.2   │   142    │     198      │       89            │
├──────────┴──────────┴──────────┴──────────────┴─────────────────────┤
│  Green   │   Blue   │  Purple  │    Green     │       Red           │
└─────────────────────────────────────────────────────────────────────┘
```

### 4. PennyStocksDashboard
```
┌──────────────────────────────────────────────────────────────────────────────┐
│                          Summary Statistics                                   │
├──────────┬──────────┬──────────┬──────────┬──────────────┬──────────────────┤
│ Bullish  │ Avg Score│High Score│Avg Price │  ✓ Towards   │     ✗ Away       │
│    45    │   58.7   │    12    │  ₹23.45  │      28      │       17         │
├──────────┴──────────┴──────────┴──────────┴──────────────┴──────────────────┤
│  Green   │   Blue   │  Purple  │   Pink   │    Green     │       Red        │
└──────────────────────────────────────────────────────────────────────────────┘
```

### 5. BTSTDashboard
```
┌─────────────────────────────────────────────────────────────────────────────────────┐
│                              Summary Statistics                                      │
├──────────┬─────────┬──────────┬─────────┬──────────┬──────────────┬────────────────┤
│  BTST    │Avg BTST │Avg Target│Low Risk │High Score│  ✓ Towards   │    ✗ Away      │
│  Stocks  │         │          │         │          │              │                │
│    23    │  76.8   │  +4.23%  │   12    │    8     │      18      │       5        │
├──────────┴─────────┴──────────┴─────────┴──────────┴──────────────┴────────────────┤
│  Purple  │  Green  │   Blue   │ Yellow  │ Emerald  │    Green     │      Red       │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

### 6. FundamentalsDashboard
```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          Summary Statistics                                      │
├──────────────┬──────────────┬──────────────┬──────────────────────────────────┤
│   Quality    │  Avg Fund    │  Avg Target  │     A Grade                      │
│   Stocks     │    Score     │              │                                  │
│      34      │     82.5     │   +12.34%    │        18                        │
├──────────────┴──────────────┴──────────────┴──────────────────────────────────┤
│   Emerald    │    Green     │     Blue     │       Yellow                     │
└──────────────┴──────────────┴──────────────┴──────────────────────────────────┘
├──────────────┬──────────────┬──────────────┬──────────────────────────────────┤
│  Large Cap   │   Premium    │  ✓ Towards   │      ✗ Away                      │
│      22      │      15      │      26      │         8                        │
├──────────────┴──────────────┴──────────────┴──────────────────────────────────┤
│   Purple     │     Cyan     │    Green     │        Red                       │
└──────────────────────────────────────────────────────────────────────────────────┘
```

---

## Key Metrics Explained

### ✓ Towards (Green)
- **What it shows**: Number of stocks moving in their predicted direction
- **Interpretation**: 
  - High number = Predictions are accurate, market following analysis
  - Good for confidence in current positions
  - Indicates favorable market conditions for the strategy

### ✗ Away (Red)
- **What it shows**: Number of stocks moving against their predicted direction
- **Interpretation**:
  - High number = Market not following predictions, potential reversal
  - Warning sign to review positions
  - May indicate changing market conditions or need to reassess

### Momentum Ratio
Calculate the momentum success rate:
```
Success Rate = (Towards / (Towards + Away)) × 100%

Example: 24 Towards, 8 Away
Success Rate = (24 / 32) × 100% = 75%
```

---

## Usage Tips

1. **Quick Health Check**: Glance at Towards vs Away to gauge prediction accuracy
2. **Entry Timing**: Higher "Towards" count suggests good entry timing
3. **Exit Signals**: Increasing "Away" count may signal time to review positions
4. **Strategy Validation**: Track these metrics over time to validate your trading strategy
5. **Market Sentiment**: Sudden shifts in momentum can indicate market sentiment changes

---

## Color Coding

- **Green**: Positive indicators (Bullish, Towards Target)
- **Red**: Warning indicators (Away from Target)
- **Blue**: Neutral metrics (Average scores)
- **Purple**: Count metrics (High scores, Quality stocks)
- **Yellow**: Special categories (Low risk, A grade)
- **Emerald/Cyan**: Premium indicators (High BTST, Premium quality)
- **Pink**: Price-related metrics (Average price)

---

**Note**: These statistics update in real-time as you filter and sort the data, always reflecting the currently displayed stocks.
