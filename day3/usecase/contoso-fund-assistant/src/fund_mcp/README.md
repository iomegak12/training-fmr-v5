# src/fund_mcp: built live in class

This package is intentionally empty. During the Day 3 use case, the trainer builds the MCP server here with VS Code Copilot Chat (agent mode), following:

- the plan: `docs/copilot/02-mcp-server-implementation-plan.md`
- the prompts: `docs/copilot/03-mcp-server-build-prompts.md`

Done means `uv run pytest -q` passes and `uv run fund-mcp-server` serves http://127.0.0.1:8001/mcp.

Want the finished server straight away? Run `uv run python scripts/use_solution.py`. It copies the reference solution from `solution/fund_mcp/`.
