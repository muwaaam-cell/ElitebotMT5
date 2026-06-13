const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');

const app = express();

// Middleware
app.use(cors());
app.use(bodyParser.json());

// In-memory storage (replace with database for production)
let trades = [];
let stats = {
  totalTrades: 0,
  winTrades: 0,
  lossTrades: 0,
  totalProfit: 0,
  dailyProfit: 0
};

// ===== ROUTES =====

// Post a new trade
app.post('/trade', (req, res) => {
  try {
    const trade = {
      ...req.body,
      id: Date.now(),
      timestamp: new Date().toISOString()
    };
    
    trades.push(trade);
    
    // Update stats
    stats.totalTrades++;
    if (trade.profit > 0) {
      stats.winTrades++;
      stats.totalProfit += trade.profit;
      stats.dailyProfit += trade.profit;
    } else {
      stats.lossTrades++;
      stats.totalProfit += trade.profit;
      stats.dailyProfit += trade.profit;
    }
    
    console.log(`[TRADE] ${trade.action} ${trade.lot} ${trade.symbol} @ ${trade.entry}`);
    
    res.json({ success: true, id: trade.id });
  } catch (error) {
    console.error('Error posting trade:', error);
    res.status(500).json({ success: false, error: error.message });
  }
});

// Get all trades
app.get('/trades', (req, res) => {
  try {
    res.json(trades);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get trading dashboard data
app.get('/dashboard', (req, res) => {
  try {
    const recentTrades = trades.slice(-10); // Last 10 trades
    
    res.json({
      stats: stats,
      recentTrades: recentTrades,
      openPositions: trades.filter(t => t.status === 'open').length
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Get statistics
app.get('/stats', (req, res) => {
  try {
    const winRate = stats.totalTrades > 0 
      ? ((stats.winTrades / stats.totalTrades) * 100).toFixed(2)
      : 0;
    
    res.json({
      ...stats,
      winRate: winRate,
      timestamp: new Date().toISOString()
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
});

// Health check
app.get('/health', (req, res) => {
  res.json({ status: 'ok', timestamp: new Date().toISOString() });
});

// Root endpoint
app.get('/', (req, res) => {
  res.json({
    name: 'EliteBot Backend',
    version: '1.0.0',
    endpoints: {
      trades: '/trades',
      dashboard: '/dashboard',
      stats: '/stats',
      health: '/health'
    }
  });
});

// Error handling
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: 'Internal server error' });
});

// Start server
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`[SERVER] EliteBot Backend running on http://0.0.0.0:${PORT}`);
});
