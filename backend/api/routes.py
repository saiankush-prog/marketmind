# backend/api/routes.py

from backend.utils import to_yfinance_symbol
from backend.auth.dependencies import get_current_user, get_current_user_from_token_string
from backend.auth.models import CurrentUser
import json
from fastapi.responses import StreamingResponse
import uuid
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends

from backend.graph.workflow import market_mind_graph
from backend.db.mongo_client import (
    save_run_to_db,
    get_run_by_id,
    get_recent_runs,
    semantic_search,
)

import yfinance as yf

UNSUPPORTED_QUOTE_TYPES = {"CURRENCY"}  # forex still unsupported; crypto now allowed

def _validate_symbol(symbol: str) -> Optional[str]:
    """Returns an error message if the symbol isn't a supported equity or crypto, else None."""
    try:
        info = yf.Ticker(to_yfinance_symbol(symbol)).info
        quote_type = info.get("quoteType", "")
        if not info or not quote_type:
            return f"'{symbol}' could not be recognized as a valid symbol."
        if quote_type in UNSUPPORTED_QUOTE_TYPES:
            return (
                f"'{symbol}' is a {quote_type.lower()}, which isn't supported yet. "
                "MarketMind currently supports equities and major cryptocurrencies."
            )
        return None
    except Exception:
        return f"Could not validate symbol '{symbol}'. It may not exist."
    
router = APIRouter()

# Add this import near the top with your other imports
import asyncio

# Add this function anywhere after your existing imports
def _fetch_chart_history_sync(symbol: str, period: str = "1y") -> list[dict]:
    hist = yf.Ticker(to_yfinance_symbol(symbol)).history(period=period, interval="1d")
    if hist.empty:
        return []

    points = []
    for date, row in hist.iterrows():
        points.append({
            "date": date.strftime("%Y-%m-%d"),
            "open": round(float(row["Open"]), 2),
            "high": round(float(row["High"]), 2),
            "low": round(float(row["Low"]), 2),
            "close": round(float(row["Close"]), 2),
            "volume": int(row["Volume"]),
        })
    return points

def _merge_state(accumulator: dict, node_update: dict) -> dict:
    """Mimics LangGraph's own reducer rules: logs/errors concatenate, everything else overwrites."""
    for key, value in node_update.items():
        if key in ("logs", "errors"):
            accumulator[key] = accumulator.get(key, []) + value
        else:
            accumulator[key] = value
    return accumulator

# Add this new route anywhere among your other @router routes
@router.get("/chart/{symbol}")
async def get_chart_data(symbol: str, period: str = Query("1y", pattern="^(1mo|3mo|6mo|1y|2y|5y)$")):
    """Returns daily OHLCV price history for charting."""
    symbol = symbol.upper().strip()
    points = await asyncio.to_thread(_fetch_chart_history_sync, symbol, period)
    if not points:
        raise HTTPException(status_code=404, detail=f"No price history found for '{symbol}'")
    return {"symbol": symbol, "period": period, "points": points}


@router.post("/runs")
async def create_run(symbol: str, current_user: CurrentUser = Depends(get_current_user)):
    symbol = symbol.upper().strip()
    if not symbol:
        raise HTTPException(status_code=400, detail="symbol is required")

    validation_error = _validate_symbol(symbol)
    if validation_error:
        raise HTTPException(status_code=400, detail=validation_error)

    initial_state = {
        "run_id": str(uuid.uuid4()),
        "symbol": symbol,
        "logs": [],
        "errors": [],
    }
    result = await market_mind_graph.ainvoke(initial_state)
    mongo_id = await save_run_to_db(result, user_id=current_user.user_id)

    return {
        "mongo_id": mongo_id,
        "run_id": result.get("run_id"),
        "symbol": symbol,
        "final_brief": result.get("final_brief"),
        "news_data": result.get("news_data"),
        "fundamentals_data": result.get("fundamentals_data"),
        "technical_data": result.get("technical_data"),
        "logs": result.get("logs", []),
        "errors": result.get("errors", []),
    }

@router.get("/runs/stream")
async def stream_run(symbol: str, token: str):
    current_user = get_current_user_from_token_string(token)
    symbol = symbol.upper().strip()
    if not symbol:
        raise HTTPException(status_code=400, detail="symbol is required")

    validation_error = _validate_symbol(symbol)
    if validation_error:
        raise HTTPException(status_code=400, detail=validation_error)

    async def event_generator():
        accumulator = {
            "run_id": str(uuid.uuid4()),
            "symbol": symbol,
            "logs": [],
            "errors": [],
        }
        try:
            async for chunk in market_mind_graph.astream(accumulator, stream_mode="updates"):
                for node_name, node_update in chunk.items():
                    accumulator = _merge_state(accumulator, node_update)
                    payload = {
                        "type": "agent_update",
                        "node": node_name,
                        "logs": node_update.get("logs", []),
                    }
                    yield f"data: {json.dumps(payload)}\n\n"

            mongo_id = await save_run_to_db(accumulator, user_id=current_user.user_id)
            done_payload = {
                "type": "done",
                "mongo_id": mongo_id,
                "run_id": accumulator.get("run_id"),
                "symbol": symbol,
                "final_brief": accumulator.get("final_brief"),
                "news_data": accumulator.get("news_data"),
                "fundamentals_data": accumulator.get("fundamentals_data"),
                "technical_data": accumulator.get("technical_data"),
                "logs": accumulator.get("logs", []),
                "errors": accumulator.get("errors", []),
            }
            yield f"data: {json.dumps(done_payload)}\n\n"

        except Exception as e:
            error_payload = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(error_payload)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )

@router.get("/runs/{mongo_id}")
async def fetch_run(mongo_id: str, current_user: CurrentUser = Depends(get_current_user)):
    doc = await get_run_by_id(mongo_id, user_id=current_user.user_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Run not found")
    return doc

@router.get("/runs")
async def list_runs(
    symbol: Optional[str] = None,
    limit: int = Query(10, le=50),
    current_user: CurrentUser = Depends(get_current_user),
):
    return await get_recent_runs(symbol=symbol, limit=limit, user_id=current_user.user_id)

@router.get("/search")
async def search_runs(q: str, limit: int = Query(5, le=20)):
    """Semantic search across all past briefs."""
    return await semantic_search(q, limit=limit)