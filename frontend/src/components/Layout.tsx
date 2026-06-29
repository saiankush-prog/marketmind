// frontend/src/components/Layout.tsx

import { LogOut } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import { Activity } from "lucide-react";

interface LayoutProps {
  children: React.ReactNode;
}

export default function Layout({ children }: LayoutProps) {
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const interval = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(interval);
  }, []);
  const { user, logout } = useAuth();
const navigate = useNavigate();

function handleLogout() {
  logout();
  navigate("/");
}

  return (
    <div className="min-h-screen bg-terminal-bg text-terminal-text font-mono">
      {/* Header bar */}
      <header className="border-b border-terminal-border bg-terminal-panel px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <Activity className="text-terminal-green" size={20} />
          <h1 className="text-lg font-bold tracking-wider">
            MARKET<span className="text-terminal-green">MIND</span>
          </h1>
          <span className="text-terminal-dim text-xs">
            v0.1.0 — Autonomous Research Terminal
          </span>
        </div>
       <div className="flex items-center gap-4">
  <div className="text-terminal-dim text-sm">
    {time.toLocaleTimeString()} UTC{" "}
    {(-time.getTimezoneOffset() / 60).toString().padStart(2, "0")}
  </div>
  {user && (
    <div className="flex items-center gap-2 border-l border-terminal-border pl-4">
      <span className="text-terminal-dim text-sm">{user.email}</span>
      <button
        onClick={handleLogout}
        className="text-terminal-dim hover:text-terminal-red transition-colors"
        title="Log out"
      >
        <LogOut size={16} />
      </button>
    </div>
  )}
</div>
      </header>

      {/* Main content area — populated by whatever pages/panels pass in */}
      <main className="p-4">{children}</main>
    </div>
  );
}