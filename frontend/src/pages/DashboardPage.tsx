// frontend/src/pages/DashboardPage.tsx

import { useState } from "react";
import { AlertCircle } from "lucide-react";
import Layout from "../components/Layout";
import ResearchPanel from "../components/ResearchPanel";
import AgentStatusPanel from "../components/AgentStatusPanel";
import BriefPanel from "../components/BriefPanel";
import StockChartPanel from "../components/StockChartPanel";
import NewsSentimentPanel from "../components/NewsSentimentPanel";
import HistoryPanel from "../components/HistoryPanel";
import type { RunResult, RunDocument, AgentLog, NewsItem } from "../types";

export default function DashboardPage() {
  const [symbol, setSymbol] = useState<string | null>(null);
  const [brief, setBrief] = useState<string | null>(null);
  const [newsData, setNewsData] = useState<NewsItem[] | null>(null);
  const [logs, setLogs] = useState<AgentLog[]>([]);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  function handleRunStart(newSymbol: string) {
    setSymbol(newSymbol);
    setBrief(null);
    setNewsData(null);
    setLogs([]);
    setError(null);
    setIsRunning(true);
  }

  function handleAgentUpdate(newLogs: AgentLog[]) {
    setLogs((prev) => [...prev, ...newLogs]);
  }

  function handleRunComplete(result: RunResult) {
    setBrief(result.final_brief);
    setNewsData(result.news_data);
    setLogs(result.logs);
    setIsRunning(false);
    setRefreshTrigger((n) => n + 1);

    if (result.errors && result.errors.length > 0) {
      setError(result.errors.join(" | "));
    }
  }

  function handleRunError(message: string) {
    setError(message);
    setIsRunning(false);
  }

  function handleSelectRun(run: RunDocument) {
    setSymbol(run.symbol);
    setBrief(run.final_brief);
    setNewsData(run.news_data);
    setLogs(run.logs);
    setError(null);
    setIsRunning(false);
  }

  return (
    <Layout>
      {error && (
        <div className="flex items-center gap-2 bg-terminal-red/10 border border-terminal-red text-terminal-red rounded p-3 mb-4 text-sm">
          <AlertCircle size={16} />
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="lg:col-span-1 space-y-4">
          <ResearchPanel
            onRunStart={handleRunStart}
            onAgentUpdate={handleAgentUpdate}
            onRunComplete={handleRunComplete}
            onRunError={handleRunError}
          />
          <AgentStatusPanel isRunning={isRunning} logs={logs} />
          <HistoryPanel refreshTrigger={refreshTrigger} onSelectRun={handleSelectRun} />
        </div>

        <div className="lg:col-span-2 space-y-4">
          <BriefPanel symbol={symbol} brief={brief} isLoading={isRunning} />
          <StockChartPanel symbol={symbol} />
          <NewsSentimentPanel newsData={newsData} />
        </div>
      </div>
    </Layout>
  );
}