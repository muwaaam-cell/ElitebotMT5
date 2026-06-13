# EliteBot MT5 - Complete Setup Guide

## ⚡ Quick Start (5 minutes)

### 1. Clone the Repository
```bash
git clone https://github.com/muwaaam-cell/ElitebotMT5.git
cd ElitebotMT5
```

### 2. Install Dependencies

**Python:**
```bash
pip install -r requirements.txt
```

**Node.js:**
```bash
cd backend
npm install
cd ..
```

### 3. Start Services

**Terminal 1 - AI Server:**
```bash
python ai_server.py
```
Should show: `Running on http://0.0.0.0:5000`

**Terminal 2 - Backend:**
```bash
cd backend
node server.js
```
Should show: `[SERVER] EliteBot Backend running on http://0.0.0.0:3000`

### 4. MetaTrader 5 Setup
1. Copy `EA/EliteBot.mq5` to `C:\Users\YourUsername\AppData\Roaming\MetaQuotes\Terminal\xxxx\MQL5\Experts\`
2. Open MetaTrader 5 → MetaEditor (F11)
3. Open `EliteBot.mq5` and press Compile (F5)
4. Drag `EliteBot` onto a EURUSD M5 chart
5. Enable:
   - ✓ Allow algorithmic trading
   - ✓ Allow WebRequest (critical!)
   - ✓ Enable the EA

### 5. Monitor Dashboard
```bash
Open dashboard/index.html in your browser
```

---

## 📊 Backtesting (MUST DO FIRST)

### Run Backtest
```bash
python backtest/backtest.py
```

### Expected Output
```
✓ PASS - Win Rate > 50%
✓ PASS - Sharpe Ratio > 1.0
✓ PASS - Max Drawdown < 20%
✓ PASS - Trades > 200
✓ PASS - Profit Factor > 1.5

✓ All checks passed! Strategy is ready for testing.
```

**If ANY check fails:**
- Review the strategy in `backtest/backtest.py`
- Adjust entry/exit criteria
- Re-run backtest
- Do NOT trade live until validation passes

---

## 🎯 Configuration

### Edit EA Parameters (EliteBot.mq5)

```mq5
// CRITICAL: Start with these values
input double RiskPercent = 1.0;      // Risk 1% per trade
input double MaxLot = 0.02;          // Max 0.02 lot
input int MaxTrades = 1;             // Only 1 position at a time
input int TradingHourStart = 10;     // Only trade 10 AM - 6 PM
input int TradingHourEnd = 18;
input int CooldownSeconds = 900;     // Minimum 15 min between trades
```

### AI Server Configuration (ai_server.py)

The AI filter uses these rules:
- **Buy if:** RSI < 40 AND EMA trending up AND ATR > 0.00005
- **Reject if:** RSI > 70 OR strong downtrend OR low volatility
- **Confidence:** Adjusted by signal strength

To adjust AI logic, edit `evaluate_signal()` function in `ai_server.py`

---

## 🛡️ Risk Management

### Daily Loss Limit
EA automatically stops trading if daily loss > 2% of balance

### Position Sizing
```
Lot Size = (Balance × RiskPercent / 100) / 1000

Example:
- Balance: $10,000
- Risk: 1%
- Lot: (10,000 × 1 / 100) / 1000 = 0.1 lot
```

### Stop Loss Calculation
```
Stop Loss = Entry - (ATR × 1.5)
```
Ensures you exit before taking excessive losses

### Take Profit
```
Take Profit = Entry + (ATR × 3.0)
```
Captures upside moves

---

## 📈 Paper Trading (Weeks 1-2)

**NEVER skip this step!**

1. In MetaTrader 5: Account → Demo Account
2. Switch to paper money
3. Run for 2+ weeks
4. Verify:
   - Trades execute correctly
   - Dashboard updates live
   - Stop losses trigger
   - Daily loss limits work
   - No unexpected crashes

**Before going live, ensure:**
- ✓ 20+ trades completed
- ✓ Win rate > 50%
- ✓ Max drawdown < 10%
- ✓ Daily P&L consistent

---

## 🚀 Going Live (Week 3+)

### CRITICAL CHECKLIST
- [ ] Backtesting validation passed
- [ ] Paper trading 2+ weeks completed
- [ ] Max lot size reduced to 0.01
- [ ] Account has buffer funds (3x potential loss)
- [ ] AI server and backend running
- [ ] Dashboard accessible
- [ ] Stop losses tested
- [ ] Daily loss limit = 2%

### First Day (LIVE - Micro Lot)
```mq5
input double RiskPercent = 0.5;      // Only 0.5% risk
input double MaxLot = 0.01;          // Micro lot only
input int MaxTrades = 1;             // Single trade
```

### First Week (LIVE - Small Lot)
```mq5
input double RiskPercent = 0.5;
input double MaxLot = 0.02;
input int MaxTrades = 1;
```

### Scaling Up (Only if > 50% Win Rate)
```mq5
input double RiskPercent = 1.0;
input double MaxLot = 0.05;          // Gradually increase
input int MaxTrades = 2;             // Add second position
```

---

## 🐛 Troubleshooting

### EA not trading
```
Check:
1. EA is enabled (green dot in MT5)
2. AI server running: curl http://127.0.0.1:5000/health
3. Backend running: curl http://127.0.0.1:3000/health
4. Allow WebRequest enabled in EA settings
5. Trading hours (10 AM - 6 PM)
```

### Dashboard shows no data
```
Check:
1. Backend running: node server.js
2. No firewall blocking port 3000
3. Browser console for errors (F12)
4. Backend logs
```

### Losses occurring
```
Diagnose:
1. Review last 10 trades in dashboard
2. Check market conditions (spread, volatility)
3. Verify stop losses are working
4. Consider running backtest on recent data
5. Pause trading and review strategy
```

### WebRequest errors
```
Ensure:
1. Internet connection stable
2. Firewall allows MT5
3. AI server not crashing
4. Backend accessible
```

---

## 📞 Support

1. Check dashboard logs
2. Review EA logs in MT5 terminal
3. Check backend console output
4. Enable debug mode in code

---

## ⚠️ FINAL WARNING

**Trading involves substantial financial risk.**

- ALWAYS backtest first
- ALWAYS paper trade first
- ALWAYS start with micro lots
- NEVER risk more than 1% per trade
- NEVER trade with money you can't afford to lose
- MONITOR DAILY

This system is provided AS-IS for educational purposes.

---

**Happy Trading! 🚀**
