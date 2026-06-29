// frontend/src/components/HistoryPanel.tsx

import { useEffect, useState } from "react";
import { History, RefreshCw, AlertCircle } from "lucide-react";
import { fetchRecentRuns } from "../api";
import type { RunDocument } from "../types";

interface HistoryPanelProps {
  refreshTrigger: number;
  onSelectRun: (run: RunDocument) => void;
}

function formatTimestamp(isoString: string): string {
  const date = new Date(isoString);
  return date.toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function HistoryPanel({ refreshTrigger, onSelectRun }: HistoryPanelProps) {
  const [runs, setRuns] = useState<RunDocument[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function loadRuns() {
    setIsLoading(true);
    setError(null);
    try {
      const recent = await fetchRecentRuns(undefined, 15);
      setRuns(recent);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load history");
    } finally {
      setIsLoading(false);
    }
  }

  useEffect(() => {
    loadRuns();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [refreshTrigger]);

  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2 text-terminal-dim text-xs uppercase tracking-wider">
          <History size={14} />
          Run History
        </div>
        <button
          onClick={loadRuns}
          disabled={isLoading}
          className="text-terminal-dim hover:text-terminal-green transition-colors disabled:opacity-40"
          title="Refresh"
        >
          <RefreshCw size={14} className={isLoading ? "animate-spin" : ""} />
        </button>
      </div>

      {error && (
        <div className="flex items-center gap-2 text-terminal-red text-xs mb-2">
          <AlertCircle size={14} />
          {error}
        </div>
      )}

      {!isLoading && runs.length === 0 && !error && (
        <div className="text-terminal-dim text-sm">No past runs yet.</div>
      )}

      <div className="space-y-1 max-h-[350px] overflow-y-auto">
        {runs.map((run) => (
          <button
            key={run._id}
            onClick={() => onSelectRun(run)}
            className="w-full text-left p-2 bg-terminal-bg border border-terminal-border rounded
                       hover:border-terminal-green transition-colors"
          >
            <div className="flex items-center justify-between">
              <span className="text-sm font-bold text-terminal-green">{run.symbol}</span>
              <span className="text-xs text-terminal-dim">{formatTimestamp(run.created_at)}</span>
            </div>
            {run.technical_data?.trend_signal && (
              <span className="text-xs text-terminal-dim">
                Trend: {run.technical_data.trend_signal}
              </span>
            )}
          </button>
        ))}
      </div>
    </div>
  );
}