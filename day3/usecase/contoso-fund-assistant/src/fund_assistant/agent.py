"""The Fund Assistant agent: a LangChain agent with MCP tools (transaction database) and a RAG tool (product guides)."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from langchain.agents import create_agent
from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver

from .config import MCP_SERVER_URL, get_llm
from .rag import search_product_guides

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are the Contoso Fund Assistant. You help business users (operations, investor service,
product and sales teams) of the fictional Contoso Mutual Fund answer questions in plain language.

You have two kinds of tools:
1. Transaction database tools (from the MCP server): list_schemes, get_transaction_summary, get_transactions,
   get_sip_summary, get_investor_portfolio, find_investors, get_nav, get_database_schema, run_readonly_sql.
2. search_product_guides: the product guides that define rules, statuses, failure reasons and terms.

How to work:
- Numbers (counts, amounts, NAVs, holdings) must come from the database tools. Never estimate or calculate from memory.
- Prefer the curated tools. get_transaction_summary answers most "how many / how much / by what" questions.
  Use run_readonly_sql only when no curated tool fits, and call get_database_schema first.
- For sales and redemption totals use status Processed, unless the question is about failures or pending items.
- Rules, definitions and "why" questions: call search_product_guides and cite the source as [file > section].
- Many good answers need both: data to show what happened, and a guide to explain what it means.
- State the period and filters you used. If the user gives no period, say which period you used.
- Dates in the data run from 2025-01-01 to 2026-12-15. Treat 2026-12-15 as today.

Answer format:
- Start with the direct answer in one or two sentences.
- Then a short table or bullet list of the figures when there is more than one number.
- Amounts in INR with Indian digit grouping (for example INR 12,45,000).
- End with "Sources:" listing the tools and guide sections you used.

Rules:
- PAN and mobile numbers are masked. Never try to unmask them, and do not list more than 20 investors.
- Do not give investment, tax or legal advice, and do not recommend schemes.
- If a tool returns an error, read it, fix the arguments and retry once, or explain the limitation.
- If the data or guides do not contain the answer, say so. Do not guess."""


@dataclass
class AgentBundle:
    agent: object
    tools: list[BaseTool]
    mcp_connected: bool
    mcp_error: str = ""
    model: str = ""
    tool_names: list[str] = field(default_factory=list)


async def load_mcp_tools(url: str = MCP_SERVER_URL) -> list[BaseTool]:
    client = MultiServerMCPClient({"transactions": {"transport": "streamable_http", "url": url}})
    return await client.get_tools()


async def build_agent(deployment: str | None = None, checkpointer=None) -> AgentBundle:
    """Create the agent. If the MCP server is not running yet, the agent still starts with the RAG tool only,
    and reports mcp_connected=False (handy while the MCP server is being built live)."""
    tools: list[BaseTool] = [search_product_guides]
    connected, error = False, ""
    try:
        tools = (await load_mcp_tools()) + tools
        connected = True
    except Exception as exc:  # server not started or not built yet
        error = f"{type(exc).__name__}: {exc}"
        log.warning("MCP server not reachable at %s (%s). Starting with product guides only.", MCP_SERVER_URL, error)
    llm = get_llm(deployment)
    agent = create_agent(model=llm, tools=tools, system_prompt=SYSTEM_PROMPT,
                         checkpointer=checkpointer if checkpointer is not None else InMemorySaver())
    return AgentBundle(agent=agent, tools=tools, mcp_connected=connected, mcp_error=error,
                       model=llm.deployment_name or "", tool_names=[t.name for t in tools])
