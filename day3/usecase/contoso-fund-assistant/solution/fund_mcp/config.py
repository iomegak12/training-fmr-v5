"""Settings for the MCP server, read from environment variables (or a .env file in the repo root)."""

import os

from dotenv import load_dotenv

load_dotenv()

# Read-only login created by db/init/03_readonly_role.sql. Never use the admin login here.
DATABASE_URL = os.environ.get(
    "MCP_DATABASE_URL", "postgresql://mcp_reader:mcp_reader_pw@localhost:5433/fundsdb"
)
MCP_HOST = os.environ.get("MCP_HOST", "127.0.0.1")
MCP_PORT = int(os.environ.get("MCP_PORT", "8001"))
MAX_ROWS = int(os.environ.get("MCP_MAX_ROWS", "200"))
STATEMENT_TIMEOUT_MS = int(os.environ.get("MCP_STATEMENT_TIMEOUT_MS", "5000"))
