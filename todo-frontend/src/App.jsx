import { useState, useEffect } from "react";
import AuthPage from "./Authpage.jsx";
import "./App.css";

const BASE = "http://localhost:8000";

export default function App() {
  const [token,    setToken]    = useState(() => localStorage.getItem("token")    || "");
  const [username, setUsername] = useState(() => localStorage.getItem("username") || "Hannah");

  const [title,       setTitle]       = useState("");
  const [description, setDescription] = useState("");
  const [lists,       setLists]       = useState([]);
  const [editingId,   setEditingId]   = useState(null);
  const [editTitle,   setEditTitle]   = useState("");
  const [editDesc,    setEditDesc]    = useState("");
  const [adding,      setAdding]      = useState(false);

  // ── Auth ──────────────────────────────────
  function handleAuth(uname, tok) {
    setUsername(uname);
    setToken(tok);
  }

  async function handleLogout() {
    try {
      await fetch(`${BASE}/api/logout/`, {
        method:  "POST",
        headers: { Authorization: `Token ${token}` },
      });
    } catch (_) {}
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    setToken("");
    setLists([]);
  }

  // ── Helpers ───────────────────────────────
  function headers() {
    const h = { "Content-Type": "application/json" };
    if (token) h["Authorization"] = `Token ${token}`;
    return h;
  }

  // ── Todos (using ViewSet router URLs) ─────
  async function getData() {
    try {
      const res    = await fetch(`${BASE}/todolists/`, { headers: headers() });
      const result = await res.json();
      // DRF ModelViewSet returns array directly (or paginated object)
      setLists(Array.isArray(result) ? result : result.results || []);
    } catch (err) {
      console.error(err);
    }
  }

  async function sendData(e) {
    e.preventDefault();
    try {
      await fetch(`${BASE}/todolists/`, {
        method:  "POST",
        headers: headers(),
        body:    JSON.stringify({ title, description, status: false }),
      });
      setTitle(""); setDescription(""); setAdding(false);
      getData();
    } catch (err) { console.error(err); }
  }

  async function deleteTodo(id) {
    try {
      // ViewSet uses DELETE method at /todolists/<id>/
      await fetch(`${BASE}/todolists/${id}/`, {
        method:  "DELETE",
        headers: headers(),
      });
      getData();
    } catch (err) { console.error(err); }
  }

  async function updateTodo(id, updatedData) {
    try {
      await fetch(`${BASE}/todolists/${id}/`, {
        method:  "PATCH",          // PATCH for partial update (status toggle, etc.)
        headers: headers(),
        body:    JSON.stringify(updatedData),
      });
      getData();
      setEditingId(null);
    } catch (err) { console.error(err); }
  }

  function startEditing(todo) {
    setEditingId(todo.id);
    setEditTitle(todo.title);
    setEditDesc(todo.description || "");
  }

  function handleTitleKeyDown(e) {
    if (e.key === "Enter"  && title.trim()) sendData(e);
    if (e.key === "Escape") { setAdding(false); setTitle(""); setDescription(""); }
  }

  function handleEditKeyDown(e, id) {
    if (e.key === "Enter"  && editTitle.trim()) updateTodo(id, { title: editTitle, description: editDesc });
    if (e.key === "Escape") setEditingId(null);
  }

  const isTouchDevice = typeof window !== "undefined" && window.matchMedia("(hover: none)").matches;

  useEffect(() => { getData(); }, [token]);

  // ── Gate: show auth if no token ──────────
  if (!token) return <AuthPage onAuth={handleAuth} />;

  const done  = lists.filter((t) => t.status).length;
  const total = lists.length;
  const pct   = total ? Math.round((done / total) * 100) : 0;

  const today = new Date().toLocaleDateString("en-US", {
    weekday: "long", month: "long", day: "numeric",
  });

  return (
    <div className="page">
      <div className="paper-texture" />
      <div className="journal">

        {/* Top bar */}
        <div className="topbar">
          <span className="topbar-date">{today}</span>
          <div style={{ display: "flex", alignItems: "center", gap: "16px" }}>
            {total > 0 && <span className="topbar-count">{done}/{total}</span>}
            <button className="logout-btn" onClick={handleLogout}>
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" />
                <polyline points="16 17 21 12 16 7" />
                <line x1="21" y1="12" x2="9" y2="12" />
              </svg>
              <span>sign out</span>
            </button>
          </div>
        </div>

        {/* Hero */}
        <div className="hero">
          <div className="hero-rule" />
          <h1 className="hero-name">{username}'s</h1>
          <div className="hero-bottom">
            <p className="hero-sub">to-do list</p>
            <div className="hero-progress-wrap">
              {total > 0 && (
                <>
                  <div className="hero-progress-track">
                    <div className="hero-progress-fill" style={{ width: `${pct}%` }} />
                  </div>
                  <span className="hero-progress-pct">{pct}%</span>
                </>
              )}
            </div>
          </div>
        </div>

        {/* Task list */}
        <ul className="task-list">
          {lists.length === 0 && (
            <li className="task-empty">
              <span className="task-empty-line" />
              <p>Begin your list.</p>
            </li>
          )}

          {lists.map((todo, i) => (
            <li
              key={todo.id}
              className={`task-row ${todo.status ? "task-row--done" : ""}`}
              style={{ animationDelay: `${i * 50}ms` }}
            >
              {editingId === todo.id ? (
                <div className="task-edit">
                  <input
                    className="edit-input"
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    onKeyDown={(e) => handleEditKeyDown(e, todo.id)}
                    placeholder="Task title"
                    autoFocus
                  />
                  <input
                    className="edit-input edit-input--note"
                    value={editDesc}
                    onChange={(e) => setEditDesc(e.target.value)}
                    placeholder="Note"
                  />
                  <div className="edit-actions">
                    <button className="btn-save" onClick={() => updateTodo(todo.id, { title: editTitle, description: editDesc })}>Save</button>
                    <button className="btn-discard" onClick={() => setEditingId(null)}>Discard</button>
                  </div>
                </div>
              ) : (
                <>
                  <span className="task-num">{String(i + 1).padStart(2, "0")}</span>
                  <button
                    className={`task-circle ${todo.status ? "task-circle--done" : ""}`}
                    onClick={() => updateTodo(todo.id, { status: !todo.status })}
                    aria-label="Toggle"
                  >
                    {todo.status && (
                      <svg width="8" height="6" viewBox="0 0 8 6" fill="none">
                        <path d="M1 3L3 5L7 1" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
                      </svg>
                    )}
                  </button>
                  <div className="task-text">
                    <span className="task-title">{todo.title}</span>
                    {todo.description && <span className="task-note">{todo.description}</span>}
                  </div>
                  <div className={`task-actions ${isTouchDevice ? "task-actions--always" : ""}`}>
                    <button className="task-act" onClick={() => startEditing(todo)} title="Edit">
                      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                        <path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7" />
                        <path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z" />
                      </svg>
                    </button>
                    <button className="task-act task-act--del" onClick={() => deleteTodo(todo.id)} title="Delete">
                      <svg width="11" height="11" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
                        <polyline points="3 6 5 6 21 6" />
                        <path d="M19 6l-1 14H6L5 6" />
                        <path d="M10 11v6M14 11v6" />
                        <path d="M9 6V4h6v2" />
                      </svg>
                    </button>
                  </div>
                </>
              )}
            </li>
          ))}
        </ul>

        {/* Add task */}
        <div className="add-area">
          {!adding ? (
            <button className="add-trigger" onClick={() => setAdding(true)}>
              <span className="add-trigger-plus">+</span>
              <span>add a task</span>
            </button>
          ) : (
            <div className="add-form animate-rise">
              <input
                className="add-input"
                placeholder="What needs to be done?"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                onKeyDown={handleTitleKeyDown}
                autoFocus
              />
              <input
                className="add-input add-input--note"
                placeholder="Note (optional)"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
              />
              <div className="add-form-actions">
                <button className="btn-save" onClick={sendData} disabled={!title.trim()}>Add</button>
                <button className="btn-discard" onClick={() => { setAdding(false); setTitle(""); setDescription(""); }}>Cancel</button>
              </div>
            </div>
          )}
        </div>

        <div className="journal-footer">
          {total > 0
            ? done === total ? "all complete." : `${total - done} task${total - done !== 1 ? "s" : ""} remaining.`
            : "nothing yet."}
        </div>

      </div>
    </div>
  );
}