# backend/agents/writer_agent.py

import asyncio
from datetime import datetime, timezone
from google import genai
from backend.config import settings

_gemini_client = genai.Client(api_key=settings.gemini_api_key)

def _format_news_section(news_data: list[dict]) -> str:
    if not news_data:
        return "No recent news headlines were found."
    lines = []
    for item in news_data[:10]:  # cap context size
        sentiment_label = (
            "positive" if item["sentiment_score"] > 0.2
            else "negative" if item["sentiment_score"] < -0.2
            else "neutral"
        )
        lines.append(f'- "{item["title"]}" ({item["source"]}, sentiment: {sentiment_label})')
    return "\n".join(lines)

def _format_fundamentals_section(f: dict) -> str:
    def fmt(val, suffix=""):
        return f"{val}{suffix}" if val is not None else "N/A"

    profit_margin = f.get('profit_margin')
    profit_margin_pct = round(profit_margin * 100, 2) if profit_margin is not None else None

    return (
        f"- Market Cap: {fmt(f.get('market_cap'))}\n"
        f"- P/E Ratio (trailing): {fmt(f.get('pe_ratio'))}\n"
        f"- EPS (trailing): {fmt(f.get('eps'))}\n"
        f"- Revenue (TTM): {fmt(f.get('revenue_ttm'))}\n"
        f"- Debt-to-Equity: {fmt(f.get('debt_to_equity'))}\n"
        f"- Profit Margin: {fmt(profit_margin_pct, '%' if profit_margin_pct is not None else '')}"
    )

def _format_technical_section(t: dict) -> str:
    def fmt(val):
        return val if val is not None else "N/A"

    return (
        f"- Current Price: {fmt(t.get('current_price'))}\n"
        f"- RSI (14-day): {fmt(t.get('rsi_14'))}\n"
        f"- MACD: {fmt(t.get('macd'))} | Signal: {fmt(t.get('macd_signal'))}\n"
        f"- SMA-50: {fmt(t.get('sma_50'))} | SMA-200: {fmt(t.get('sma_200'))}\n"
        f"- Derived Trend Signal: {t.get('trend_signal', 'NEUTRAL')}"
    )

def _build_prompt(symbol: str, news_data: list, fundamentals: dict, technicals: dict) -> str:
    return f"""You are a financial research analyst writing an internal market brief for {symbol}.

Use ONLY the data provided below. Do not invent numbers or news that isn't listed here.
Treat any predictions or opinions found in news headlines as one source's view, not verified fact.

## News Headlines (most recent first)
{_format_news_section(news_data)}

## Fundamentals
{_format_fundamentals_section(fundamentals)}

## Technical Indicators
{_format_technical_section(technicals)}

---

Write a concise market brief in Markdown with these sections:
1. **Executive Summary** (2-3 sentences, the single most important takeaway)
2. **News & Sentiment** (synthesize the headlines — don't just list them — note overall tone)
3. **Fundamentals Snapshot** (what the valuation/health metrics suggest)
4. **Technical Outlook** (interpret the indicators, reference the trend signal)
5. **Key Risks / Watch Items** (2-3 bullet points)

Keep it tight and analyst-style — no fluff, no generic disclaimers beyond one short line at the end noting this is not financial advice."""

async def _call_gemini_with_retry(prompt: str, max_retries: int = 3) -> str:
    last_error = None
    for attempt in range(max_retries):
        try:
            response = await _gemini_client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
            )
            return response.text
        except Exception as e:
            last_error = e
            if attempt < max_retries - 1:
                await asyncio.sleep(2 ** attempt)
    raise last_error

async def writer_agent_node(state: dict) -> dict:
    """LangGraph node: synthesizes all agent outputs into a final brief via Gemini"""
    symbol = state["symbol"]
    timestamp = datetime.now(timezone.utc).isoformat()

    log_start = {
        "agent_name": "WriterAgent",
        "status": "started",
        "message": f"Compiling final brief for {symbol}",
        "timestamp": timestamp,
    }

    news_data = state.get("news_data") or []
    fundamentals = state.get("fundamentals_data") or {}
    technicals = state.get("technical_data") or {}

    try:
        prompt = _build_prompt(symbol, news_data, fundamentals, technicals)
        brief_text = await _call_gemini_with_retry(prompt)
        status = "completed"
        message = "Brief generated successfully"
        errors = []
    except Exception as e:
        brief_text = (
            f"# Brief generation failed for {symbol}\n\n"
            f"An error occurred while compiling this report: {str(e)}\n\n"
            f"Raw data is still available in the run logs."
        )
        status = "failed"
        message = f"Error generating brief: {str(e)}"
        errors = [f"WriterAgent: {str(e)}"]

    log_end = {
        "agent_name": "WriterAgent",
        "status": status,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "final_brief": brief_text,
        "logs": [log_start, log_end],
        "errors": errors,
    }