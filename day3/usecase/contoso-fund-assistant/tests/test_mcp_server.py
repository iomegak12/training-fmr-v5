"""Acceptance tests for the MCP server. They need PostgreSQL running (docker compose up -d).

The live-built server passes when:  uv run pytest -q
"""

import json

import pytest

from fund_mcp.server import mcp

EXPECTED_TOOLS = {
    "get_database_schema", "list_schemes", "find_investors", "get_investor_portfolio",
    "get_transactions", "get_transaction_summary", "get_sip_summary", "get_nav", "run_readonly_sql",
}


def _payload(result):
    """FastMCP.call_tool returns (content, structured) or content; normalise to Python data."""
    if isinstance(result, tuple):
        content, structured = result
        if structured is not None:
            return structured.get("result", structured)
    else:
        content = result
    return json.loads(content[0].text)


async def call(name, **args):
    return _payload(await mcp.call_tool(name, args))


async def test_tool_list_is_complete():
    names = {t.name for t in await mcp.list_tools()}
    assert EXPECTED_TOOLS <= names, f"missing: {EXPECTED_TOOLS - names}"


async def test_every_tool_has_a_description():
    for t in await mcp.list_tools():
        assert t.description and len(t.description) > 30, t.name


async def test_list_schemes():
    rows = await call("list_schemes")
    assert {r["scheme_code"] for r in rows} == {"CBEF", "CSDF", "CBAF", "CTSF"}


async def test_schema_mentions_core_tables():
    schema = await call("get_database_schema")
    text = json.dumps(schema)
    for table in ("transactions", "folios", "investors", "sip_registrations", "nav_history"):
        assert table in text


async def test_latest_nav_matches_day2_data():
    nav = await call("get_nav", scheme_code="CBEF", plan="Direct")
    assert nav["nav_date"] == "2026-12-15"
    assert abs(nav["nav"] - 93.4220) < 0.0001  # same value as the Day 2 nav_history.csv


async def test_nav_on_weekend_returns_previous_business_day():
    nav = await call("get_nav", scheme_code="CBEF", plan="Regular", on_date="2026-12-06")
    assert nav["nav_date"] == "2026-12-04"


async def test_sponsor_bank_incident_is_visible():
    summary = await call("get_transaction_summary", group_by="sponsor_bank", txn_type="SIP",
                         status="Failed", from_date="2026-11-05", to_date="2026-11-05")
    top = summary["rows"][0]
    assert top["sponsor_bank"] == "Coastal Bank"
    assert top["txn_count"] >= 30


async def test_monthly_summary_is_ordered_by_month():
    summary = await call("get_transaction_summary", group_by="month", txn_type="SIP", status="Processed",
                         from_date="2026-01-01", to_date="2026-06-30")
    months = [r["month"] for r in summary["rows"]]
    assert months == sorted(months) and months[0] == "2026-01" and len(months) == 6


async def test_get_transactions_filters_and_counts():
    result = await call("get_transactions", scheme_code="CTSF", txn_type="REDEMPTION", status="Rejected", limit=5)
    assert result["total_matches"] > 0
    assert result["returned"] <= 5
    assert all(t["failure_reason"] == "Units under lock-in" for t in result["transactions"])


async def test_find_and_portfolio():
    found = await call("find_investors", city="Pune", limit=3)
    assert found and all(r["pan_masked"].startswith("XXXXX") for r in found)
    portfolio = await call("get_investor_portfolio", investor_id=found[0]["investor_id"])
    assert portfolio["investor"]["investor_id"] == found[0]["investor_id"]
    assert "holdings" in portfolio and "total_current_value" in portfolio


async def test_sip_summary():
    result = await call("get_sip_summary", group_by="sponsor_bank", status="Active")
    assert sum(r["sip_count"] for r in result["rows"]) > 0


async def test_readonly_sql_works_and_is_capped():
    result = await call("run_readonly_sql", sql="SELECT txn_id FROM transactions")
    assert result["row_count"] == 200


async def test_readonly_sql_rejects_writes():
    with pytest.raises(Exception):
        await call("run_readonly_sql", sql="DELETE FROM transactions")


async def test_bad_scheme_code_gives_helpful_error():
    with pytest.raises(Exception) as err:
        await call("get_nav", scheme_code="XYZ")
    assert "CBEF" in str(err.value)
