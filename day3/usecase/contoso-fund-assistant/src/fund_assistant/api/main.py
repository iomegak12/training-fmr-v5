"""Fund Assistant REST API (FastAPI).

    uv run fund-api                    # http://127.0.0.1:8000, docs at /docs

Endpoints
  GET  /api/health        API, MCP server and RAG index status
  GET  /api/tools         tools the agent can use
  POST /api/reload        reconnect to the MCP server (after it has been started or rebuilt)
  POST /api/chat          one question, full answer with the tool calls made
  POST /api/chat/stream   same, streamed as Server-Sent Events: tool_call, tool_result, answer, done
  GET  /api/guides/search plain RAG search over the product guides (no LLM)
"""

from __future__ import annotations

import json
import uuid
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver
from pydantic import BaseModel, Field

from .. import config
from ..agent import AgentBundle, build_agent
from ..rag import index_size, search_guides

STATE: dict = {"bundle": None, "checkpointer": InMemorySaver()}


async def _load() -> AgentBundle:
    STATE["bundle"] = await build_agent(checkpointer=STATE["checkpointer"])
    return STATE["bundle"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    await _load()
    yield


app = FastAPI(title="Contoso Fund Assistant API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, examples=["Why did SIP instalments fail on 5 November 2026?"])
    thread_id: str | None = Field(None, description="Send the thread_id from the previous answer to continue a conversation.")


class ToolCall(BaseModel):
    name: str
    args: dict
    result_preview: str = ""


class ChatResponse(BaseModel):
    thread_id: str
    answer: str
    tool_calls: list[ToolCall]
    model: str


def _bundle() -> AgentBundle:
    if STATE["bundle"] is None:
        raise HTTPException(503, "Agent is not ready.")
    return STATE["bundle"]


def _text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):  # content blocks
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in content)
    return str(content)


@app.get("/api/health")
async def health():
    b = STATE["bundle"]
    return {
        "api": "ok",
        "model": b.model if b else config.CHAT_DEPLOYMENT,
        "mcp_server_url": config.MCP_SERVER_URL,
        "mcp_connected": bool(b and b.mcp_connected),
        "mcp_error": b.mcp_error if b else "",
        "rag_chunks": index_size(),
    }


@app.get("/api/tools")
async def tools():
    return [{"name": t.name, "description": (t.description or "").strip().split("\n")[0]} for t in _bundle().tools]


@app.post("/api/reload")
async def reload():
    b = await _load()
    return {"mcp_connected": b.mcp_connected, "tools": b.tool_names, "mcp_error": b.mcp_error}


@app.get("/api/guides/search")
async def guides_search(q: str, k: int = 4, scheme_code: str = ""):
    docs = search_guides(q, k=k, scheme_code=scheme_code)
    return [{"source": d.metadata["source"], "section": d.metadata["section"], "text": d.page_content} for d in docs]


@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    b = _bundle()
    thread_id = req.thread_id or str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}
    before = len((await b.agent.aget_state(cfg)).values.get("messages", [])) if req.thread_id else 0
    result = await b.agent.ainvoke({"messages": [HumanMessage(req.message)]}, cfg)
    new_messages = result["messages"][before:]
    results = {m.tool_call_id: _text(m.content) for m in new_messages if isinstance(m, ToolMessage)}
    calls = [
        ToolCall(name=c["name"], args=c["args"], result_preview=results.get(c["id"], "")[:800])
        for m in new_messages if isinstance(m, AIMessage) for c in m.tool_calls
    ]
    return ChatResponse(thread_id=thread_id, answer=_text(result["messages"][-1].content), tool_calls=calls, model=b.model)


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data, default=str)}\n\n"


@app.post("/api/chat/stream")
async def chat_stream(req: ChatRequest):
    b = _bundle()
    thread_id = req.thread_id or str(uuid.uuid4())
    cfg = {"configurable": {"thread_id": thread_id}, "recursion_limit": 25}

    async def events():
        yield _sse("start", {"thread_id": thread_id, "model": b.model})
        answer = ""
        try:
            async for update in b.agent.astream({"messages": [HumanMessage(req.message)]}, cfg, stream_mode="updates"):
                for node in update.values():
                    for m in (node or {}).get("messages", []):
                        if isinstance(m, AIMessage) and m.tool_calls:
                            for c in m.tool_calls:
                                yield _sse("tool_call", {"id": c["id"], "name": c["name"], "args": c["args"]})
                        elif isinstance(m, ToolMessage):
                            yield _sse("tool_result", {"id": m.tool_call_id, "name": m.name,
                                                       "preview": _text(m.content)[:800],
                                                       "is_error": getattr(m, "status", "") == "error"})
                        elif isinstance(m, AIMessage):
                            answer = _text(m.content)
            yield _sse("answer", {"text": answer})
        except Exception as exc:
            yield _sse("error", {"detail": f"{type(exc).__name__}: {exc}"})
        yield _sse("done", {"thread_id": thread_id})

    return StreamingResponse(events(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


def run() -> None:
    uvicorn.run("fund_assistant.api.main:app", host=config.API_HOST, port=config.API_PORT, reload=False)


if __name__ == "__main__":
    run()
