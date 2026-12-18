// Small client for the Fund Assistant API. Vite proxies /api to http://127.0.0.1:8000.

export async function getHealth() {
  const res = await fetch("/api/health");
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return res.json();
}

export async function getTools() {
  const res = await fetch("/api/tools");
  return res.ok ? res.json() : [];
}

export async function reloadAgent() {
  const res = await fetch("/api/reload", { method: "POST" });
  return res.json();
}

/**
 * Send a question and receive Server-Sent Events as they happen.
 * onEvent(type, data) is called for: start, tool_call, tool_result, answer, error, done.
 */
export async function streamChat(message, threadId, onEvent) {
  const res = await fetch("/api/chat/stream", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, thread_id: threadId }),
  });
  if (!res.ok || !res.body) throw new Error(`Chat request failed: ${res.status}`);

  const reader = res.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    let sep;
    while ((sep = buffer.indexOf("\n\n")) >= 0) {
      const block = buffer.slice(0, sep);
      buffer = buffer.slice(sep + 2);
      let type = "message";
      let data = "";
      for (const line of block.split("\n")) {
        if (line.startsWith("event:")) type = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (data) onEvent(type, JSON.parse(data));
    }
  }
}
