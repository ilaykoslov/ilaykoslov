# RAVE/USDT Signal Generator

A Python-based trading signal generator for RAVE/USDT using technical analysis indicators. Supports single and multi-timeframe analysis with weighted scoring system.

## 📊 Features

### **Version 2 (Enhanced)**
- ✅ **7 Technical Indicators**: SMA, MACD, RSI, Bollinger Bands, Stochastic, OBV, ADX
- ✅ **Weighted Scoring System**: Point-based scoring (0-13 points max)
- ✅ **Multi-Timeframe Analysis**: Analyze across 5m, 15m, 1h, 4h timeframes
- ✅ **Unified Recommendations**: Aggregate signals for final trading decision
- ✅ **Database Integration**: SQLite storage for signal history
- ✅ **Confidence Scoring**: 0-100% confidence percentage
- ✅ **Detailed Logging**: Track every step of the analysis
- ✅ **Risk Assessment**: Warnings for mixed signals and low confidence

### **Original Version**
- Basic SMA 9/21 crossover strategy
- RSI 14 momentum confirmation
- BUY/SELL/HOLD signals

## 🚀 Installation

```bash
# Clone or download this repository
cd rave-usdt-signal-generator

# Install dependencies
pip install -r requirements.txt
```

### Dependencies
- **ccxt** (≥4.0.0) - Crypto exchange API
- **pandas** (≥2.0.0) - Data manipulation
- **ta** (≥0.11.0) - Technical analysis
- **requests** (≥2.0.0) - HTTP library

## 📖 Usage

### Single Timeframe Analysis

```bash
python raveusdt_signal_generator_v2.py
```

Output:
```
======================================================================
  RAVE/USDT SIGNAL GENERATOR - 15M
======================================================================
  Time: 2024-01-15 14:30:00
  Current Price: 0.00000042 USDT
----------------------------------------------------------------------
  🟢 SIGNAL: BUY (Confidence: 75.3%)
  Score: Buy 8 | Sell 2 | Total 6
----------------------------------------------------------------------
  INDICATOR SIGNALS:
    ✓ SMA 9/21: Bullish Crossover
    ✓ MACD: Bullish Histogram Crossover
    ~ RSI: Below 50 (42.5)
    ✓ BB: Below Middle Band
    ✓ Stoch: Oversold (18.2)
    ✓ OBV: Increasing (Bullish)
    ✓ ADX: Strong Trend (28.5)
----------------------------------------------------------------------
  KEY LEVELS:
    SMA 9/21: 0.00000040 / 0.00000038
    RSI 14: 42.50
    MACD: 0.00000002 | Signal: 0.00000001
    BB: 0.00000037 - 0.00000040 - 0.00000043
    Stoch K: 18.20
    ADX: 28.50
======================================================================
```

### Multi-Timeframe Analysis

```bash
python run_multi_timeframe.py
```

Output shows:
- Individual signals for each timeframe (5m, 15m, 1h, 4h)
- Signal distribution (how many buy/sell/hold)
- Average confidence percentage
- **Unified recommendation** (final trading decision)
- Risk assessment warnings

```
================================================================================
  RAVE/USDT MULTI-TIMEFRAME ANALYSIS
  Started: 2024-01-15 14:30:00
================================================================================

[Individual timeframe signals...]

================================================================================
  UNIFIED MULTI-TIMEFRAME RECOMMENDATION
================================================================================

  📊 SIGNAL DISTRIBUTION:
     🟢 STRONG_BUY: 2 | 🟢 BUY: 1
     🟡 HOLD: 1
     🔴 SELL: 0 | 🔴 STRONG_SELL: 0

  📈 AVERAGE CONFIDENCE: 68.4%

  ⚡ UNIFIED RECOMMENDATION: BUY

  📌 TIMEFRAME BREAKDOWN:
     5m    → BUY          (72.3%)
     15m   → BUY          (75.1%)
     1h    → STRONG_BUY   (81.2%)
     4h    → HOLD         (45.8%)

  ⚠️  RISK ASSESSMENT:
     ⚠️  Mixed signals on some timeframes - proceed with caution

================================================================================
  Analysis completed at 2024-01-15 14:30:25
================================================================================
```

## 🔍 How It Works

### Signal Scoring System

Each indicator contributes points on a weighted basis:

| Indicator | Points | Decision |
|-----------|--------|----------|
| **SMA 9/21** | 2 | Crossover signals |
| **MACD** | 2 | Histogram/signal crosses |
| **RSI** | 2 | Oversold (<30) / Overbought (>70) |
| **Bollinger Bands** | 2 | Price beyond bands |
| **Stochastic** | 2 | K extreme values |
| **OBV** | 1 | Volume trend direction |
| **ADX** | 1 | Trend strength |
| **TOTAL** | **13** | Max points |

### Signal Determination

```
Total Score = Buy Points - Sell Points

STRONG_BUY   ≥ +8
BUY          ≥ +4
HOLD         -3 to +3
SELL         ≤ -4
STRONG_SELL  ≤ -8
```

### Confidence Calculation

```
Confidence = (Highest Score / Max Score) × 100%
```

## 💾 Database

Signals are automatically saved to `signals.db` (SQLite):

```sql
CREATE TABLE signals (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    timeframe TEXT,
    signal TEXT,
    confidence REAL,
    price REAL,
    indicators TEXT,  -- JSON string
    created_at TIMESTAMP
)
```

### View Signal History

```python
import sqlite3
conn = sqlite3.connect('signals.db')
cursor = conn.cursor()
cursor.execute('SELECT * FROM signals ORDER BY created_at DESC LIMIT 10')
for row in cursor.fetchall():
    print(row)
```

## 📈 Indicator Reference

### Trend Indicators
- **SMA 9/21**: Fast & slow moving average crossover
- **MACD**: Moving Average Convergence/Divergence

### Momentum Indicators
- **RSI**: Relative Strength Index (0-100 scale)
- **Stochastic**: K/D oscillator (0-100 scale)

### Volatility Indicators
- **Bollinger Bands**: Price bands with standard deviation
- **ATR**: Average True Range

### Volume Indicators
- **OBV**: On-Balance Volume (cumulative)

### Trend Strength
- **ADX**: Average Directional Index (>25 = strong trend)

## ⚠️ Disclaimer

**This is educational software. Not financial advice.**

- Past performance ≠ future results
- Test in paper trading before real money
- Use proper risk management (stop losses, position sizing)
- Market conditions change; update strategies accordingly
- Always do your own research (DYOR)

## 🔄 Versioning

- **v1.0**: Original SMA + RSI crossover strategy
- **v2.0**: Enhanced with 7 indicators + weighted scoring + multi-timeframe + database

## 📝 License

MIT License - Feel free to use and modify

## 🤝 Contributing

Feel free to suggest improvements, report bugs, or add features!

---

**Last Updated**: 2024-01-15  
**Status**: Production Ready ✅
