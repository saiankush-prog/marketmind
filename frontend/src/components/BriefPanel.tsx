// frontend/src/components/BriefPanel.tsx

import ReactMarkdown from "react-markdown";
import { FileText } from "lucide-react";

interface BriefPanelProps {
  symbol: string | null;
  brief: string | null;
  isLoading: boolean;
}

export default function BriefPanel({ symbol, brief, isLoading }: BriefPanelProps) {
  return (
    <div className="bg-terminal-panel border border-terminal-border rounded p-4 min-h-[300px]">
      <div className="flex items-center gap-2 text-terminal-dim text-xs uppercase tracking-wider mb-3">
        <FileText size={14} />
        Market Brief {symbol && <span className="text-terminal-green">— {symbol}</span>}
      </div>

      {isLoading && (
        <div className="text-terminal-dim text-sm animate-pulse">
          Generating brief, this can take 15-20 seconds...
        </div>
      )}

      {!isLoading && !brief && (
        <div className="text-terminal-dim text-sm">
          No brief yet. Enter a symbol above and click RUN to generate one.
        </div>
      )}

      {!isLoading && brief && (
        <div
          className="text-sm leading-relaxed
                     [&_h1]:text-lg [&_h1]:font-bold [&_h1]:text-terminal-green [&_h1]:mb-2 [&_h1]:mt-4
                     [&_h2]:text-base [&_h2]:font-bold [&_h2]:text-terminal-green [&_h2]:mb-2 [&_h2]:mt-4
                     [&_h3]:text-sm [&_h3]:font-bold [&_h3]:text-terminal-text [&_h3]:mb-1 [&_h3]:mt-3
                     [&_p]:mb-3 [&_p]:text-terminal-text
                     [&_strong]:text-terminal-amber [&_strong]:font-bold
                     [&_ul]:list-disc [&_ul]:pl-5 [&_ul]:mb-3 [&_ul]:space-y-1
                     [&_li]:text-terminal-text
                     [&_hr]:border-terminal-border [&_hr]:my-4
                     [&_em]:text-terminal-dim [&_em]:italic"
        >
          <ReactMarkdown>{brief}</ReactMarkdown>
        </div>
      )}
    </div>
  );
}