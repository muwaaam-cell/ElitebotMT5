#!/usr/bin/env python3
"""
AI Signal Filter for EliteBot
Provides trade approval/rejection based on technical indicators
"""

from flask import Flask, request, jsonify
import json
import logging
from datetime import datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ===== AI DECISION LOGIC =====

def evaluate_signal(rsi, ema_diff, atr):
    """
    Evaluate trade signal based on multiple criteria
    Returns: (decision, confidence, reason)
    """
    score = 0
    details = []
    
    # RSI Analysis
    if rsi < 30:
        score += 2
        details.append("RSI deeply oversold (<30)")
    elif rsi < 40:
        score += 1
        details.append("RSI oversold (<40)")
    elif rsi > 70:
        score -= 2
        details.append("RSI overbought (>70)")
    elif rsi > 60:
        score -= 1
        details.append("RSI extended (>60)")
    
    # EMA Trend Analysis
    if ema_diff > 0.0001:
        score += 1
        details.append("Strong uptrend")
    elif ema_diff > 0:
        score += 0.5
        details.append("Weak uptrend")
    else:
        score -= 1
        details.append("Downtrend or no trend")
    
    # ATR Volatility Analysis
    if atr < 0.00005:
        score -= 1
        details.append("Low volatility - risky entry")
    elif atr > 0.0002:
        score += 0.5
        details.append("High volatility - good opportunities")
    
    # Final decision
    decision = "ALLOW" if score >= 1.5 else "REJECT"
    confidence = min(score / 3.0, 1.0)  # Normalize to 0-1
    
    reason = " | ".join(details)
    
    return decision, confidence, reason

# ===== API ENDPOINTS =====

@app.route("/predict", methods=["POST"])
def predict():
    """
    Main prediction endpoint
    Expected JSON: {"rsi": float, "ema_diff": float, "atr": float}
    """
    try:
        data = request.get_json()
        
        # Validate input
        if not data or not all(k in data for k in ["rsi", "ema_diff", "atr"]):
            return jsonify({"decision": "REJECT", "reason": "Invalid input"}), 400
        
        rsi = float(data["rsi"])
        ema_diff = float(data["ema_diff"])
        atr = float(data["atr"])
        
        # Validate ranges
        if not (0 <= rsi <= 100):
            return jsonify({"decision": "REJECT", "reason": "RSI out of range"}), 400
        
        # Get decision
        decision, confidence, reason = evaluate_signal(rsi, ema_diff, atr)
        
        # Log request
        logger.info(f"Signal: RSI={rsi:.2f}, EMA_DIFF={ema_diff:.5f}, ATR={atr:.5f} -> {decision} ({confidence:.2f})")
        
        return jsonify({
            "decision": decision,
            "confidence": confidence,
            "reason": reason,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        logger.error(f"Error in predict: {str(e)}")
        return jsonify({"decision": "REJECT", "reason": str(e)}), 500

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})

@app.route("/config", methods=["GET"])
def config():
    """Return current AI configuration"""
    return jsonify({
        "version": "1.0",
        "model": "rule-based",
        "features": ["RSI", "EMA_CROSSOVER", "ATR_VOLATILITY"]
    })

if __name__ == "__main__":
    logger.info("Starting EliteBot AI Server...")
    app.run(host="0.0.0.0", port=5000, debug=False)
