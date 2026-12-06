"""Makes the module's shipped sample (build-time): reads the energy_markets sample as frames, computes every kind for each day through the same
path the engines use, and writes the JSONL to data/testdata/energy_analytics_py/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz. No lake and no loader are used.

    python tools/generate_data.py [--days 2026-12-04,2026-12-05,2026-12-06]
"""
from __future__ import annotations

import argparse
import gzip
import json
import shutil
import sys
from datetime import date
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from energy_analytics.engines import clean  # noqa: E402
from energy_analytics.run import compute_all  # noqa: E402
from energy_analytics.sample import load_frames  # noqa: E402


def write_jsonl(path: Path, rows: list[dict]) -> None:
    """One JSON object a line, UTF-8, gzip with mtime 0 (the same rows give the same bytes)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as g:
        for r in rows:
            g.write((json.dumps({k: clean(v) for k, v in r.items()}, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--days", default="2026-12-04,2026-12-05,2026-12-06")
    a = ap.parse_args()
    frames = load_frames(MODULE.parent / "energy_markets" / "data" / "testdata" / "energy")
    dest = MODULE / "data" / "testdata" / "energy_analytics_py"
    shutil.rmtree(dest, ignore_errors=True)
    for d in a.days.split(","):
        for r in compute_all(frames, date.fromisoformat(d)):
            print(f"{d} {r.kind:17} {r.status:8} {len(r.rows):5} rows {r.note}")
            if r.rows:
                write_jsonl(dest / r.kind / f"{r.kind}.{d}.jsonl.gz", r.rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
