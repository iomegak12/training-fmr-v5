-- Loads the generated CSV files from data/seed (mounted at /seed in the container).
-- Re-generate them with: uv run python scripts/generate_data.py

COPY schemes           FROM '/seed/schemes.csv'           WITH (FORMAT csv, HEADER true);
COPY nav_history       FROM '/seed/nav_history.csv'       WITH (FORMAT csv, HEADER true);
COPY branches          FROM '/seed/branches.csv'          WITH (FORMAT csv, HEADER true);
COPY distributors      FROM '/seed/distributors.csv'      WITH (FORMAT csv, HEADER true);
COPY investors         FROM '/seed/investors.csv'         WITH (FORMAT csv, HEADER true);
COPY folios            FROM '/seed/folios.csv'            WITH (FORMAT csv, HEADER true);
COPY sip_registrations FROM '/seed/sip_registrations.csv' WITH (FORMAT csv, HEADER true);
COPY transactions      FROM '/seed/transactions.csv'      WITH (FORMAT csv, HEADER true);

ANALYZE;
