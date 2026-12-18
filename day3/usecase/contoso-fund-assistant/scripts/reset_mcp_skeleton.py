"""Reset src/fund_mcp to the empty skeleton before a live build (keeps only README.md).

    uv run python scripts/reset_mcp_skeleton.py

Existing Python files are moved to src/fund_mcp.bak-<timestamp>/ first, so nothing is lost.
"""

import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DST = ROOT / "src" / "fund_mcp"

if __name__ == "__main__":
    files = [p for p in DST.iterdir() if p.name != "README.md"]
    if not files:
        print("src/fund_mcp is already the skeleton.")
    else:
        backup = DST.with_name(f"fund_mcp.bak-{time.strftime('%Y%m%d-%H%M%S')}")
        backup.mkdir()
        for p in files:
            shutil.move(str(p), backup / p.name)
        print(f"Moved {len(files)} item(s) to {backup.relative_to(ROOT)}. src/fund_mcp is ready for the live build.")
