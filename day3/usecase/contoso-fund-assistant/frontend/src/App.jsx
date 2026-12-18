import { useEffect, useRef, useState } from "react";
import { getHealth, getTools, reloadAgent, streamChat } from "./api.js";
import ChatMessage from "./components/ChatMessage.jsx";
import ActivityPanel from "./components/ActivityPanel.jsx";
import StatusBar from "./components/StatusBar.jsx";

const SAMPLE_QUESTIONS = [
  "Why did so many SIP instalments fail on 5 November 2026?",
  "How much new money came in through SIPs each month in 2026?",
  "Which scheme had the most redemptions in March 2026, and is that unusual?",
  "How many ELSS redemptions were rejected, and why?",
  "What is our active SIP book by sponsor bank?",
  "Show the portfolio of investor INV100042.",
];

export default function App() {
  const [health, setHealth] = useState(null);
  const [tools, setTools] = useState([]);
  const [messages, setMessages] = useState([]); // {role, text, toolCalls}
  const [activity, setActivity] = useState([]); // tool calls of the current/last turn
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [threadId, setThreadId] = useState(null);
  const endRef = useRef(null);

  async function refresh() {
    try {
      setHealth(await getHealth());
      setTools(await getTools());
    } catch {
      setHealth({ api: "down" });
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, activity]);

  async function reconnect() {
    await reloadAgent();
    await refresh();
  }

  async function ask(question) {
    const q = question.trim();
    if (!q || busy) return;
    setInput("");
    setBusy(true);
    setActivity([]);
    setMessages((m) => [...m, { role: "user", text: q }]);
    const calls = [];
    let answer = "";
    try {
      await streamChat(q, threadId, (type, data) => {
        if (type === "start") setThreadId(data.thread_id);
        if (type === "tool_call") {
          calls.push({ ...data, status: "running" });
          setActivity([...calls]);
        }
        if (type === "tool_result") {
          const c = calls.find((x) => x.id === data.id);
          if (c) Object.assign(c, { status: data.is_error ? "error" : "done", preview: data.preview });
          setActivity([...calls]);
        }
        if (type === "answer") answer = data.text;
        if (type === "error") answer = `**Error:** ${data.detail}`;
      });
    } catch (err) {
      answer = `**Error:** ${err.message}. Is the API running on port 8000?`;
    }
    setMessages((m) => [...m, { role: "assistant", text: answer || "(no answer)", toolCalls: [...calls] }]);
    setBusy(false);
  }

  function newConversation() {
    setMessages([]);
    setActivity([]);
    setThreadId(null);
  }

  return (
    <div className="layout">
      <header className="header">
        <div>
          <h1>Contoso Fund Assistant</h1>
          <p className="subtitle">Ask about transactions, SIPs and product rules in plain language. Fictional data.</p>
        </div>
        <StatusBar health={health} onReconnect={reconnect} onNew={newConversation} />
      </header>

      <main className="chat">
        {messages.length === 0 && (
          <div className="welcome">
            <p>Try one of these:</p>
            <div className="chips">
              {SAMPLE_QUESTIONS.map((q) => (
                <button key={q} className="chip" onClick={() => ask(q)} disabled={busy}>
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
        {messages.map((m, i) => (
          <ChatMessage key={i} message={m} />
        ))}
        {busy && <div className="thinking">The agent is working… see the activity panel →</div>}
        <div ref={endRef} />
        <form
          className="composer"
          onSubmit={(e) => {
            e.preventDefault();
            ask(input);
          }}
        >
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask a question, for example: How much exit load did we collect in 2026?"
            disabled={busy}
          />
          <button type="submit" disabled={busy || !input.trim()}>
            Ask
          </button>
        </form>
      </main>

      <ActivityPanel activity={activity} tools={tools} busy={busy} />
    </div>
  );
}
