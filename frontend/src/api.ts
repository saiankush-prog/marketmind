// frontend/src/api.ts

import type { RunResult, RunDocument, SearchResult } from "./types";
import { TOKEN_STORAGE_KEY } from "./context/AuthContext";

const API_BASE = "http://localhost:8000/api";

function getAuthHeaders(): HeadersInit {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const errorBody = await response.json().catch(() => null);
    const detail = errorBody?.detail || response.statusText;
    throw new Error(`API error (${response.status}): ${detail}`);
  }
  return response.json();
}

// ---------- AUTH ----------

export interface AuthUser {
  id: string;
  email: string;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: AuthUser;
}

export async function signup(email: string, password: string): Promise<AuthResponse> {
  const response = await fetch(`${API_BASE}/auth/signup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return handleResponse<AuthResponse>(response);
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  const response = await fetch(`${API_BASE}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  return handleResponse<AuthResponse>(response);
}

// ---------- RESEARCH ----------

export async function createRun(symbol: string): Promise<RunResult> {
  const response = await fetch(
    `${API_BASE}/runs?symbol=${encodeURIComponent(symbol)}`,
    { method: "POST", headers: getAuthHeaders() }
  );
  return handleResponse<RunResult>(response);
}

export async function fetchRun(mongoId: string): Promise<RunDocument> {
  const response = await fetch(`${API_BASE}/runs/${mongoId}`, {
    headers: getAuthHeaders(),
  });
  return handleResponse<RunDocument>(response);
}

export async function fetchRecentRuns(
  symbol?: string,
  limit: number = 10
): Promise<RunDocument[]> {
  const params = new URLSearchParams();
  if (symbol) params.set("symbol", symbol);
  params.set("limit", String(limit));

  const response = await fetch(`${API_BASE}/runs?${params.toString()}`, {
    headers: getAuthHeaders(),
  });
  return handleResponse<RunDocument[]>(response);
}

export async function searchRuns(
  query: string,
  limit: number = 5
): Promise<SearchResult[]> {
  const params = new URLSearchParams({ q: query, limit: String(limit) });
  const response = await fetch(`${API_BASE}/search?${params.toString()}`);
  return handleResponse<SearchResult[]>(response);
}

export function getRunStreamUrl(symbol: string): string {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY) || "";
  const params = new URLSearchParams({ symbol, token });
  return `${API_BASE}/runs/stream?${params.toString()}`;
}

export interface ChartPoint {
  date: string;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface ChartData {
  symbol: string;
  period: string;
  points: ChartPoint[];
}

export async function fetchChartData(
  symbol: string,
  period: string = "1y"
): Promise<ChartData> {
  const response = await fetch(
    `${API_BASE}/chart/${encodeURIComponent(symbol)}?period=${period}`
  );
  return handleResponse<ChartData>(response);
}