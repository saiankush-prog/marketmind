// frontend/src/components/NewsSentimentPanel.tsx

import { Newspaper, ExternalLink } from "lucide-react";
import type { NewsItem } from "../types";

interface NewsSentimentPanelProps {
  newsData: NewsItem[] | null;
}

function sentimentColor(score: number): string {
  if (score > 0.2) return "text-terminal-green";
  if (score < -0.2) return "text-terminal-red";
  return "text-terminal-dim";
}

function sentimentLabel(score: number): string {
  if (score > 0.2) return "POSITIVE";
  if (score < -0.2) return "NEGATIVE";
  return "NEUTRAL";
}

export default function NewsSentimentPanel({ newsData }: NewsSentimentPanelProps) {
  const hasNews = newsData && newsData.length > 0;

  const avgSentiment = hasNews
    ? newsData!.reduce((sum, item) => sum + item.sentiment_score, 0) / newsData!.length
    : 0;

  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4">
      <div className="flex items-center justify-between mb-3">
        <div className="flex items-center gap-2 text-terminal-dim text-xs uppercase tracking-wider">
          <Newspaper size={14} />
          News & Sentiment
        </div>
        {hasNews && (
          <div className={`text-xs font-bold ${sentimentColor(avgSentiment)}`}>
            AVG: {sentimentLabel(avgSentiment)} ({avgSentiment.toFixed(2)})
          </div>
        )}
      </div>

      {!hasNews && (
        <div className="text-terminal-dim text-sm">No news data available.</div>
      )}

      {hasNews && (
        <div className="space-y-2 max-h-[400px] overflow-y-auto">
          {newsData!.map((item, idx) => (
<a
              key={idx}
              href={item.url}
              target="_blank"
              rel="noopener noreferrer"
              className="block p-2 bg-terminal-bg border border-terminal-border rounded
                         hover:border-terminal-green transition-colors group"
            >
              <div className="flex items-start justify-between gap-2">
                <span className="text-sm flex-1">{item.title}</span>
                <ExternalLink
                  size={12}
                  className="text-terminal-dim group-hover:text-terminal-green mt-0.5 flex-shrink-0"
                />
              </div>
              <div className="flex items-center gap-2 mt-1">
                <span className="text-xs text-terminal-dim uppercase">{item.source}</span>
                <span className={`text-xs font-bold ${sentimentColor(item.sentiment_score)}`}>
                  {sentimentLabel(item.sentiment_score)} ({item.sentiment_score.toFixed(2)})
                </span>
              </div>
            </a>
          ))}
        </div>
      )}
    </div>
  );
}