# backend/graph/state.py

from typing import TypedDict, List, Optional, Annotated
from operator import add

class NewsItem(TypedDict):
    title: str
    source: str
    published: str
    sentiment_score: float
    url: str

class FundamentalsData(TypedDict):
    market_cap: Optional[float]
    pe_ratio: Optional[float]
    eps: Optional[float]
    revenue_ttm: Optional[float]
    debt_to_equity: Optional[float]
    profit_margin: Optional[float]

class TechnicalIndicators(TypedDict):
    rsi_14: Optional[float]
    macd: Optional[float]
    macd_signal: Optional[float]
    sma_50: Optional[float]
    sma_200: Optional[float]
    current_price: Optional[float]
    trend_signal: str

class AgentLog(TypedDict):
    agent_name: str
    status: str
    message: str
    timestamp: str

class MarketMindState(TypedDict):
    run_id: str
    symbol: str
    news_data: Optional[List[NewsItem]]
    fundamentals_data: Optional[FundamentalsData]
    technical_data: Optional[TechnicalIndicators]
    final_brief: Optional[str]
    logs: Annotated[List[AgentLog], add]
    errors: Annotated[List[str], add]