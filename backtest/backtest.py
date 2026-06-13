#!/usr/bin/env python3
"""
Backtesting Framework for EliteBot
Tests strategy performance on historical OHLC data
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import sys

class EliteBotBacktester:
    def __init__(self, symbol='EURUSD', initial_balance=10000):
        self.symbol = symbol
        self.initial_balance = initial_balance
        self.balance = initial_balance
        self.trades = []
        self.equity_curve = []
        self.current_position = None
        
    def calculate_indicators(self, df):
        """
        Calculate technical indicators: RSI, EMA, ATR
        """
        # RSI (7 period)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=7).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=7).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # EMA (9 and 21 period)
        df['ema_9'] = df['close'].ewm(span=9).mean()
        df['ema_21'] = df['close'].ewm(span=21).mean()
        df['ema_diff'] = df['ema_9'] - df['ema_21']
        
        # ATR (14 period)
        df['high_low'] = df['high'] - df['low']
        df['high_close'] = abs(df['high'] - df['close'].shift())
        df['low_close'] = abs(df['low'] - df['close'].shift())
        df['tr'] = df[['high_low', 'high_close', 'low_close']].max(axis=1)
        df['atr'] = df['tr'].rolling(window=14).mean()
        
        return df
    
    def generate_signal(self, row):
        """
        Generate trading signal based on indicators
        Returns: 'BUY', 'SELL', or 'HOLD'
        """
        if pd.isna(row['rsi']) or pd.isna(row['ema_diff']) or pd.isna(row['atr']):
            return 'HOLD'
        
        # Entry conditions
        if (row['rsi'] < 40 and 
            row['ema_diff'] > 0 and 
            row['atr'] > 0.00005 and
            row['close'] > row['open']):  # Green candle
            return 'BUY'
        
        return 'HOLD'
    
    def backtest(self, df):
        """
        Run backtest on historical data
        """
        df = self.calculate_indicators(df)
        
        risk_percent = 1.0
        max_lot = 0.02
        
        for i in range(len(df)):
            row = df.iloc[i]
            
            # Generate signal
            signal = self.generate_signal(row)
            
            # If in position, check for exit
            if self.current_position:
                entry_price = self.current_position['entry']
                current_price = row['close']
                stop_loss = self.current_position['stop_loss']
                take_profit = self.current_position['take_profit']
                
                # Check exit conditions
                if current_price <= stop_loss:
                    # Stop loss hit
                    loss = self.current_position['lot'] * 1000 * (entry_price - current_price)
                    self.balance -= loss
                    
                    self.trades.append({
                        'entry_time': self.current_position['time'],
                        'exit_time': row['time'],
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'lot': self.current_position['lot'],
                        'pnl': -loss,
                        'reason': 'Stop Loss'
                    })
                    
                    self.current_position = None
                
                elif current_price >= take_profit:
                    # Take profit hit
                    profit = self.current_position['lot'] * 1000 * (current_price - entry_price)
                    self.balance += profit
                    
                    self.trades.append({
                        'entry_time': self.current_position['time'],
                        'exit_time': row['time'],
                        'entry_price': entry_price,
                        'exit_price': current_price,
                        'lot': self.current_position['lot'],
                        'pnl': profit,
                        'reason': 'Take Profit'
                    })
                    
                    self.current_position = None
            
            # If no position, check for entry
            if not self.current_position and signal == 'BUY':
                lot = (self.balance * risk_percent / 100.0) / 1000.0
                if lot < 0.01:
                    lot = 0.01
                if lot > max_lot:
                    lot = max_lot
                
                # Set stops based on ATR
                stop_loss = row['close'] - (row['atr'] * 1.5)
                take_profit = row['close'] + (row['atr'] * 3.0)
                
                self.current_position = {
                    'time': row['time'],
                    'entry': row['close'],
                    'lot': lot,
                    'stop_loss': stop_loss,
                    'take_profit': take_profit
                }
            
            # Record equity
            self.equity_curve.append(self.balance)
        
        return self.calculate_metrics()
    
    def calculate_metrics(self):
        """
        Calculate performance metrics
        """
        if len(self.trades) == 0:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'max_drawdown': 0,
                'sharpe_ratio': 0,
                'profit_factor': 0
            }
        
        df_trades = pd.DataFrame(self.trades)
        
        winning_trades = len(df_trades[df_trades['pnl'] > 0])
        losing_trades = len(df_trades[df_trades['pnl'] < 0])
        
        total_pnl = df_trades['pnl'].sum()
        gross_profit = df_trades[df_trades['pnl'] > 0]['pnl'].sum()
        gross_loss = abs(df_trades[df_trades['pnl'] < 0]['pnl'].sum())
        
        # Calculate drawdown
        equity_array = np.array(self.equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        drawdown = (running_max - equity_array) / running_max
        max_drawdown = np.max(drawdown) * 100 if len(drawdown) > 0 else 0
        
        # Sharpe ratio (simplified)
        returns = np.diff(self.equity_curve) / np.array(self.equity_curve[:-1])
        sharpe = np.mean(returns) / np.std(returns) * np.sqrt(252) if np.std(returns) > 0 else 0
        
        metrics = {
            'total_trades': len(self.trades),
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': (winning_trades / len(self.trades)) * 100,
            'total_pnl': total_pnl,
            'initial_balance': self.initial_balance,
            'final_balance': self.balance,
            'roi': ((self.balance - self.initial_balance) / self.initial_balance) * 100,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe,
            'profit_factor': gross_profit / gross_loss if gross_loss > 0 else 0
        }
        
        return metrics


def generate_sample_data(days=90):
    """
    Generate sample OHLC data for testing
    """
    dates = pd.date_range(end=datetime.now(), periods=days*288, freq='5min')
    
    # Simulate price movement
    np.random.seed(42)
    returns = np.random.normal(0.0001, 0.002, len(dates))
    close = 1.1 * np.exp(np.cumsum(returns))
    
    df = pd.DataFrame({
        'time': dates,
        'open': close * (1 + np.random.uniform(-0.001, 0.001, len(dates))),
        'high': close * (1 + abs(np.random.normal(0, 0.002, len(dates)))),
        'low': close * (1 - abs(np.random.normal(0, 0.002, len(dates)))),
        'close': close
    })
    
    return df


if __name__ == "__main__":
    print("\n" + "="*60)
    print("EliteBot Backtester")
    print("="*60 + "\n")
    
    # Generate sample data
    print("[1] Generating sample data...")
    df = generate_sample_data(days=90)
    print(f"    Generated {len(df)} candles")
    
    # Run backtest
    print("\n[2] Running backtest...")
    backtester = EliteBotBacktester(symbol='EURUSD', initial_balance=10000)
    metrics = backtester.backtest(df)
    
    # Print results
    print("\n[3] Results:")
    print("-" * 60)
    print(f"Total Trades:        {metrics['total_trades']}")
    print(f"Winning Trades:      {metrics['winning_trades']}")
    print(f"Losing Trades:       {metrics['losing_trades']}")
    print(f"Win Rate:            {metrics['win_rate']:.2f}%")
    print(f"\nInitial Balance:     ${metrics['initial_balance']:.2f}")
    print(f"Final Balance:       ${metrics['final_balance']:.2f}")
    print(f"Total P&L:           ${metrics['total_pnl']:.2f}")
    print(f"ROI:                 {metrics['roi']:.2f}%")
    print(f"\nMax Drawdown:        {metrics['max_drawdown']:.2f}%")
    print(f"Sharpe Ratio:        {metrics['sharpe_ratio']:.2f}")
    print(f"Profit Factor:       {metrics['profit_factor']:.2f}")
    print("-" * 60)
    
    # Validation checks
    print("\n[4] Validation Checks:")
    print("-" * 60)
    
    checks = {
        'Win Rate > 50%': metrics['win_rate'] > 50,
        'Sharpe Ratio > 1.0': metrics['sharpe_ratio'] > 1.0,
        'Max Drawdown < 20%': metrics['max_drawdown'] < 20,
        'Trades > 200': metrics['total_trades'] > 200,
        'Profit Factor > 1.5': metrics['profit_factor'] > 1.5
    }
    
    for check, result in checks.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {check}")
    
    all_passed = all(checks.values())
    print("-" * 60)
    
    if all_passed:
        print("\n✓ All checks passed! Strategy is ready for testing.")
    else:
        print("\n✗ Some checks failed. Consider adjusting parameters.")
    
    print("\n" + "="*60 + "\n")
