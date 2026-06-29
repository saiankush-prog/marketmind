// frontend/src/pages/LandingPage.tsx

import { Link } from "react-router-dom";
import { Activity, Bot, LineChart, Newspaper, Database, ArrowRight } from "lucide-react";

const FEATURES = [
  {
    icon: Bot,
    title: "Multi-Agent Pipeline",
    description: "Independent News, Fundamentals, and Technical agents run in parallel, synthesized into one brief.",
  },
  {
    icon: LineChart,
    title: "Live Technical Indicators",
    description: "RSI, MACD, and moving averages computed from real price history, not estimates.",
  },
  {
    icon: Newspaper,
    title: "News Sentiment Analysis",
    description: "Real headlines scored for sentiment, synthesized into context — not just listed.",
  },
  {
    icon: Database,
    title: "Persistent Research History",
    description: "Every brief is saved and semantically searchable — find past research by meaning, not just keywords.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-terminal-bg text-terminal-text font-mono">
      {/* Header */}
      <header className="border-b border-terminal-border px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Activity className="text-terminal-green" size={22} />
          <span className="text-lg font-bold tracking-wider">
            MARKET<span className="text-terminal-green">MIND</span>
          </span>
        </div>
        <div className="flex gap-3">
          <Link
            to="/login"
            className="text-sm px-4 py-2 rounded border border-terminal-border hover:border-terminal-green transition-colors"
          >
            LOG IN
          </Link>
          <Link
            to="/signup"
            className="text-sm px-4 py-2 rounded bg-terminal-green text-terminal-bg font-bold hover:opacity-90 transition-opacity"
          >
            GET STARTED
          </Link>
        </div>
      </header>

      {/* Hero */}
      <section className="px-6 py-24 text-center max-w-3xl mx-auto">
        <h1 className="text-4xl md:text-5xl font-bold mb-4 leading-tight">
          Autonomous Investment
          <br />
          <span className="text-terminal-green">Research, On Demand</span>
        </h1>
        <p className="text-terminal-dim text-lg mb-8 max-w-xl mx-auto">
          A multi-agent AI system that reads news, fundamentals, and technicals —
          then writes the brief, so you don't have to.
        </p>
        <Link
          to="/signup"
          className="inline-flex items-center gap-2 bg-terminal-green text-terminal-bg font-bold
                     px-6 py-3 rounded hover:opacity-90 transition-opacity"
        >
          Start Researching <ArrowRight size={18} />
        </Link>
      </section>

      {/* Feature grid */}
      <section className="px-6 py-16 border-t border-terminal-border">
        <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-6">
          {FEATURES.map((feature) => {
            const Icon = feature.icon;
            return (
              <div
                key={feature.title}
                className="bg-terminal-panel border border-terminal-border rounded p-5"
              >
                <Icon className="text-terminal-green mb-3" size={24} />
                <h3 className="font-bold mb-1">{feature.title}</h3>
                <p className="text-terminal-dim text-sm">{feature.description}</p>
              </div>
            );
          })}
        </div>
      </section>

      {/* Footer disclaimer */}
      <footer className="px-6 py-8 text-center text-terminal-dim text-xs border-t border-terminal-border">
        MarketMind generates AI-assisted research briefs for informational purposes only.
        Not financial advice.
      </footer>
    </div>
  );
}