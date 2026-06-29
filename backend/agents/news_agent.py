# backend/agents/news_agent.py

import asyncio
import feedparser
import nltk
from datetime import datetime, timezone
from nltk.sentiment.vader import SentimentIntensityAnalyzer

# Ensure VADER lexicon is available (downloads once, cached after)
try:
    nltk.data.find("sentiment/vader_lexicon.zip")
except LookupError:
    nltk.download("vader_lexicon", quiet=True)

_analyzer = SentimentIntensityAnalyzer()

NEWS_FEEDS = {
    "yahoo": "https://feeds.finance.yahoo.com/rss/2.0/headline?s={symbol}&region=US&lang=en-US",
    "google": "https://news.google.com/rss/search?q={symbol}+stock&hl=en-US&gl=US&ceid=US:en",
}

def _score_sentiment(text: str) -> float:
    """Returns compound sentiment score from -1.0 to +1.0"""
    return _analyzer.polarity_scores(text)["compound"]

def _fetch_feed(url: str, source_name: str, limit: int = 8) -> list[dict]:
    items = []
    try:
        parsed = feedparser.parse(url)
        for entry in parsed.entries[:limit]:
            title = entry.get("title", "").strip()
            if not title:
                continue
            items.append({
                "title": title,
                "source": source_name,
                "published": entry.get("published", datetime.now(timezone.utc).isoformat()),
                "sentiment_score": round(_score_sentiment(title), 3),
                "url": entry.get("link", ""),
            })
    except Exception:
        pass  # individual feed failures shouldn't kill the whole agent
    return items

def _fetch_all_news_sync(symbol: str) -> list[dict]:
    """Blocking I/O — runs in a background thread via asyncio.to_thread."""
    all_items = []
    for source_name, url_template in NEWS_FEEDS.items():
        url = url_template.format(symbol=symbol)
        all_items.extend(_fetch_feed(url, source_name))

    seen_titles = set()
    deduped = []
    for item in all_items:
        if item["title"] not in seen_titles:
            seen_titles.add(item["title"])
            deduped.append(item)
    return deduped

async def news_agent_node(state: dict) -> dict:
    """LangGraph node: fetches news + sentiment for state['symbol']"""
    symbol = state["symbol"]
    timestamp = datetime.now(timezone.utc).isoformat()

    log_start = {
        "agent_name": "NewsAgent",
        "status": "started",
        "message": f"Fetching news for {symbol}",
        "timestamp": timestamp,
    }

    deduped = await asyncio.to_thread(_fetch_all_news_sync, symbol)

    status = "completed" if deduped else "failed"
    message = (
        f"Retrieved {len(deduped)} headlines"
        if deduped else
        f"No news found for {symbol}"
    )

    log_end = {
        "agent_name": "NewsAgent",
        "status": status,
        "message": message,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }

    return {
        "news_data": deduped,
        "logs": [log_start, log_end],
        "errors": [] if deduped else [f"NewsAgent: no headlines found for {symbol}"],
    }