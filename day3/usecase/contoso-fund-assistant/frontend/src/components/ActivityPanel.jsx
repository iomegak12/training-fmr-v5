import { useState } from "react";

function ToolCallCard({ call }) {
  const [open, setOpen] = useState(false);
  const kind = call.name === "search_product_guides" ? "RAG" : "MCP";
  return (
    <div className={`card ${call.status}`}>
      <div className="card-head" onClick={() => setOpen(!open)}>
        <span className={`badge ${kind.toLowerCase()}`}>{kind}</span>
        <strong>{call.name}</strong>
        <span className="status">{call.status === "running" ? "running…" : call.status}</span>
      </div>
      <pre className="args">{JSON.stringify(call.args, null, 2)}</pre>
      {call.preview && (
        <button className="link" onClick={() => setOpen(!open)}>
          {open ? "Hide result" : "Show result"}
        </button>
      )}
      {open && call.preview && <pre className="result">{call.preview}</pre>}
    </div>
  );
}

export default function ActivityPanel({ activity, tools, busy }) {
  return (
    <aside className="activity">
      <h2>Agent activity</h2>
      <p className="hint">Every tool the agent calls appears here, with its arguments and result.</p>
      {activity.length === 0 && !busy && <p className="empty">No tool calls yet.</p>}
      {activity.map((c) => (
        <ToolCallCard key={c.id} call={c} />
      ))}
      <h3>Available tools ({tools.length})</h3>
      <ul className="tool-list">
        {tools.map((t) => (
          <li key={t.name} title={t.description}>
            <span className={`dot ${t.name === "search_product_guides" ? "rag" : "mcp"}`} />
            {t.name}
          </li>
        ))}
      </ul>
    </aside>
  );
}
