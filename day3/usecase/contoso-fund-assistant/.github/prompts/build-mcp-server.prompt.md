---
name: build-mcp-server
description: Build one step of the Contoso transactions MCP server from the implementation plan
argument-hint: step number, 1 to 6
agent: agent
---

You are building the Contoso transactions MCP server in `src/fund_mcp/`.

Follow [the implementation plan](../../docs/copilot/02-mcp-server-implementation-plan.md) exactly. Do **step ${input:step:1}** of section 8 only.

1. Read the plan sections the step needs. Do not redesign anything.
2. Create or edit only the files that step names.
3. Run the step's checkpoint command in the terminal.
4. If it fails, fix the code and run it again, up to 3 times.
5. Finish with a short summary: files changed, checkpoint result, anything I must do.
