// frontend/src/pages/LoginPage.tsx

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Activity, AlertCircle, Loader2 } from "lucide-react";
import { login as loginApi } from "../api";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const { login } = useAuth();
  const navigate = useNavigate();

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setIsSubmitting(true);

    try {
      const response = await loginApi(email, password);
      login(response.access_token, response.user);
      navigate("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="min-h-screen bg-terminal-bg text-terminal-text font-mono flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        <Link to="/" className="flex items-center justify-center gap-2 mb-8">
          <Activity className="text-terminal-green" size={22} />
          <span className="text-lg font-bold tracking-wider">
            MARKET<span className="text-terminal-green">MIND</span>
          </span>
        </Link>

        <div className="bg-terminal-panel border border-terminal-border rounded p-6">
          <h1 className="text-lg font-bold mb-1">Log In</h1>
          <p className="text-terminal-dim text-sm mb-5">Access your research dashboard.</p>

          {error && (
            <div className="flex items-center gap-2 bg-terminal-red/10 border border-terminal-red text-terminal-red rounded p-2 mb-4 text-sm">
              <AlertCircle size={14} />
              {error}
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-3">
            <div>
              <label className="text-xs text-terminal-dim block mb-1">Email</label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
                disabled={isSubmitting}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2
                           text-sm focus:outline-none focus:border-terminal-green disabled:opacity-50"
              />
            </div>
            <div>
              <label className="text-xs text-terminal-dim block mb-1">Password</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                disabled={isSubmitting}
                className="w-full bg-terminal-bg border border-terminal-border rounded px-3 py-2
                           text-sm focus:outline-none focus:border-terminal-green disabled:opacity-50"
              />
            </div>
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full flex items-center justify-center gap-2 bg-terminal-green text-terminal-bg
                         font-bold py-2 rounded hover:opacity-90 transition-opacity disabled:opacity-40"
            >
              {isSubmitting ? <Loader2 size={16} className="animate-spin" /> : "LOG IN"}
            </button>
          </form>

          <p className="text-terminal-dim text-xs text-center mt-4">
            Don't have an account?{" "}
            <Link to="/signup" className="text-terminal-green hover:underline">
              Sign up
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
}