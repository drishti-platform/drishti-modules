# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Makes the module's shipped sample (build-time): loads the energy-markets sample into a scratch lake, runs the worker for each day and copies the
JSONL to data/testdata/energy-analytics-py/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz.

    python tools/generate_data.py --scratch <absolute scratch folder> [--days 2026-12-04,2026-12-05,2026-12-06] [--keep]

The scratch folder is created and removed by this script (use --keep to look at it); it is never inside the repository."""
from __future__ import annotations

import argparse
import shutil
import sys
from datetime import date
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from energy_analytics.base import jsonl_path  # noqa: E402
from energy_analytics.registry import ANALYTICS  # noqa: E402
from energy_analytics.run import run  # noqa: E402
from energy_analytics.sample import build_lake  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--days", default="2026-12-04,2026-12-05,2026-12-06")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    scratch = Path(a.scratch)
    if not scratch.is_absolute():
        ap.error("--scratch must be an absolute folder")
    lake = scratch / "lake"
    if lake.exists():
        shutil.rmtree(lake)
    build_lake(MODULE.parent / "energy-markets" / "data" / "testdata" / "energy", lake)
    dest = MODULE / "data" / "testdata" / "energy-analytics-py"
    shutil.rmtree(dest, ignore_errors=True)
    for d in a.days.split(","):
        day = date.fromisoformat(d)
        res = run(lake, day, scratch / "out", do_load=False)
        for r in res:
            print(f"{d} {r.kind:17} {r.status:8} {r.rows:5} rows {r.note}")
        for kind in ANALYTICS:
            src = jsonl_path(scratch / "out", kind, day)
            if src.exists():
                (dest / kind).mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, dest / kind / f"{kind}.{d}.jsonl.gz")
    if not a.keep:
        shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
