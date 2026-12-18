-- A read-only login for the MCP server. The MCP server must never be able to change data,
-- even if a generated SQL statement tries to.

CREATE ROLE mcp_reader LOGIN PASSWORD 'mcp_reader_pw';
GRANT CONNECT ON DATABASE fundsdb TO mcp_reader;
GRANT USAGE ON SCHEMA public TO mcp_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO mcp_reader;
ALTER ROLE mcp_reader SET default_transaction_read_only = on;
ALTER ROLE mcp_reader SET statement_timeout = '5s';
