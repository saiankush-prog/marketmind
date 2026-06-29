// frontend/src/components/StockChartPanel.tsx

import { useEffect, useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import { TrendingUp, AlertCircle } from "lucide-react";
import { fetchChartData } from "../api";
import type { ChartPoint } from "../api";

interface StockChartPanelProps {
  symbol: string | null;
}

const PERIODS = [
  { label: "1M", value: "1mo" },
  { label: "3M", value: "3mo" },
  { label: "6M", value: "6mo" },
  { label: "1Y", value: "1y" },
  { label: "2Y", value: "2y" },
];

export default function StockChartPanel({ symbol }: StockChartPanelProps) {
  const [points, setPoints] = useState<ChartPoint[]>([]);
  const [period, setPeriod] = useState("1y");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!symbol) return;

    let cancelled = false;
    setIsLoading(true);
    setError(null);

    fetchChartData(symbol, period)
      .then((data) => {
        if (!cancelled) setPoints(data.points);
      })
      .catch((err) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load chart");
          setPoints([]);
        }
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [symbol, period]);

  if (!symbol) {
    return (
      <div className="bg-terminal-panel border border-terminal-border rounded p-4 min-h-[300px] flex items-center justify-center">
        <span className="text-terminal-dim text-sm">Run a research query to see a price chart.</span>
      </div>
    );
  }

  const isUp =
    points.length >= 2 && points[points.length - 1].close >= points[0].close;

  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2 text-terminal-dim text-xs uppercase tracking-wider">
          <TrendingUp size={14} />
          Price Chart — <span className="text-terminal-green">{symbol}</span>
        </div>
        <div className="flex gap-1">
          {PERIODS.map((p) => (
            <button
              key={p.value}
              onClick={() => setPeriod(p.value)}
              className={`text-xs px-2 py-1 rounded border transition-colors ${
                period === p.value
                  ? "border-terminal-green text-terminal-green"
                  : "border-terminal-border text-terminal-dim hover:text-terminal-text"
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {isLoading && (
        <div className="h-[280px] flex items-center justify-center text-terminal-dim text-sm animate-pulse">
          Loading chart...
        </div>
      )}

      {error && !isLoading && (
        <div className="h-[280px] flex items-center justify-center gap-2 text-terminal-red text-sm">
          <AlertCircle size={16} />
          {error}
        </div>
      )}

      {!isLoading && !error && points.length > 0 && (
        <ResponsiveContainer width="100%" height={280}>
          <LineChart data={points}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
            <XAxis
              dataKey="date"
              stroke="#6b7280"
              fontSize={11}
              tickFormatter={(date: string) => date.slice(5)}
              minTickGap={40}
            />
            <YAxis
              stroke="#6b7280"
              fontSize={11}
              domain={["auto", "auto"]}
              tickFormatter={(val: number) => `$${val.toFixed(0)}`}
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "#0f1419",
                border: "1px solid #1f2937",
                borderRadius: "4px",
                fontSize: "12px",
              }}
              labelStyle={{ color: "#6b7280" }}
              formatter={(value) => [`$${Number(value).toFixed(2)}`, "Close"]}
            />
            <Line
              type="monotone"
              dataKey="close"
              stroke={isUp ? "#00ff9d" : "#ff4757"}
              strokeWidth={2}
              dot={false}
            />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}