"""Validation for the run_readonly_sql tool.

The database login is read-only and every query runs in a READ ONLY transaction, so a bad
statement cannot change data. This guard is the first layer: it rejects anything that is not
a single SELECT (or WITH ... SELECT) statement, and it caps the number of rows returned.
"""

from __future__ import annotations

import re

FORBIDDEN = re.compile(
    r"\b(INSERT|UPDATE|DELETE|MERGE|UPSERT|DROP|ALTER|CREATE|TRUNCATE|GRANT|REVOKE|COPY|CALL|DO|EXECUTE|"
    r"PREPARE|DEALLOCATE|VACUUM|ANALYZE|CLUSTER|REINDEX|SET|RESET|LOCK|COMMENT|LISTEN|NOTIFY|"
    r"PG_SLEEP|PG_READ_FILE|PG_READ_BINARY_FILE|PG_LS_DIR|LO_IMPORT|LO_EXPORT|DBLINK|PG_TERMINATE_BACKEND)\b",
    re.IGNORECASE,
)


class UnsafeSQLError(ValueError):
    """Raised when a statement is not a single, read-only SELECT."""


def validate_readonly_sql(sql: str, max_rows: int = 200) -> str:
    """Return a safe, row-limited version of `sql`, or raise UnsafeSQLError explaining why not."""
    if not sql or not sql.strip():
        raise UnsafeSQLError("Empty SQL. Send one SELECT statement.")
    text = sql.strip().rstrip(";").strip()
    if "--" in text or "/*" in text:
        raise UnsafeSQLError("SQL comments are not allowed. Remove '--' and '/* */' comments.")
    if ";" in text:
        raise UnsafeSQLError("Only one statement is allowed. Remove the extra ';' and the second statement.")
    if not re.match(r"^(SELECT|WITH)\b", text, re.IGNORECASE):
        raise UnsafeSQLError("Only SELECT queries (optionally starting with WITH) are allowed.")
    match = FORBIDDEN.search(text)
    if match:
        raise UnsafeSQLError(f"Keyword '{match.group(0).upper()}' is not allowed in a read-only query.")
    return f"SELECT * FROM ({text}) AS readonly_query LIMIT {int(max_rows)}"
