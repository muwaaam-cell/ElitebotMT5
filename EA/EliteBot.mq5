#property strict
#property copyright "EliteBot"
#property description "AI-powered trading bot with risk management"
#property version "1.1"

#include <Trade/Trade.mqh>

CTrade trade;

// Input parameters
input double RiskPercent = 1.0;      // Risk per trade (%)
input double MaxLot = 0.02;          // Max lot size
input int MaxTrades = 1;             // Max open positions
input int TradingHourStart = 10;     // Trading start hour
input int TradingHourEnd = 18;       // Trading end hour
input int CooldownSeconds = 900;     // Min seconds between trades
input string AI_URL = "http://127.0.0.1:5000/predict";
input string BACKEND_URL = "http://127.0.0.1:3000/trade";

datetime lastTrade = 0;
double dailyStartBalance = 0;
int tradesOpenedToday = 0;

// ===== UTILITY FUNCTIONS =====

double LotSize()
{
   double balance = AccountInfoDouble(ACCOUNT_BALANCE);
   double lot = (balance * RiskPercent / 100.0) / 1000.0;
   
   if(lot < 0.01) lot = 0.01;
   if(lot > MaxLot) lot = MaxLot;
   
   return NormalizeDouble(lot, 2);
}

bool TradingTime()
{
   int hour = TimeHour(TimeCurrent());
   return (hour >= TradingHourStart && hour < TradingHourEnd);
}

bool CanTrade()
{
   if(TimeCurrent() - lastTrade < CooldownSeconds)
      return false;
   return true;
}

bool DailyLossOK()
{
   double balance = AccountInfoDouble(ACCOUNT_BALANCE);
   double loss = dailyStartBalance - balance;
   double maxDailyLoss = dailyStartBalance * 0.02; // Max 2% daily loss
   
   return loss < maxDailyLoss;
}

// ===== MARKET ANALYSIS =====

bool GoodMarket()
{
   double atr = iATR(_Symbol, PERIOD_M5, 14);
   
   if(atr == 0) return false; // Error reading ATR
   
   return atr > 0.00005;
}

bool TrendOK()
{
   double fast = iMA(_Symbol, PERIOD_M5, 9, 0, MODE_EMA, PRICE_CLOSE);
   double slow = iMA(_Symbol, PERIOD_M5, 21, 0, MODE_EMA, PRICE_CLOSE);
   
   if(fast == 0 || slow == 0) return false; // Error reading MAs
   
   return fast > slow;
}

bool EntrySignal(double &rsi, double &ema_diff, double &atr)
{
   rsi = iRSI(_Symbol, PERIOD_M5, 7, PRICE_CLOSE);
   if(rsi == 0) return false; // Error reading RSI
   
   double fast = iMA(_Symbol, PERIOD_M5, 9, 0, MODE_EMA, PRICE_CLOSE);
   double slow = iMA(_Symbol, PERIOD_M5, 21, 0, MODE_EMA, PRICE_CLOSE);
   
   if(fast == 0 || slow == 0) return false; // Error reading MAs
   
   ema_diff = fast - slow;

   atr = iATR(_Symbol, PERIOD_M5, 14);
   if(atr == 0) return false; // Error reading ATR

   double close1 = iClose(_Symbol, PERIOD_M5, 1);
   double open1  = iOpen(_Symbol, PERIOD_M5, 1);

   if(close1 == 0 || open1 == 0) return false; // Error reading candle
   if(close1 <= open1) return false;           // Bearish candle
   if(rsi > 65) return false;                  // Overbought

   return rsi < 40;                            // Oversold entry
}

// ===== AI INTEGRATION =====

bool AIApprove(double rsi, double ema_diff, double atr)
{
   string data = "{";
   data += "\"rsi\":" + DoubleToString(rsi, 2) + ",";
   data += "\"ema_diff\":" + DoubleToString(ema_diff, 5) + ",";
   data += "\"atr\":" + DoubleToString(atr, 5) + "}";

   char result[8192];
   ArrayResize(result, 8192);
   string headers = "Content-Type: application/json\r\n";

   int response = WebRequest("POST", AI_URL, headers, 5000, data, result, headers);
   
   if(response != 200)
   {
      Print("AI Server Error: ", response);
      return false;
   }

   string responseStr = CharArrayToString(result);
   return StringFind(responseStr, "ALLOW") >= 0;
}

// ===== POSITION MANAGEMENT =====

void SetStopLoss(ulong ticket, double entryPrice, double atr)
{
   double stopLoss = entryPrice - (atr * 1.5); // 1.5x ATR below entry
   trade.PositionModify(ticket, stopLoss, 0);
}

void TrailStopLoss()
{
   for(int i = 0; i < PositionsTotal(); i++)
   {
      if(PositionGetTicket(i) == 0) continue;
      if(PositionGetString(POSITION_SYMBOL) != _Symbol) continue;
      
      ulong ticket = PositionGetTicket(i);
      double profit = PositionGetDouble(POSITION_PROFIT);
      double currentSL = PositionGetDouble(POSITION_SL);
      double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
      double atr = iATR(_Symbol, PERIOD_M5, 14);
      
      if(profit > 0.5) // Move SL to breakeven + 1 pip
      {
         double newSL = bid - (atr * 0.5);
         if(newSL > currentSL)
         {
            trade.PositionModify(ticket, newSL, 0);
         }
      }
   }
}

// ===== LOGGING =====

void LogTradeToBackend(string action, double lot, double entry, double sl, double tp)
{
   string data = "{";
   data += "\"symbol\":\"" + _Symbol + "\",";
   data += "\"action\":\"" + action + "\",";
   data += "\"lot\":" + DoubleToString(lot, 2) + ",";
   data += "\"entry\":" + DoubleToString(entry, 5) + ",";
   data += "\"sl\":" + DoubleToString(sl, 5) + ",";
   data += "\"tp\":" + DoubleToString(tp, 5) + ",";
   data += "\"timestamp\":\"" + TimeToString(TimeCurrent()) + "\"}";

   char result[8192];
   ArrayResize(result, 8192);
   string headers = "Content-Type: application/json\r\n";

   WebRequest("POST", BACKEND_URL, headers, 5000, data, result, headers);
}

// ===== DAILY RESET =====

void DailyReset()
{
   static datetime lastReset = 0;
   datetime currentTime = TimeCurrent();
   
   if(TimeDay(currentTime) != TimeDay(lastReset))
   {
      dailyStartBalance = AccountInfoDouble(ACCOUNT_BALANCE);
      tradesOpenedToday = 0;
      lastReset = currentTime;
      Print("Daily reset at: ", TimeToString(currentTime));
   }
}

// ===== MAIN LOGIC =====

void OnTick()
{
   DailyReset();
   
   // Pre-checks
   if(PositionsTotal() >= MaxTrades) return;
   if(!TradingTime()) return;
   if(!DailyLossOK()) return;
   if(!CanTrade()) return;
   if(!GoodMarket()) return;
   if(!TrendOK()) return;

   // Get signals
   double rsi, ema_diff, atr;
   if(!EntrySignal(rsi, ema_diff, atr)) return;
   
   // AI approval
   if(!AIApprove(rsi, ema_diff, atr)) return;

   // Execute trade
   double lot = LotSize();
   double bid = SymbolInfoDouble(_Symbol, SYMBOL_BID);
   double ask = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
   double sl = bid - (atr * 1.5);
   double tp = bid + (atr * 3.0);

   if(trade.Buy(lot, _Symbol, ask, sl, tp))
   {
      lastTrade = TimeCurrent();
      tradesOpenedToday++;
      
      LogTradeToBackend("BUY", lot, ask, sl, tp);
      Print("Trade opened: ", lot, " lot at ", ask);
   }
   else
   {
      Print("Trade failed: ", trade.ResultRetcode());
   }
   
   // Manage open positions
   TrailStopLoss();
}

void OnStart()
{
   dailyStartBalance = AccountInfoDouble(ACCOUNT_BALANCE);
   Print("EliteBot started. Daily balance: ", dailyStartBalance);
}
