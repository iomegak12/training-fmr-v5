export default function StatusBar({ health, onReconnect, onNew }) {
  if (!health) return <div className="statusbar">Checking…</div>;
  if (health.api !== "ok") return <div className="statusbar"><span className="pill bad">API offline</span></div>;
  return (
    <div className="statusbar">
      <span className="pill">Model: {health.model}</span>
      <span className={`pill ${health.mcp_connected ? "ok" : "bad"}`}>
        MCP {health.mcp_connected ? "connected" : "not connected"}
      </span>
      <span className={`pill ${health.rag_chunks > 0 ? "ok" : "bad"}`}>Guides: {health.rag_chunks} chunks</span>
      {!health.mcp_connected && (
        <button className="small" onClick={onReconnect} title={health.mcp_error}>
          Reconnect MCP
        </button>
      )}
      <button className="small" onClick={onNew}>New conversation</button>
    </div>
  );
}
