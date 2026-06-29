// frontend/src/components/ResearchPanel.tsx

import { useState, useRef } from "react";
import { Search, Loader2 } from "lucide-react";
import { getRunStreamUrl } from "../api";
import type { RunResult, AgentLog } from "../types";

interface ResearchPanelProps {
  onRunStart: (symbol: string) => void;
  onAgentUpdate: (logs: AgentLog[]) => void;
  onRunComplete: (result: RunResult) => void;
  onRunError: (error: string) => void;
}

export default function ResearchPanel({
  onRunStart,
  onAgentUpdate,
  onRunComplete,
  onRunError,
}: ResearchPanelProps) {
  const [symbol, setSymbol] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const eventSourceRef = useRef<EventSource | null>(null);

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    const trimmed = symbol.trim().toUpperCase();
    if (!trimmed || isSubmitting) return;

    // Close any previous stream before starting a new one
    eventSourceRef.current?.close();

    setIsSubmitting(true);
    onRunStart(trimmed);

    const es = new EventSource(getRunStreamUrl(trimmed));
    eventSourceRef.current = es;

    es.onmessage = (event) => {
      const payload = JSON.parse(event.data);

      if (payload.type === "agent_update") {
        onAgentUpdate(payload.logs as AgentLog[]);
      } else if (payload.type === "done") {
        onRunComplete(payload as RunResult);
        es.close();
        setIsSubmitting(false);
      } else if (payload.type === "error") {
        onRunError(payload.message || "An error occurred while generating the brief.");
        es.close();
        setIsSubmitting(false);
      }
    };

    es.onerror = () => {
      // EventSource doesn't expose response status/body on connection failure —
      // this generic message covers invalid symbols, network issues, server errors, etc.
      onRunError(
        `Could not generate a report for '${trimmed}'. It may be an invalid symbol, ` +
        `an unsupported asset type (e.g. crypto), or a temporary connection issue.`
      );
      es.close();
      setIsSubmitting(false);
    };
  }

  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4">
      <div className="text-terminal-dim text-xs uppercase tracking-wider mb-3">
        Research Generator
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2">
        <input
          type="text"
          value={symbol}
          onChange={(e) => setSymbol(e.target.value)}
          placeholder="Enter symbol (e.g. AAPL)"
          disabled={isSubmitting}
          className="flex-1 bg-terminal-bg border border-terminal-border rounded px-3 py-2
                     text-terminal-text placeholder:text-terminal-dim
                     focus:outline-none focus:border-terminal-green
                     disabled:opacity-50"
        />
        <button
          type="submit"
          disabled={isSubmitting || !symbol.trim()}
          className="flex items-center gap-2 bg-terminal-green text-terminal-bg
                     font-bold px-4 py-2 rounded
                     hover:opacity-90 transition-opacity
                     disabled:opacity-40 disabled:cursor-not-allowed"
        >
          {isSubmitting ? (
            <>
              <Loader2 size={16} className="animate-spin" />
              RUNNING
            </>
          ) : (
            <>
              <Search size={16} />
              RUN
            </>
          )}
        </button>
      </form>
    </div>
  );
}