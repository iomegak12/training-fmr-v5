import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function ChatMessage({ message }) {
  const { role, text, toolCalls = [] } = message;
  return (
    <div className={`msg ${role}`}>
      <div className="bubble">
        {role === "assistant" ? <ReactMarkdown remarkPlugins={[remarkGfm]}>{text}</ReactMarkdown> : text}
      </div>
      {role === "assistant" && toolCalls.length > 0 && (
        <div className="used-tools">
          Tools used:{" "}
          {toolCalls.map((c) => (
            <span key={c.id} className={`tool-tag ${c.name === "search_product_guides" ? "rag" : "mcp"}`}>
              {c.name}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
