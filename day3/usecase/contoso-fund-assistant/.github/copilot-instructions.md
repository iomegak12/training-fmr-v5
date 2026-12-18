# Repository instructions for GitHub Copilot

This repository is a training use case: the Contoso Fund Assistant. All data is fictional.

## Stack
- Python 3.12 managed with **uv**. Never use pip. Run everything with `uv run ...`. Add packages with `uv add`.
- PostgreSQL 16 in Docker (`docker compose up -d`), host port **5433**, database `fundsdb`.
- MCP server: `src/fund_mcp/`, Python MCP SDK (`mcp.server.fastmcp.FastMCP`), Streamable HTTP on port 8001, path `/mcp`.
- Agent and REST API: `src/fund_assistant/` (LangChain `create_agent`, FastAPI). Azure OpenAI only, never the public OpenAI API.
- Front end: `frontend/`, React + Vite, JavaScript (not TypeScript).

## Rules
- The MCP server is strictly read-only. Use the `mcp_reader` login, parameterised SQL, READ ONLY transactions and the SQL guard. Never build SQL from user input with f-strings.
- Secrets come from `.env` or environment variables. Never hard-code keys or print them.
- Every MCP tool needs a docstring that says when to use it, and `Annotated[..., Field(description=...)]` arguments.
- Keep changes inside the files the current task names. Do not edit `tests/`, `db/`, `data/` or `pyproject.toml` unless asked.
- After each change, run the checkpoint command from `docs/copilot/02-mcp-server-implementation-plan.md` and fix failures before moving on.
