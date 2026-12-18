# Implementation plan: Contoso transactions MCP server

This is the plan GitHub Copilot Chat (agent mode) follows to build the MCP server live. It was written ahead of the session, so the live build spends its time on building and testing, not on design discussions.

**Done means:** `uv run pytest -q` passes (29 tests), `uv run fund-mcp-server` serves `http://127.0.0.1:8001/mcp`, and the React app shows "MCP connected" after **Reconnect MCP**.

## 1. Goal

Expose the PostgreSQL transaction database to AI agents as a set of safe, typed MCP tools over Streamable HTTP, so that business users can ask questions in natural language through the Fund Assistant agent, VS Code Copilot Chat, or any other MCP client.

## 2. Constraints

| Constraint | Detail |
|---|---|
| Language and tools | Python 3.12, uv (never pip), packages already in `pyproject.toml`: `mcp`, `psycopg[binary,pool]`, `python-dotenv`, `pydantic` |
| MCP SDK | `from mcp.server.fastmcp import FastMCP`. Transport `streamable-http`, path `/mcp`, `stateless_http=True` |
| Package | `src/fund_mcp/`. Entry point already declared in `pyproject.toml`: `fund-mcp-server = "fund_mcp.server:main"` |
| Read-only | The server must never be able to change data. See section 6 |
| Do not touch | `src/fund_assistant/`, `frontend/`, `db/`, `data/`, `tests/`, `pyproject.toml` |
| Style | Type hints, docstrings on every tool (the docstring is what the model reads), no print statements except the start-up line |

## 3. Files to create

| File | Responsibility |
|---|---|
| `src/fund_mcp/__init__.py` | Package marker with a one-line docstring |
| `src/fund_mcp/config.py` | Read settings from environment variables, after `load_dotenv()` |
| `src/fund_mcp/db.py` | Connection pool and a `query(sql, params)` helper that returns JSON-friendly dicts |
| `src/fund_mcp/sql_guard.py` | `validate_readonly_sql(sql, max_rows)` and `UnsafeSQLError` |
| `src/fund_mcp/server.py` | The `FastMCP` instance named `mcp`, the nine tools, a `/health` route and `main()` |

## 4. Configuration (`config.py`)

| Variable | Default | Use |
|---|---|---|
| `MCP_DATABASE_URL` | `postgresql://mcp_reader:mcp_reader_pw@localhost:5433/fundsdb` | Read-only login |
| `MCP_HOST` | `127.0.0.1` | Bind address |
| `MCP_PORT` | `8001` | Port |
| `MCP_MAX_ROWS` | `200` | Row cap for every tool |
| `MCP_STATEMENT_TIMEOUT_MS` | `5000` | Per-query timeout |

## 5. Database helper (`db.py`)

- `get_pool()` creates a `psycopg_pool.ConnectionPool` lazily on first use (so importing the module never needs a database), with `min_size=1`, `max_size=5`, `timeout=5`, `kwargs={"row_factory": dict_row, "autocommit": False}`.
- `query(sql, params=None) -> list[dict]`:
  1. Take a connection, open a transaction.
  2. Execute `SET TRANSACTION READ ONLY` and `SET LOCAL statement_timeout = <ms>`.
  3. Execute the query with parameters (never build SQL with f-strings from user values).
  4. Convert `Decimal` to `float` and `date`/`datetime` to ISO strings.

## 6. Security: four layers of read-only

| Layer | Where | What it stops |
|---|---|---|
| 1. Curated tools with parameters | `server.py` | SQL injection through tool arguments |
| 2. SQL guard | `sql_guard.py` | Writes, multiple statements, comments and dangerous functions in `run_readonly_sql` |
| 3. READ ONLY transaction + timeout | `db.py` | Anything the guard missed; runaway queries |
| 4. Read-only database login | `db/init/03_readonly_role.sql` (exists) | Everything else |

### SQL guard rules (`validate_readonly_sql(sql, max_rows=200) -> str`)

Raise `UnsafeSQLError` (a `ValueError` subclass) with a helpful message when:

1. The SQL is empty.
2. After stripping whitespace and one trailing `;`, it contains `--` or `/*` (comments).
3. It still contains `;` (more than one statement).
4. It does not start with `SELECT` or `WITH` (case-insensitive).
5. It contains any of these whole words (case-insensitive): INSERT, UPDATE, DELETE, MERGE, UPSERT, DROP, ALTER, CREATE, TRUNCATE, GRANT, REVOKE, COPY, CALL, DO, EXECUTE, PREPARE, DEALLOCATE, VACUUM, ANALYZE, CLUSTER, REINDEX, SET, RESET, LOCK, COMMENT, LISTEN, NOTIFY, PG_SLEEP, PG_READ_FILE, PG_READ_BINARY_FILE, PG_LS_DIR, LO_IMPORT, LO_EXPORT, DBLINK, PG_TERMINATE_BACKEND.

Otherwise return `SELECT * FROM (<sql>) AS readonly_query LIMIT <max_rows>`.

## 7. Server (`server.py`)

```python
mcp = FastMCP("contoso-transactions", instructions="...", host=MCP_HOST, port=MCP_PORT, stateless_http=True)
```

`instructions` tells clients: read-only fictional Contoso data from 2025-01-01 to 2026-12-15; prefer curated tools; call `get_database_schema` before `run_readonly_sql`; amounts in INR; use status `Processed` for sales and redemption totals.

### Validation helpers

- `_scheme(code)`: empty -> `None`; otherwise upper-case and must be one of CBEF, CSDF, CBAF, CTSF. Error message lists the valid codes and suggests `list_schemes`.
- `_date(value, name)`: empty -> `None`; otherwise `date.fromisoformat`, error says "must be a date in YYYY-MM-DD format".
- `_choice(value, allowed, name)`: case-insensitive match, returns the canonical spelling.
- `_limit(n)`: clamp to 1..MAX_ROWS.
- Invalid input raises `ValueError` with a message the model can act on. FastMCP returns it to the client as a tool error.

### Tool specifications

Every tool has a docstring that says **when** to use it, and every argument uses `Annotated[type, Field(description=...)]` so the client sees a clear schema. Empty-string defaults mean "no filter".

| # | Tool | Arguments | Returns | Notes |
|---|---|---|---|---|
| 1 | `get_database_schema()` | none | `{"tables": {name: {"description", "columns": ["col (type, nullable)"]}}, "notes": [...]}` | Columns from `information_schema.columns`; descriptions from `obj_description(pg_class.oid)` for tables and views. Notes: INR; redemption amount is net, gross = amount + exit_load_amount; use Processed for totals; new money = PURCHASE + SIP; join `transactions.sip_id` to `sip_registrations` for `sponsor_bank`; `v_transaction_details` is pre-joined; date range |
| 2 | `list_schemes()` | none | list of scheme rows | Code, name, category, riskometer, exit load, lock-in, minimums, TERs |
| 3 | `find_investors(name="", city="", limit=20)` | name fragment (ILIKE), city (ILIKE exact) | list: investor_id, full_name, pan_masked, city, risk_profile, kyc_status, investor_since, folios (count) | Raise if both name and city are empty |
| 4 | `get_investor_portfolio(investor_id)` | e.g. INV100042 | `{"investor", "holdings", "total_current_value", "sips"}` | See SQL below. Raise if the investor does not exist |
| 5 | `get_transactions(investor_id, folio_no, scheme_code, txn_type, status, from_date, to_date, limit=50)` | all optional | `{"total_matches", "returned", "transactions": [...]}` | From `v_transaction_details`, newest first. Each filter uses the `(%(x)s::text IS NULL OR col = %(x)s)` pattern |
| 6 | `get_transaction_summary(group_by, scheme_code, txn_type, status, from_date, to_date)` | `group_by` is a `Literal` of: scheme, txn_type, status, channel, payment_mode, month, date, region, branch_city, failure_reason, sponsor_bank, plan | `{"group_by", "filters", "rows": [{<group_by>, txn_count, total_amount, total_exit_load}]}` | `FROM v_transaction_details v LEFT JOIN sip_registrations r ON r.sip_id = v.sip_id`. Order by the group for month/date, else by total_amount desc |
| 7 | `get_sip_summary(group_by="scheme", status="")` | group_by: scheme, status, mandate_type, sponsor_bank, sip_day; status: Active, Paused, Cancelled, Completed | `{"group_by", "status_filter", "rows": [{<group_by>, sip_count, monthly_book}]}` | `sip_registrations JOIN folios` |
| 8 | `get_nav(scheme_code, plan="Regular", on_date="")` | | `{"scheme_code", "plan", "nav_date", "nav"}` | Latest NAV on or before `on_date` (weekends return the previous business day) |
| 9 | `run_readonly_sql(sql)` | one SELECT | `{"row_count", "rows", "note"}` | `validate_readonly_sql` first, then `db.query` |

Group-by column map for tool 6 (the key is a fixed `Literal`, so the f-string is safe):

```python
GROUP_COLUMNS = {
    "scheme": "v.scheme_code", "txn_type": "v.txn_type", "status": "v.status", "channel": "v.channel",
    "payment_mode": "v.payment_mode", "month": "to_char(v.txn_date, 'YYYY-MM')", "date": "v.txn_date::text",
    "region": "v.region", "branch_city": "v.branch_city",
    "failure_reason": "COALESCE(v.failure_reason, '(none)')",
    "sponsor_bank": "COALESCE(r.sponsor_bank, '(not a SIP)')", "plan": "v.plan",
}
```

Portfolio SQL for tool 4 (holdings part):

```sql
WITH units AS (
    SELECT t.folio_no,
           SUM(CASE WHEN t.txn_type IN ('PURCHASE','SIP','SWITCH_IN') THEN t.units
                    WHEN t.txn_type IN ('REDEMPTION','SWITCH_OUT') THEN -t.units ELSE 0 END) AS units_held,
           SUM(CASE WHEN t.txn_type IN ('PURCHASE','SIP','SWITCH_IN') THEN t.amount
                    WHEN t.txn_type IN ('REDEMPTION','SWITCH_OUT') THEN -(t.amount + t.exit_load_amount)
                    ELSE 0 END) AS net_invested
    FROM transactions t WHERE t.status = 'Processed' GROUP BY t.folio_no
), latest AS (
    SELECT DISTINCT ON (scheme_code, plan) scheme_code, plan, nav_date, nav
    FROM nav_history ORDER BY scheme_code, plan, nav_date DESC
)
SELECT f.folio_no, f.scheme_code, s.scheme_name, f.plan, f.opened_on,
       ROUND(COALESCE(u.units_held, 0), 4) AS units_held, l.nav AS latest_nav, l.nav_date AS latest_nav_date,
       ROUND(COALESCE(u.units_held, 0) * l.nav, 2) AS current_value, ROUND(COALESCE(u.net_invested, 0), 2) AS net_invested
FROM folios f JOIN schemes s ON s.scheme_code = f.scheme_code
JOIN latest l ON l.scheme_code = f.scheme_code AND l.plan = f.plan
LEFT JOIN units u ON u.folio_no = f.folio_no
WHERE f.investor_id = %(id)s ORDER BY f.folio_no
```

### Health route and entry point

```python
@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse: ...   # {"status": "ok", "transactions": <count>} or 503 with the error

def main() -> None:
    print(f"Contoso transactions MCP server on http://{MCP_HOST}:{MCP_PORT}/mcp  (health: /health)")
    mcp.run(transport="streamable-http")
```

## 8. Build sequence with checkpoints

| Step | Build | Checkpoint |
|---|---|---|
| 1 | `__init__.py`, `config.py`, `db.py` | `uv run python -c "from fund_mcp.db import query; print(query('SELECT COUNT(*) AS n FROM transactions'))"` prints about 21,000 |
| 2 | `sql_guard.py` | `uv run pytest tests/test_sql_guard.py -q` passes (15 tests) |
| 3 | `server.py` with tools 1, 2, 8, the health route and `main()` | `uv run fund-mcp-server`, then open http://127.0.0.1:8001/health |
| 4 | Tools 3 to 7 | `uv run pytest tests/test_mcp_server.py -q -k "summary or transactions or portfolio or sip"` |
| 5 | Tool 9 | `uv run pytest -q` passes (29 tests) |
| 6 | Connect | Restart the server. In the React app select **Reconnect MCP**. Ask: "Why did SIP instalments fail on 5 November 2026?" |
| 7 (optional) | Use it from VS Code | `.vscode/mcp.json` already points at the server. Start it from the MCP view and ask Copilot Chat a data question |

## 9. Acceptance tests (already in `tests/`)

- `test_sql_guard.py`: 4 allowed statements, 11 rejected ones.
- `test_mcp_server.py`: all nine tools exist with descriptions; schemes; schema; latest NAV equals the Day 2 value (CBEF Direct 93.4220 on 2026-12-15); weekend NAV; the 5 November Coastal Bank failure cluster; month ordering; filters; investor search with masked PAN; portfolio; SIP summary; 200-row cap; write rejected; helpful error for a bad scheme code.

## 10. If something goes wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| `PoolTimeout` or connection refused | PostgreSQL not running, or wrong port | `docker compose up -d`; the host port is **5433** |
| `cannot execute ... in a read-only transaction` | A tool tried to write | Expected for writes. For reads, check the SQL |
| Tests fail on `nav_date` type | Dates not converted to strings | Convert in `db.query` |
| Agent says "MCP not connected" | Server started after the API | **Reconnect MCP** in the UI, or `POST /api/reload` |
| Copilot drifts from the plan | Long chat, lost context | Start a new chat and run the prompt for the current step only |

Fallback for the live session: `uv run python scripts/use_solution.py` copies the reference solution into `src/fund_mcp/`.
