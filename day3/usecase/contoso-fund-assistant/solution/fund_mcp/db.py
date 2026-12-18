"""Database access: a small connection pool and helpers that return JSON-friendly rows."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from .config import DATABASE_URL, STATEMENT_TIMEOUT_MS

_pool: ConnectionPool | None = None


def get_pool() -> ConnectionPool:
    """Create the pool on first use, so importing the module never needs a running database."""
    global _pool
    if _pool is None:
        _pool = ConnectionPool(
            DATABASE_URL,
            min_size=1,
            max_size=5,
            kwargs={"row_factory": dict_row, "autocommit": False},
            open=True,
            timeout=5,  # fail fast with a clear error when PostgreSQL is not running
        )
    return _pool


def _jsonable(value: Any) -> Any:
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def query(sql: str, params: dict | tuple | None = None) -> list[dict[str, Any]]:
    """Run one read-only query and return rows as plain dicts (Decimal -> float, date -> ISO string).

    Every query runs inside a READ ONLY transaction with a statement timeout, even though the
    database login is already read-only. Defence in depth.
    """
    with get_pool().connection() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
                cur.execute(f"SET LOCAL statement_timeout = {int(STATEMENT_TIMEOUT_MS)}")
                cur.execute(sql, params)
                rows = cur.fetchall() if cur.description else []
    return [{k: _jsonable(v) for k, v in row.items()} for row in rows]
