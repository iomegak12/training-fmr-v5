"""Contoso Mutual Fund transactions MCP server (reference solution).

Exposes the PostgreSQL transaction database to AI agents over MCP Streamable HTTP.

    uv run fund-mcp-server            # serves http://127.0.0.1:8001/mcp

Design:
  * Curated tools first: each answers a common business question with a fixed, parameterised query.
  * One guarded escape hatch, run_readonly_sql, for questions the curated tools cannot answer.
  * Read-only everywhere: read-only database login, READ ONLY transactions, statement timeout,
    SQL validation and a row cap.
"""

from __future__ import annotations

from datetime import date
from typing import Annotated, Literal

from mcp.server.fastmcp import FastMCP
from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse

from . import db
from .config import MAX_ROWS, MCP_HOST, MCP_PORT
from .sql_guard import validate_readonly_sql

SCHEME_CODES = ("CBEF", "CSDF", "CBAF", "CTSF")
TXN_TYPES = ("PURCHASE", "SIP", "REDEMPTION", "SWITCH_IN", "SWITCH_OUT")
STATUSES = ("Processed", "Pending", "Failed", "Rejected")

mcp = FastMCP(
    "contoso-transactions",
    instructions=(
        "Read-only access to the fictional Contoso Mutual Fund transaction database "
        "(4 schemes, investors, folios, SIP registrations, transactions from 1 Jan 2025 to 15 Dec 2026). "
        "Prefer the curated tools. Use run_readonly_sql only when no curated tool fits, and call "
        "get_database_schema first. Amounts are INR. Sales and redemption totals should use status 'Processed'."
    ),
    host=MCP_HOST,
    port=MCP_PORT,
    stateless_http=True,
)


# ---------------------------------------------------------------- validation helpers

def _scheme(code: str | None) -> str | None:
    if code in (None, ""):
        return None
    c = code.strip().upper()
    if c not in SCHEME_CODES:
        raise ValueError(f"Unknown scheme_code '{code}'. Valid codes: {', '.join(SCHEME_CODES)}. Call list_schemes for names.")
    return c


def _date(value: str | None, name: str) -> date | None:
    if value in (None, ""):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError(f"{name} must be a date in YYYY-MM-DD format, got '{value}'.") from None


def _choice(value: str | None, allowed: tuple[str, ...], name: str) -> str | None:
    if value in (None, ""):
        return None
    for a in allowed:
        if value.strip().lower() == a.lower():
            return a
    raise ValueError(f"{name} must be one of {', '.join(allowed)}, got '{value}'.")


def _limit(limit: int) -> int:
    return max(1, min(int(limit), MAX_ROWS))


# ---------------------------------------------------------------- tools

@mcp.tool()
def get_database_schema() -> dict:
    """Describe the database: every table and view, its columns, data types and meaning.
    Call this before writing SQL for run_readonly_sql."""
    columns = db.query(
        """
        SELECT c.table_name, c.column_name, c.data_type, c.is_nullable
        FROM information_schema.columns c
        WHERE c.table_schema = 'public'
        ORDER BY c.table_name, c.ordinal_position
        """
    )
    comments = db.query(
        """
        SELECT c.relname AS table_name, obj_description(c.oid) AS description
        FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
        WHERE n.nspname = 'public' AND c.relkind IN ('r', 'v')
        """
    )
    tables: dict[str, dict] = {}
    for row in comments:
        tables[row["table_name"]] = {"description": row["description"] or "", "columns": []}
    for col in columns:
        tables.setdefault(col["table_name"], {"description": "", "columns": []})["columns"].append(
            f"{col['column_name']} ({col['data_type']}{', nullable' if col['is_nullable'] == 'YES' else ''})"
        )
    return {
        "tables": tables,
        "notes": [
            "Amounts are INR. For REDEMPTION, amount is the net payout; gross = amount + exit_load_amount.",
            "Use status = 'Processed' for sales and redemption totals.",
            "New money (gross sales) = PURCHASE + SIP. Switches are not new money.",
            "Join transactions.sip_id to sip_registrations for sponsor_bank and mandate_type.",
            "v_transaction_details already joins transactions with folio, scheme, investor, branch and distributor.",
            "Data covers 2025-01-01 to 2026-12-15.",
        ],
    }


@mcp.tool()
def list_schemes() -> list[dict]:
    """List the four Contoso Mutual Fund schemes with their codes, names, categories, exit load and lock-in rules."""
    return db.query(
        "SELECT scheme_code, scheme_name, category, riskometer, exit_load_pct, exit_load_days, lock_in_years, "
        "min_lumpsum, min_sip_monthly, ter_regular_pct, ter_direct_pct FROM schemes ORDER BY scheme_code"
    )


@mcp.tool()
def find_investors(
    name: Annotated[str, Field(description="Part of the investor's name, case-insensitive. Empty for any.")] = "",
    city: Annotated[str, Field(description="Investor city, for example Pune. Empty for any.")] = "",
    limit: Annotated[int, Field(description="Maximum rows, 1 to 200.")] = 20,
) -> list[dict]:
    """Find investors by part of their name and/or city. Returns investor_id, masked PAN, city, risk profile,
    KYC status and number of folios. Use the investor_id with get_investor_portfolio or get_transactions."""
    if not name.strip() and not city.strip():
        raise ValueError("Give at least a name fragment or a city.")
    return db.query(
        """
        SELECT i.investor_id, i.full_name, i.pan_masked, i.city, i.risk_profile, i.kyc_status,
               i.investor_since, COUNT(f.folio_no) AS folios
        FROM investors i LEFT JOIN folios f ON f.investor_id = i.investor_id
        WHERE (%(name)s = '' OR i.full_name ILIKE '%%' || %(name)s || '%%')
          AND (%(city)s = '' OR i.city ILIKE %(city)s)
        GROUP BY i.investor_id
        ORDER BY i.full_name
        LIMIT %(limit)s
        """,
        {"name": name.strip(), "city": city.strip(), "limit": _limit(limit)},
    )


@mcp.tool()
def get_investor_portfolio(
    investor_id: Annotated[str, Field(description="Investor ID, for example INV100042.")],
) -> dict:
    """Return one investor's profile and holdings: for each folio the scheme, plan, units held,
    latest NAV, current value, net amount invested, and any SIP registrations."""
    inv = db.query(
        "SELECT investor_id, full_name, pan_masked, city, state, risk_profile, kyc_status, investor_since "
        "FROM investors WHERE investor_id = %(id)s",
        {"id": investor_id.strip().upper()},
    )
    if not inv:
        raise ValueError(f"No investor with investor_id '{investor_id}'. Use find_investors to look it up.")
    holdings = db.query(
        """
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
               ROUND(COALESCE(u.units_held, 0), 4) AS units_held,
               l.nav AS latest_nav, l.nav_date AS latest_nav_date,
               ROUND(COALESCE(u.units_held, 0) * l.nav, 2) AS current_value,
               ROUND(COALESCE(u.net_invested, 0), 2) AS net_invested
        FROM folios f
        JOIN schemes s ON s.scheme_code = f.scheme_code
        JOIN latest l ON l.scheme_code = f.scheme_code AND l.plan = f.plan
        LEFT JOIN units u ON u.folio_no = f.folio_no
        WHERE f.investor_id = %(id)s
        ORDER BY f.folio_no
        """,
        {"id": inv[0]["investor_id"]},
    )
    sips = db.query(
        """
        SELECT r.sip_id, r.folio_no, f.scheme_code, r.monthly_amount, r.sip_day, r.start_date, r.end_date,
               r.mandate_type, r.sponsor_bank, r.status
        FROM sip_registrations r JOIN folios f ON f.folio_no = r.folio_no
        WHERE f.investor_id = %(id)s ORDER BY r.sip_id
        """,
        {"id": inv[0]["investor_id"]},
    )
    total = round(sum(h["current_value"] or 0 for h in holdings), 2)
    return {"investor": inv[0], "holdings": holdings, "total_current_value": total, "sips": sips}


@mcp.tool()
def get_transactions(
    investor_id: Annotated[str, Field(description="Filter by investor ID. Empty for all.")] = "",
    folio_no: Annotated[str, Field(description="Filter by folio number. Empty for all.")] = "",
    scheme_code: Annotated[str, Field(description="CBEF, CSDF, CBAF or CTSF. Empty for all.")] = "",
    txn_type: Annotated[str, Field(description="PURCHASE, SIP, REDEMPTION, SWITCH_IN or SWITCH_OUT. Empty for all.")] = "",
    status: Annotated[str, Field(description="Processed, Pending, Failed or Rejected. Empty for all.")] = "",
    from_date: Annotated[str, Field(description="Start date YYYY-MM-DD, inclusive. Empty for no limit.")] = "",
    to_date: Annotated[str, Field(description="End date YYYY-MM-DD, inclusive. Empty for no limit.")] = "",
    limit: Annotated[int, Field(description="Maximum rows to return, 1 to 200. Newest first.")] = 50,
) -> dict:
    """List individual transactions that match the filters, newest first, with the total number of matches.
    Use get_transaction_summary instead when the question asks for totals or counts."""
    params = {
        "investor_id": investor_id.strip().upper() or None,
        "folio_no": folio_no.strip().upper() or None,
        "scheme_code": _scheme(scheme_code),
        "txn_type": _choice(txn_type, TXN_TYPES, "txn_type"),
        "status": _choice(status, STATUSES, "status"),
        "from_date": _date(from_date, "from_date"),
        "to_date": _date(to_date, "to_date"),
        "limit": _limit(limit),
    }
    where = """
        WHERE (%(investor_id)s::text IS NULL OR investor_id = %(investor_id)s)
          AND (%(folio_no)s::text IS NULL OR folio_no = %(folio_no)s)
          AND (%(scheme_code)s::text IS NULL OR scheme_code = %(scheme_code)s)
          AND (%(txn_type)s::text IS NULL OR txn_type = %(txn_type)s)
          AND (%(status)s::text IS NULL OR status = %(status)s)
          AND (%(from_date)s::date IS NULL OR txn_date >= %(from_date)s)
          AND (%(to_date)s::date IS NULL OR txn_date <= %(to_date)s)
    """
    total = db.query(f"SELECT COUNT(*) AS n FROM v_transaction_details {where}", params)[0]["n"]
    rows = db.query(
        f"""
        SELECT txn_id, txn_date, nav_date, txn_type, status, failure_reason, amount, units, nav, exit_load_amount,
               channel, payment_mode, folio_no, scheme_code, plan, investor_id, investor_name, sip_id
        FROM v_transaction_details {where}
        ORDER BY txn_date DESC, txn_id DESC
        LIMIT %(limit)s
        """,
        params,
    )
    return {"total_matches": total, "returned": len(rows), "transactions": rows}


GROUP_COLUMNS = {
    "scheme": "v.scheme_code",
    "txn_type": "v.txn_type",
    "status": "v.status",
    "channel": "v.channel",
    "payment_mode": "v.payment_mode",
    "month": "to_char(v.txn_date, 'YYYY-MM')",
    "date": "v.txn_date::text",
    "region": "v.region",
    "branch_city": "v.branch_city",
    "failure_reason": "COALESCE(v.failure_reason, '(none)')",
    "sponsor_bank": "COALESCE(r.sponsor_bank, '(not a SIP)')",
    "plan": "v.plan",
}


@mcp.tool()
def get_transaction_summary(
    group_by: Annotated[
        Literal["scheme", "txn_type", "status", "channel", "payment_mode", "month", "date", "region",
                "branch_city", "failure_reason", "sponsor_bank", "plan"],
        Field(description="Dimension to group by."),
    ],
    scheme_code: Annotated[str, Field(description="CBEF, CSDF, CBAF or CTSF. Empty for all.")] = "",
    txn_type: Annotated[str, Field(description="PURCHASE, SIP, REDEMPTION, SWITCH_IN or SWITCH_OUT. Empty for all.")] = "",
    status: Annotated[str, Field(description="Processed, Pending, Failed or Rejected. Empty for all statuses.")] = "",
    from_date: Annotated[str, Field(description="Start date YYYY-MM-DD, inclusive. Empty for no limit.")] = "",
    to_date: Annotated[str, Field(description="End date YYYY-MM-DD, inclusive. Empty for no limit.")] = "",
) -> dict:
    """Count transactions and total their amounts, grouped by one dimension (scheme, type, status, channel,
    payment mode, month, date, region, branch city, failure reason, sponsor bank or plan), with optional filters.
    Best tool for questions like 'how much SIP money came in per month' or 'why did SIPs fail last month'."""
    column = GROUP_COLUMNS[group_by]
    params = {
        "scheme_code": _scheme(scheme_code),
        "txn_type": _choice(txn_type, TXN_TYPES, "txn_type"),
        "status": _choice(status, STATUSES, "status"),
        "from_date": _date(from_date, "from_date"),
        "to_date": _date(to_date, "to_date"),
    }
    rows = db.query(
        f"""
        SELECT {column} AS {group_by},
               COUNT(*) AS txn_count,
               ROUND(SUM(v.amount), 2) AS total_amount,
               ROUND(SUM(v.exit_load_amount), 2) AS total_exit_load
        FROM v_transaction_details v
        LEFT JOIN sip_registrations r ON r.sip_id = v.sip_id
        WHERE (%(scheme_code)s::text IS NULL OR v.scheme_code = %(scheme_code)s)
          AND (%(txn_type)s::text IS NULL OR v.txn_type = %(txn_type)s)
          AND (%(status)s::text IS NULL OR v.status = %(status)s)
          AND (%(from_date)s::date IS NULL OR v.txn_date >= %(from_date)s)
          AND (%(to_date)s::date IS NULL OR v.txn_date <= %(to_date)s)
        GROUP BY 1
        ORDER BY {"1" if group_by in ("month", "date") else "total_amount DESC NULLS LAST"}
        LIMIT {MAX_ROWS}
        """,
        params,
    )
    return {"group_by": group_by, "filters": {k: str(v) for k, v in params.items() if v}, "rows": rows}


@mcp.tool()
def get_sip_summary(
    group_by: Annotated[
        Literal["scheme", "status", "mandate_type", "sponsor_bank", "sip_day"],
        Field(description="Dimension to group SIP registrations by."),
    ] = "scheme",
    status: Annotated[str, Field(description="Active, Paused, Cancelled or Completed. Empty for all.")] = "",
) -> dict:
    """Summarise SIP registrations: number of SIPs and the monthly SIP book (sum of monthly amounts),
    grouped by scheme, status, mandate type, sponsor bank or SIP day."""
    column = {"scheme": "f.scheme_code", "status": "r.status", "mandate_type": "r.mandate_type",
              "sponsor_bank": "r.sponsor_bank", "sip_day": "r.sip_day::text"}[group_by]
    st = _choice(status, ("Active", "Paused", "Cancelled", "Completed"), "status")
    rows = db.query(
        f"""
        SELECT {column} AS {group_by}, COUNT(*) AS sip_count, ROUND(SUM(r.monthly_amount), 2) AS monthly_book
        FROM sip_registrations r JOIN folios f ON f.folio_no = r.folio_no
        WHERE (%(status)s::text IS NULL OR r.status = %(status)s)
        GROUP BY 1 ORDER BY monthly_book DESC
        """,
        {"status": st},
    )
    return {"group_by": group_by, "status_filter": st or "all", "rows": rows}


@mcp.tool()
def get_nav(
    scheme_code: Annotated[str, Field(description="CBEF, CSDF, CBAF or CTSF.")],
    plan: Annotated[str, Field(description="Regular or Direct.")] = "Regular",
    on_date: Annotated[str, Field(description="Date YYYY-MM-DD. Empty for the latest NAV. "
                                              "On a holiday or weekend the previous business day's NAV is returned.")] = "",
) -> dict:
    """Return the Growth-option NAV of a scheme and plan on a date (or the latest)."""
    code = _scheme(scheme_code)
    if not code:
        raise ValueError("scheme_code is required.")
    p = _choice(plan, ("Regular", "Direct"), "plan") or "Regular"
    d = _date(on_date, "on_date")
    rows = db.query(
        """
        SELECT scheme_code, plan, nav_date, nav FROM nav_history
        WHERE scheme_code = %(c)s AND plan = %(p)s AND (%(d)s::date IS NULL OR nav_date <= %(d)s)
        ORDER BY nav_date DESC LIMIT 1
        """,
        {"c": code, "p": p, "d": d},
    )
    if not rows:
        raise ValueError(f"No NAV on or before {on_date} for {code} {p}. Data starts on 2025-01-01.")
    return rows[0]


@mcp.tool()
def run_readonly_sql(
    sql: Annotated[str, Field(description="One PostgreSQL SELECT statement (WITH is allowed). No comments, no semicolons.")],
) -> dict:
    """Run one read-only SELECT statement for questions that the other tools cannot answer.
    Call get_database_schema first. Results are capped at 200 rows. Statements that modify data,
    contain several statements or use comments are rejected."""
    safe_sql = validate_readonly_sql(sql, MAX_ROWS)
    rows = db.query(safe_sql)
    return {"row_count": len(rows), "rows": rows, "note": f"Capped at {MAX_ROWS} rows."}


# ---------------------------------------------------------------- health check and entry point

@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> JSONResponse:
    try:
        n = db.query("SELECT COUNT(*) AS n FROM transactions")[0]["n"]
        return JSONResponse({"status": "ok", "transactions": n})
    except Exception as exc:  # report, do not crash
        return JSONResponse({"status": "error", "detail": str(exc)}, status_code=503)


def main() -> None:
    print(f"Contoso transactions MCP server on http://{MCP_HOST}:{MCP_PORT}/mcp  (health: /health)")
    mcp.run(transport="streamable-http")


if __name__ == "__main__":
    main()
