"""Copy the reference MCP server from solution/fund_mcp into src/fund_mcp.

    uv run python scripts/use_solution.py

Any existing files in src/fund_mcp are first moved to src/fund_mcp.bak-<timestamp>/.
Use this as the fallback during the live build, or to run the finished system straight away.
"""

import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "solution" / "fund_mcp"
DST = ROOT / "src" / "fund_mcp"

if __name__ == "__main__":
    if any(p.suffix == ".py" for p in DST.glob("*.py")):
        backup = DST.with_name(f"fund_mcp.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        shutil.copytree(DST, backup)
        print(f"Backed up current src/fund_mcp to {backup.relative_to(ROOT)}")
    for f in SRC.glob("*.py"):
        shutil.copy2(f, DST / f.name)
        print(f"copied {f.relative_to(ROOT)} -> {(DST / f.name).relative_to(ROOT)}")
    print("Done. Start it with: uv run fund-mcp-server")
