// frontend/src/types.ts

export interface NewsItem {
  title: string;
  source: string;
  published: string;
  sentiment_score: number;
  url: string;
}

export interface FundamentalsData {
  market_cap: number | null;
  pe_ratio: number | null;
  eps: number | null;
  revenue_ttm: number | null;
  debt_to_equity: number | null;
  profit_margin: number | null;
}

export interface TechnicalData {
  rsi_14: number | null;
  macd: number | null;
  macd_signal: number | null;
  sma_50: number | null;
  sma_200: number | null;
  current_price: number | null;
  trend_signal: "BULLISH" | "BEARISH" | "NEUTRAL";
}

export interface AgentLog {
  agent_name: string;
  status: "started" | "completed" | "failed";
  message: string;
  timestamp: string;
}

export interface RunResult {
  mongo_id: string;
  run_id: string;
  symbol: string;
  final_brief: string;
  news_data: NewsItem[] | null;
  fundamentals_data: FundamentalsData | null;
  technical_data: TechnicalData | null;
  logs: AgentLog[];
  errors: string[];
}

export interface RunDocument {
  _id: string;
  run_id: string;
  symbol: string;
  created_at: string;
  news_data: NewsItem[] | null;
  fundamentals_data: FundamentalsData | null;
  technical_data: TechnicalData | null;
  final_brief: string | null;
  logs: AgentLog[];
  errors: string[];
}

export interface SearchResult {
  _id: string;
  symbol: string;
  created_at: string;
  final_brief: string;
  score: number;
}