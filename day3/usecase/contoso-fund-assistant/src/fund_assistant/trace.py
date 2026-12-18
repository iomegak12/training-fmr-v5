"""Print what an agent did: each tool call, a preview of each tool result, and the final answer."""

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage


def _text(content) -> str:
    if isinstance(content, list):
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


def show_trace(result, max_chars: int = 500) -> None:
    for msg in result["messages"]:
        if isinstance(msg, HumanMessage):
            print(f"USER: {msg.content}\n")
        elif isinstance(msg, AIMessage) and msg.tool_calls:
            for call in msg.tool_calls:
                print(f"AGENT -> {call['name']}({call['args']})")
        elif isinstance(msg, ToolMessage):
            text = _text(msg.content)
            print(f"   <- {msg.name}: {len(text)} chars\n      " + text[:max_chars].replace("\n", "\n      ")
                  + (" ..." if len(text) > max_chars else "") + "\n")
        elif isinstance(msg, AIMessage):
            print("\nFINAL ANSWER:\n" + _text(msg.content))
