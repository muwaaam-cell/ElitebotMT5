# EliteBot MT5 - Algorithmic Trading System

A complete trading bot system for MetaTrader 5 with AI signal filtering, backtesting framework, and safety controls.

## 🎯 Features

- **MT5 Expert Advisor** (EliteBot.mq5) - Automated trading on 5-minute charts
- **AI Signal Filter** (ai_server.py) - Python Flask server for trade approval
- **Backend Dashboard** (server.js) - Node.js backend for trade logging
- **Web Dashboard** (index.html) - Real-time trade monitoring
- **Backtesting Framework** (backtest.py) - Validate strategy on historical data
- **Risk Management** - Position sizing, daily loss limits, drawdown controls

## 📋 Requirements

### MetaTrader 5
- MT5 Terminal
- Expert Advisor installed in `MQL5/Experts/`

### Python Dependencies
```bash
pip install -r requirements.txt
```

### Node.js Dependencies
```bash
cd backend
npm install
```

## 🚀 Setup Instructions

### 1. Start the AI Server
```bash
python ai_server.py
```
Runs on `http://127.0.0.1:5000`

### 2. Start the Backend
```bash
cd backend
node server.js
```
Runs on `http://127.0.0.1:3000`

### 3. Load EA in MetaTrader 5
- Copy `EliteBot.mq5` to `MQL5/Experts/`
- Compile in MetaEditor
- Drag onto chart (5-minute timeframe)
- Enable "Allow WebRequest" in EA settings

### 4. Monitor Dashboard
Open `dashboard/index.html` in browser

## 🧪 Backtesting (BEFORE LIVE TRADING)

```bash
python backtest.py --symbol EURUSD --start 2024-01-01 --end 2024-12-31
```

**Required:** Backtest must show:
- Win rate > 50%
- Sharpe ratio > 1.0
- Max drawdown < 20%
- At least 200+ trades

## ⚙️ Configuration

Edit parameters in `EliteBot.mq5`:
```mq5
input double RiskPercent = 1.0;      // Risk per trade (%)
input double MaxLot = 0.02;          // Max lot size
input int MaxTrades = 1;             // Max open positions (START WITH 1!)
input string AI_URL = "http://127.0.0.1:5000/predict";
```

## ⚠️ CRITICAL - READ BEFORE TRADING

### Paper Trading First
1. ✅ Backtest with `backtest.py`
2. ✅ Paper trade for 2+ weeks
3. ✅ Verify all systems working
4. ✅ Only THEN go live with 0.01 lot size

### Risk Management Rules
- Never risk > 1% per trade
- Stop if daily loss > 2%
- Start with MaxTrades=1 (not 2)
- Monitor AI_URL connection daily

### Daily Checklist
- [ ] AI server running
- [ ] Backend server running
- [ ] Dashboard showing live trades
- [ ] Stop losses at correct levels
- [ ] No trades during high-impact news

## 📊 Performance Metrics

Dashboard shows:
- Total trades
- Win/loss ratio
- Current profit/loss
- Open positions
- Daily P&L

## 🐛 Troubleshooting

### EA not trading
1. Check EA is enabled (green dot)
2. Verify AI server is running: `curl http://127.0.0.1:5000/predict`
3. Check EA logs in MT5 terminal

### Dashboard shows no data
1. Verify backend is running on port 3000
2. Check browser console for errors
3. Verify EA is posting trades

### Losses occurring
1. Review recent backtest results
2. Check market conditions (volatility, spread)
3. Verify stop losses are working

## 📈 Performance History

*To be filled after backtesting validation*

## 📝 License

MIT License - Use at your own risk

## ⚡ Disclaimer

**Trading involves substantial risk.** Past performance does not guarantee future results. This system is provided as-is. Always:
- Backtest thoroughly
- Paper trade first
- Start with micro lots
- Use proper risk management
- Never trade with money you can't afford to lose
