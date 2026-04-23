import { useState } from "react";
import "./Auth.css";

const API = "http://localhost:8000";

export default function AuthPage({ onAuth }) {
  const [mode,     setMode]     = useState("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error,    setError]    = useState("");
  const [loading,  setLoading]  = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");

    if (!username.trim() || !password.trim()) {
      setError("Please fill in both fields.");
      return;
    }
    if (mode === "register" && password.length < 6) {
      setError("Password must be at least 6 characters.");
      return;
    }

    setLoading(true);
    try {
      const url = mode === "login" ? `${API}/api/login/` : `${API}/api/register/`;
      const res = await fetch(url, {
        method:  "POST",
        headers: { "Content-Type": "application/json" },
        body:    JSON.stringify({ username, password }),
      });
      const data = await res.json();

      if (!res.ok) {
        setError(data.error || "Something went wrong.");
        return;
      }

      if (mode === "register") {
        // Registration successful — switch to login, do NOT store token yet
        setMode("login");
        setUsername("");
        setPassword("");
        setError("");
        return;
      }

      // Login successful — NOW store token and enter the app
      localStorage.setItem("token",    data.token);
      localStorage.setItem("username", data.user.username);
      onAuth(data.user.username, data.token);

    } catch {
      setError("Cannot reach the server. Is Django running on port 8000?");
    } finally {
      setLoading(false);
    }
  }

  function onKey(e) {
    if (e.key === "Enter") handleSubmit(e);
  }

  function switchMode() {
    setMode(mode === "login" ? "register" : "login");
    setError("");
    setUsername("");
    setPassword("");
  }

  return (
    <div className="auth-page">
      <div className="auth-journal">

        {/* Top bar */}
        <div className="auth-topbar">
          <span className="auth-brand">Taskly</span>
          <button className="auth-switch" onClick={switchMode}>
            {mode === "login" ? "create account" : "sign in instead"}
          </button>
        </div>

        {/* Hero */}
        <div className="auth-rule" />
        <h1 className="auth-title">
          {mode === "login"
            ? <><span>Welcome</span><br /><em>back.</em></>
            : <><span>Create</span><br /><em>account.</em></>}
        </h1>
        <p className="auth-sub">
          {mode === "login" ? "sign in to your list" : "join to start your list"}
        </p>

        {/* Form */}
        <div className="auth-form">
          {error && <p className="auth-error">{error}</p>}

          <div className="auth-field">
            <label className="auth-label">Username</label>
            <input
              className="auth-input"
              type="text"
              placeholder="your name"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              onKeyDown={onKey}
              autoFocus
            />
          </div>

          <div className="auth-field">
            <label className="auth-label">Password</label>
            <input
              className="auth-input"
              type="password"
              placeholder={mode === "register" ? "min. 6 characters" : "••••••"}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              onKeyDown={onKey}
            />
          </div>

          <div className="auth-actions">
            <button className="auth-btn" onClick={handleSubmit} disabled={loading}>
              {loading ? "..." : mode === "login" ? "Sign in" : "Register"}
            </button>
            <button className="auth-ghost" onClick={switchMode}>
              {mode === "login" ? "Register instead" : "I have an account"}
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}