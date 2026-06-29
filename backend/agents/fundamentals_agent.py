# backend/agents/fundamentals_agent.py

from backend.utils import to_yfinance_symbol
import asyncio
import yfinance as yf
from datetime import datetime, timezone

def _safe_get(info: dict, key: str) -> float | None:
    """yfinance often returns None or missing keys depending on the ticker —
    normalize all of that into a clean Optional[float]."""
    value = info.get(key)
    if value is None:
        return None
    try:
        return round(float(value), 4)
    except (TypeError, ValueError):
        return None

def _fetch_fundamentals_sync(symbol: str) -> dict:
    """Blocking I/O — runs in a background thread via asyncio.to_thread."""
    ticker = yf.Ticker(to_yfinance_symbol(symbol))
    info = ticker.info

    return {
        "market_cap": _safe_get(info, "marketCap"),
        "pe_ratio": _safe_get(info, "trailingPE"),
        "eps": _safe_get(info, "trailingEps"),
        "revenue_ttm": _safe_get(info, "totalRevenue"),
        "debt_to_equity": _safe_get(info, "debtToEquity"),
        "profit_margin": _safe_get(info, "profitMargins"),
    }

async def fundamentals_agent_node(state: dict) -> dict:
    """LangGraph node: fetches fundamental financial data for state['symbol']"""
    symbol = state["symbol"]
    timestamp = datetime.now(timezone.utc).isoformat()

    log_start = {
        "agent_name": "FundamentalsAgent",
        "status": "started",
        "message": f"Fetching fundamentals for {symbol}",
        "timestamp": timestamp,
    }

    try:
        data = await asyncio.to_thread(_fetch_fundamentals_sync, symbol)
        has_data = any(v is not None for v in data.values())
        status = "completed" if has_data else "failed"
        message = (
            "Fundamentals retrieved successfully"
            if has_data else
            f"No fundamentals data available for {symbol}"
        )
        errors = [] if has_data else [f"FundamentalsAgent: empty data for {symbol}"]
    except Exception as e:
        data = {
            "market_cap": None, "pe_ratio": None, "eps": None,
            "revenue_ttm": None, "debt_to_equity": None, "profit_margin": None,
        }
        status = "failed"
        message = f"Error fetching fundamentals: {str(e)}"
        errors = [f"FundamentalsAgent: {str(e)}"]

    log_end = {
        "agent_name": "FundamentalsAgent",
        "status": status,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "fundamentals_data": data,
        "logs": [log_start, log_end],
        "errors": errors,
    }