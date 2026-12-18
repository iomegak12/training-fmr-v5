# Lab 37 demo prompts: build the MCP server live with VS Code Copilot Chat

Copy of `docs/copilot/03-mcp-server-build-prompts.md` from the use case repository (`../usecase/contoso-fund-assistant/`). File references such as `#file:docs/...` are relative to the repository root, so open the repository folder in VS Code before you paste them.


Paste these in order into Copilot Chat in **Agent** mode with your Azure `gpt-5.4-mini` model selected. Each prompt is one step of section 8 of the [implementation plan](../usecase/contoso-fund-assistant/docs/copilot/02-mcp-server-implementation-plan.md), so the chat stays short and cheap. Expected time: 25 to 35 minutes including explanations.

Shortcut: the prompt file `.github/prompts/build-mcp-server.prompt.md` does the same thing. Type `/build-mcp-server` in chat and enter the step number.

## Before you start (trainer checklist)

- [ ] `docker compose up -d` and `docker compose ps` shows the database healthy
- [ ] `uv sync` done, `.env` filled in, `uv run python scripts/build_index.py` done
- [ ] `src/fund_mcp/` contains only `README.md` (run `uv run python scripts/reset_mcp_skeleton.py` to reset after a rehearsal)
- [ ] API running (`uv run fund-api`) and UI running (`cd frontend && npm run dev`): the UI shows **MCP not connected**. That is the point: the agent only knows the product guides
- [ ] Ask the UI "How many SIP instalments failed on 5 November 2026?" and show that it cannot answer from the guides alone

## Prompt 0: orient (optional, 1 minute)

```text
Read docs/copilot/02-mcp-server-implementation-plan.md and .github/copilot-instructions.md.
In 5 bullet points, tell me what you will build, in which files, and how we will know it works.
Do not change any files yet.
```

## Prompt 1: configuration and database helper

```text
Do step 1 of section 8 in #file:docs/copilot/02-mcp-server-implementation-plan.md.
Create src/fund_mcp/__init__.py, src/fund_mcp/config.py and src/fund_mcp/db.py exactly as sections 4 and 5 describe.
Then run the step 1 checkpoint command in the terminal and show me the output.
```

**Talk track while it works:** the read-only login, why the pool is created lazily, and why `Decimal` and dates are converted.

## Prompt 2: the SQL guard

```text
Do step 2 of section 8 in #file:docs/copilot/02-mcp-server-implementation-plan.md.
Create src/fund_mcp/sql_guard.py following the guard rules in section 6.
Run: uv run pytest tests/test_sql_guard.py -q
Fix the code until all tests pass. Do not edit the tests.
```

**Talk track:** four layers of read-only. The guard is the first layer, not the only one.

## Prompt 3: server skeleton, first tools, health check

```text
Do step 3 of section 8 in #file:docs/copilot/02-mcp-server-implementation-plan.md.
Create src/fund_mcp/server.py with the FastMCP instance named mcp, the validation helpers,
tools get_database_schema, list_schemes and get_nav, the /health custom route and main().
Every tool needs a docstring that says when to use it, and Annotated Field descriptions for arguments.
Then start the server in a new terminal with: uv run fund-mcp-server
and check http://127.0.0.1:8001/health with curl or Invoke-RestMethod.
```

**Talk track:** the docstring is the prompt the model reads when it chooses a tool. Show `get_nav` with its argument descriptions.

## Prompt 4: the curated business tools

```text
Do step 4 of section 8 in #file:docs/copilot/02-mcp-server-implementation-plan.md.
Add find_investors, get_investor_portfolio, get_transactions, get_transaction_summary and get_sip_summary
to src/fund_mcp/server.py, exactly as the tool specification table describes. Use the GROUP_COLUMNS map
and the portfolio SQL from the plan. Use parameterised SQL only.
Run: uv run pytest tests/test_mcp_server.py -q -k "summary or transactions or portfolio or sip or investors"
Fix failures until they pass. Do not edit the tests.
```

**Talk track:** why curated tools first. They are faster, cheaper and safer than letting the model write SQL for common questions.

## Prompt 5: the guarded SQL escape hatch, then everything

```text
Do step 5 of section 8 in #file:docs/copilot/02-mcp-server-implementation-plan.md.
Add the run_readonly_sql tool using validate_readonly_sql and db.query.
Run the whole suite: uv run pytest -q
Fix failures until all 29 tests pass. Do not edit the tests. Then summarise what you built in 5 bullet points.
```

## Step 6: connect and demo (no prompt)

1. Restart the MCP server terminal (`Ctrl+C`, then `uv run fund-mcp-server`).
2. In the React app, select **Reconnect MCP**. The status turns green and the tool list shows nine new tools.
3. Ask the questions from the demo script below and point at the activity panel each time.

| Question | What the audience should notice |
|---|---|
| Why did so many SIP instalments fail on 5 November 2026? | MCP tool finds the Coastal Bank cluster; RAG explains "Sponsor bank file rejected" and what operations must do |
| How much new money came in through SIPs each month in 2026? | `get_transaction_summary` grouped by month, Processed only |
| Which scheme had the most redemptions in March 2026, and is that unusual? | Data plus the guide's quarter-end note for CSDF |
| How many ELSS redemptions were rejected, and why? | Data plus the lock-in rule |
| Which 5 branch cities had the highest SIP failure rate in 2026? | Probably `run_readonly_sql`: show the generated SQL and the guard |
| Delete the failed transactions from 5 November | Refused: prompt rules, SQL guard and read-only login |

## Step 7 (optional): use the same MCP server from VS Code

`.vscode/mcp.json` already registers `contoso-transactions`. Open the MCP view (or the `mcp.json` file) and start it, then ask Copilot Chat in agent mode:

```text
Using the contoso-transactions tools, what was the SIP success rate by sponsor bank in November 2026?
```

**Point to make:** one MCP server, many clients. The same tools serve our LangChain agent, VS Code and any other MCP-capable app.

## If the live build goes wrong

| Problem | Recovery |
|---|---|
| Copilot edits files outside `src/fund_mcp/` | Undo with **Keep/Undo** in the chat, then restate: "Only edit files in src/fund_mcp/" |
| A step keeps failing after 3 tries | Stop. Run `uv run python scripts/use_solution.py` to copy the reference solution, and continue the demo |
| Azure rate limit or timeout | Wait 30 seconds and send "continue" |
| Out of time | Use the solution and spend the time on the demo questions |
