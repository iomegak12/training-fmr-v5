"""Unit tests for the SQL guard. No database needed."""

import pytest

from fund_mcp.sql_guard import UnsafeSQLError, validate_readonly_sql


@pytest.mark.parametrize("sql", [
    "SELECT COUNT(*) FROM transactions",
    "select scheme_code, sum(amount) from transactions group by 1;",
    "WITH m AS (SELECT * FROM transactions) SELECT COUNT(*) FROM m",
    "SELECT * FROM transactions ORDER BY txn_date DESC OFFSET 5",
])
def test_accepts_single_select(sql):
    safe = validate_readonly_sql(sql, max_rows=50)
    assert safe.startswith("SELECT * FROM (")
    assert safe.endswith("LIMIT 50")


@pytest.mark.parametrize("sql", [
    "",
    "DELETE FROM transactions",
    "UPDATE investors SET city = 'X'",
    "DROP TABLE transactions",
    "SELECT 1; DROP TABLE transactions",
    "SELECT * FROM transactions -- sneaky",
    "SELECT /* hidden */ 1",
    "SELECT pg_sleep(10)",
    "WITH x AS (DELETE FROM transactions RETURNING *) SELECT * FROM x",
    "COPY transactions TO '/tmp/x.csv'",
    "SET statement_timeout = 0",
])
def test_rejects_unsafe_sql(sql):
    with pytest.raises(UnsafeSQLError):
        validate_readonly_sql(sql)
