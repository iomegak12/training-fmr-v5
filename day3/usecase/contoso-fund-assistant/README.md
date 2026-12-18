# Contoso Fund Assistant

**Day 3 use case: AI-assisted software engineering, end to end.**

Business users ask questions about mutual fund transactions in plain language. A LangChain agent answers by combining:

- **MCP tools** that query a PostgreSQL transaction database (read-only), and
- **RAG** over hand-written product guides that explain the rules.

The agent runs behind a **FastAPI** REST service, and a **React** chat UI shows every tool the agent calls.

> All data, names and documents are fictional. Nothing here is investment, tax or legal advice.

```mermaid
flowchart LR
    UI["React UI (Vite)<br/>localhost:5173"] -->|"/api/chat/stream (SSE)"| API["FastAPI agent service<br/>localhost:8000"]
    API --> AG["LangChain agent<br/>Azure OpenAI gpt-5.4-mini"]
    AG -->|"MCP over HTTP"| MCP["MCP server<br/>localhost:8001/mcp"]
    AG -->|"search_product_guides"| RAG["Chroma index<br/>product guides"]
    MCP -->|"read-only login"| DB[("PostgreSQL 16<br/>Docker, port 5433")]
    VS["VS Code Copilot Chat"] -.->|"same MCP server"| MCP
```

## What is prebuilt and what is built live

| Part | Status | Where |
|---|---|---|
| Transaction database, schema and data generator | Prebuilt | `db/`, `scripts/generate_data.py`, `data/seed/` |
| Product guides (7 hand-written documents) | Prebuilt | `data/product-guides/` |
| RAG index and search tool | Prebuilt | `src/fund_assistant/rag.py`, `scripts/build_index.py` |
| LangChain agent | Prebuilt | `src/fund_assistant/agent.py` |
| FastAPI service | Prebuilt | `src/fund_assistant/api/main.py` |
| React UI | Prebuilt | `frontend/` |
| Concepts notebook | Prebuilt | `notebooks/01-fund-assistant-concepts.ipynb` |
| Acceptance tests for the MCP server | Prebuilt | `tests/` |
| **MCP server** | **Built live with VS Code Copilot Chat** from a plan and prompts | `src/fund_mcp/` (empty), plan and prompts in `docs/copilot/` |
| MCP server reference solution | Prebuilt fallback | `solution/fund_mcp/`, copy with `scripts/use_solution.py` |

## Prerequisites

- Python 3.12 is installed by uv automatically. Install **uv**: https://docs.astral.sh/uv/getting-started/installation/
- **Docker Desktop** (for PostgreSQL)
- **Node.js 20+** (for the React UI)
- An **Azure OpenAI** resource with a chat deployment (`gpt-5.4-mini`) and an embedding deployment (`text-embedding-3-small`)
- VS Code. For the live build: see `docs/copilot/01-setup-vscode-byok-azure-openai.md`

## Quick start

Run from the repository root. Commands are the same in PowerShell and in a macOS/Linux terminal unless shown.

```bash
# 1. Configuration
cp .env.example .env            # PowerShell: Copy-Item .env.example .env
#    then edit .env: AZURE_OPENAI_ENDPOINT and AZURE_OPENAI_API_KEY

# 2. Database (loads the data automatically on first start)
docker compose up -d
docker compose ps               # wait until "healthy"

# 3. Python environment
uv sync

# 4. Product guide index (once, and again whenever a guide changes)
uv run python scripts/build_index.py

# 5. MCP server: build it live (docs/copilot/), or use the reference solution
uv run python scripts/use_solution.py
uv run pytest -q                # 29 tests should pass
```

Then start three terminals:

| Terminal | Command | URL |
|---|---|---|
| 1. MCP server | `uv run fund-mcp-server` | http://127.0.0.1:8001/mcp (health: `/health`) |
| 2. Agent API | `uv run fund-api` | http://127.0.0.1:8000/docs |
| 3. React UI | `cd frontend`, `npm install` (first time), `npm run dev` | http://localhost:5173 |

Concepts notebook: `uv run jupyter lab notebooks/01-fund-assistant-concepts.ipynb`, or open it in VS Code and select the `.venv` interpreter.

## Try these questions

- Why did so many SIP instalments fail on 5 November 2026?
- How much new money came in through SIPs each month in 2026?
- Which scheme had the most redemptions in March 2026, and is that unusual?
- How many ELSS redemptions were rejected, and why?
- What is our active SIP book by sponsor bank?
- Show the portfolio of investor INV100042.
- Which 5 branch cities had the highest SIP failure rate in 2026?

## The data

`scripts/generate_data.py` creates a deterministic data set (seed 42): 4 schemes, about 1,200 investors, 1,900 folios, 1,300 SIP registrations and 21,000 transactions from 1 January 2025 to 15 December 2026. NAVs for 1 to 15 December 2026 match the Day 2 notebooks exactly. Built-in stories:

| Story | Where to look |
|---|---|
| 5 Nov 2026: SIP instalments through Coastal Bank failed with "Sponsor bank file rejected" | `transactions` + `sip_registrations.sponsor_bank` |
| ELSS (CTSF) redemptions inside the 3-year lock-in are Rejected | `transactions.failure_reason = 'Units under lock-in'` |
| March 2026: quarter-end spike in CSDF redemptions | `transactions` by month and scheme |
| A few transactions from 14 and 15 Dec 2026 are still Pending | `transactions.status` |

Regenerate with a different size: `uv run python scripts/generate_data.py --investors 3000`, then reload with `docker compose down -v` and `docker compose up -d`.

## Repository layout

```
.github/copilot-instructions.md   repository rules Copilot follows
.github/prompts/                  /build-mcp-server prompt file
.vscode/mcp.json                  registers the MCP server with VS Code Chat
data/product-guides/              7 hand-written product guides (RAG source)
data/reference/                   Day 2 fund master and NAV anchor values
data/seed/                        generated CSV files loaded into PostgreSQL
db/init/                          schema, seed load, read-only role
docs/copilot/                     BYOK setup, MCP implementation plan, live-build prompts
frontend/                         React + Vite (JavaScript) chat UI
notebooks/                        concepts tour notebook
scripts/                          data generator, index builder, solution helpers
solution/fund_mcp/                reference MCP server
src/fund_assistant/               config, RAG, agent, FastAPI
src/fund_mcp/                     MCP server (built live)
tests/                            acceptance tests for the MCP server
```

## Configuration

All settings are in `.env` (see `.env.example`). Key ones:

| Variable | Default | Notes |
|---|---|---|
| `AZURE_OPENAI_CHAT_DEPLOYMENT` | `gpt-5.4-mini` | Set to `gpt-6.3-astra` for the showcase run, or use `SHOWCASE_DEPLOYMENT` in the notebook |
| `AZURE_OPENAI_REASONING_EFFORT` | `low` | Leave empty for a deployment that does not support reasoning effort |
| `MCP_DATABASE_URL` | read-only `mcp_reader` login on port 5433 | Never point it at the admin login |
| `MCP_SERVER_URL` | `http://127.0.0.1:8001/mcp` | Used by the agent and the notebook |

## Troubleshooting

| Symptom | Fix |
|---|---|
| UI shows **MCP not connected** | Start the MCP server, then select **Reconnect MCP** |
| UI shows **Guides: 0 chunks** | Run `uv run python scripts/build_index.py` |
| `PoolTimeout` / connection refused from the MCP server | `docker compose up -d`; the database is on host port **5433** |
| Port 5433, 8000, 8001 or 5173 in use | Change it in `.env` (and `docker-compose.yml` / `frontend/vite.config.js`) |
| `Unsupported parameter: reasoning_effort` | Set `AZURE_OPENAI_REASONING_EFFORT=` (empty) for that deployment |
| Data changes not visible | `docker compose down -v` then `docker compose up -d` (the init scripts run only on an empty volume) |
