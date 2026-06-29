# backend/agents/technical_agent.py

from backend.utils import to_yfinance_symbol
import asyncio
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timezone

def _calculate_rsi(closes: pd.Series, period: int = 14) -> float | None:
    """Standard Wilder's RSI calculation."""
    if len(closes) < period + 1:
        return None
    delta = closes.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)

    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()

    rs = avg_gain / avg_loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))

    last_val = rsi.iloc[-1]
    return round(float(last_val), 2) if pd.notna(last_val) else None

def _calculate_macd(closes: pd.Series) -> tuple[float | None, float | None]:
    """Returns (macd_line, signal_line) using standard 12/26/9 EMA periods."""
    if len(closes) < 26:
        return None, None
    ema_12 = closes.ewm(span=12, adjust=False).mean()
    ema_26 = closes.ewm(span=26, adjust=False).mean()
    macd_line = ema_12 - ema_26
    signal_line = macd_line.ewm(span=9, adjust=False).mean()

    macd_val = macd_line.iloc[-1]
    signal_val = signal_line.iloc[-1]
    return (
        round(float(macd_val), 4) if pd.notna(macd_val) else None,
        round(float(signal_val), 4) if pd.notna(signal_val) else None,
    )

def _calculate_sma(closes: pd.Series, window: int) -> float | None:
    if len(closes) < window:
        return None
    val = closes.rolling(window=window).mean().iloc[-1]
    return round(float(val), 2) if pd.notna(val) else None

def _derive_trend_signal(rsi: float | None, macd: float | None,
                          macd_signal: float | None,
                          sma_50: float | None, sma_200: float | None) -> str:
    """Simple rule-based verdict — not financial advice, just a directional label."""
    bullish_points = 0
    bearish_points = 0

    if rsi is not None:
        if rsi < 30:
            bullish_points += 1
        elif rsi > 70:
            bearish_points += 1

    if macd is not None and macd_signal is not None:
        if macd > macd_signal:
            bullish_points += 1
        else:
            bearish_points += 1

    if sma_50 is not None and sma_200 is not None:
        if sma_50 > sma_200:
            bullish_points += 1
        else:
            bearish_points += 1

    if bullish_points > bearish_points:
        return "BULLISH"
    elif bearish_points > bullish_points:
        return "BEARISH"
    return "NEUTRAL"

def _fetch_technicals_sync(symbol: str) -> dict:
    """Blocking I/O + computation — runs in a background thread via asyncio.to_thread."""
    hist = yf.Ticker(to_yfinance_symbol(symbol)).history(period="1y", interval="1d")
    if hist.empty:
        raise ValueError("No historical price data returned")

    closes = hist["Close"]
    current_price = round(float(closes.iloc[-1]), 2)

    rsi_14 = _calculate_rsi(closes)
    macd, macd_signal = _calculate_macd(closes)
    sma_50 = _calculate_sma(closes, 50)
    sma_200 = _calculate_sma(closes, 200)
    trend = _derive_trend_signal(rsi_14, macd, macd_signal, sma_50, sma_200)

    return {
        "rsi_14": rsi_14,
        "macd": macd,
        "macd_signal": macd_signal,
        "sma_50": sma_50,
        "sma_200": sma_200,
        "current_price": current_price,
        "trend_signal": trend,
    }

async def technical_agent_node(state: dict) -> dict:
    """LangGraph node: computes technical indicators for state['symbol']"""
    symbol = state["symbol"]
    timestamp = datetime.now(timezone.utc).isoformat()

    log_start = {
        "agent_name": "TechnicalAgent",
        "status": "started",
        "message": f"Computing technical indicators for {symbol}",
        "timestamp": timestamp,
    }

    try:
        data = await asyncio.to_thread(_fetch_technicals_sync, symbol)
        status = "completed"
        message = f"Indicators computed — trend: {data['trend_signal']}"
        errors = []
    except Exception as e:
        data = {
            "rsi_14": None, "macd": None, "macd_signal": None,
            "sma_50": None, "sma_200": None, "current_price": None,
            "trend_signal": "NEUTRAL",
        }
        status = "failed"
        message = f"Error computing indicators: {str(e)}"
        errors = [f"TechnicalAgent: {str(e)}"]

    log_end = {
        "agent_name": "TechnicalAgent",
        "status": status,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "technical_data": data,
        "logs": [log_start, log_end],
        "errors": errors,
    }