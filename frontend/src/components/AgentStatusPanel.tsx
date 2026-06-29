// frontend/src/components/AgentStatusPanel.tsx

import { CheckCircle2, XCircle, Loader2, Circle } from "lucide-react";
import type { AgentLog } from "../types";

const AGENT_ORDER = ["NewsAgent", "FundamentalsAgent", "TechnicalAgent", "WriterAgent"];

const AGENT_LABELS: Record<string, string> = {
  NewsAgent: "News Agent",
  FundamentalsAgent: "Fundamentals Agent",
  TechnicalAgent: "Technical Agent",
  WriterAgent: "Writer Agent",
};

type AgentState = "idle" | "running" | "completed" | "failed";

interface AgentStatusPanelProps {
  isRunning: boolean;
  logs: AgentLog[];
}

function deriveAgentState(agentName: string, isRunning: boolean, logs: AgentLog[]): AgentState {
  const relevantLogs = logs.filter((log) => log.agent_name === agentName);
  if (relevantLogs.length === 0) {
    return isRunning ? "running" : "idle";
  }
  const lastLog = relevantLogs[relevantLogs.length - 1];
  if (lastLog.status === "completed") return "completed";
  if (lastLog.status === "failed") return "failed";
  return "running";
}

function StatusIcon({ state }: { state: AgentState }) {
  switch (state) {
    case "completed":
      return <CheckCircle2 size={18} className="text-terminal-green" />;
    case "failed":
      return <XCircle size={18} className="text-terminal-red" />;
    case "running":
      return <Loader2 size={18} className="text-terminal-amber animate-spin" />;
    default:
      return <Circle size={18} className="text-terminal-dim" />;
  }
}

export default function AgentStatusPanel({ isRunning, logs }: AgentStatusPanelProps) {
  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4">
      <div className="text-terminal-dim text-xs uppercase tracking-wider mb-3">
        Agent Workflow
      </div>
      <div className="space-y-2">
        {AGENT_ORDER.map((agentName) => {
          const state = deriveAgentState(agentName, isRunning, logs);
          const message = logs
            .filter((log) => log.agent_name === agentName)
            .pop()?.message;

          return (
            <div
              key={agentName}
              className="flex items-center gap-3 py-2 px-3 bg-terminal-bg rounded border border-terminal-border"
            >
              <StatusIcon state={state} />
              <div className="flex-1">
                <div className="text-sm font-bold">{AGENT_LABELS[agentName]}</div>
                {message && (
                  <div className="text-xs text-terminal-dim">{message}</div>
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}