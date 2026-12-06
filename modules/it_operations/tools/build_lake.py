#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Loads the it_operations module's JSONL test data into Delta tables, one table per kind (JSONL, then Delta, then the connector).
Before loading, the daily roll-up ``metric-daily`` (min, max, average and 95th percentile per host, metric and day) is derived from ``metric-sample`` and written as JSONL
beside it; ``--no-derive`` skips that step.

Runs the Drishti Lake Python loader (``python -m drishti_lake load``) once per kind over ``<data>/ops/<kind>/*.jsonl.gz`` (the business
date is read from each file's name) into ``<lake-root>/ops/<kind>``. Nothing is fixed: give --data and --lake-root (or the environment
variables DRISHTI_OPS_DATA and DRISHTI_LAKE_ROOT). The Lake wheel must be importable (PYTHONPATH); nothing is installed here.

    python build_lake.py --data <module>/data/testdata --lake-root <lake folder> [--kinds store,product] [--plan]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

DOMAIN = "ops"
# kind -> (id column, latest-by column or None)
KINDS = {"service": ("SERVICE_ID", None), "machine": ("HOST_ID", None), "slo": ("SLO_ID", None), "metric-sample": ("ROW_ID", None), "incident": ("INCIDENT_ID", "VERSION"),
         "change": ("CHANGE_ID", "VERSION"), "slo-result": ("ROW_ID", None), "cloud-cost": ("ROW_ID", None), "capacity-observation": ("ROW_ID", None),
         "capacity-plan": ("PLAN_ID", None), "metric-daily": ("ROW_ID", None)}


def derive_daily(data: str) -> int:
    """Rolls metric-sample up into ops/metric-daily/metric-daily.<date>.jsonl.gz (min, max, avg, p95 per host, metric and day)."""
    import glob
    import gzip
    import json
    for path in sorted(glob.glob(os.path.join(data, DOMAIN, "metric-sample", "*.jsonl.gz"))):
        groups: dict = {}
        day = None
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                day = r["business_date"]
                groups.setdefault((r["HOST_ID"], r["METRIC"], r["UNIT"]), []).append(r["VALUE"])
        out = os.path.join(data, DOMAIN, "metric-daily", f"metric-daily.{day}.jsonl.gz")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with gzip.open(out, "wt", encoding="utf-8") as g:
            for (host, metric, unit), vs in sorted(groups.items()):
                vs.sort()
                p95 = vs[min(len(vs) - 1, int(0.95 * len(vs)))]
                g.write(json.dumps({"ROW_ID": f"MTD-{host[5:]}-{metric}-{day.replace('-', '')}", "HOST_ID": host, "METRIC": metric, "UNIT": unit, "MIN": min(vs), "MAX": max(vs),
                                    "AVG": round(sum(vs) / len(vs), 3), "P95": p95, "business_date": day, "source": "derived"}, separators=(",", ":")) + "\n")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", default=os.environ.get("DRISHTI_OPS_DATA"), help="folder holding ops/<kind>/<date>.jsonl.gz")
    ap.add_argument("--lake-root", default=os.environ.get("DRISHTI_LAKE_ROOT"), help="the lake's root folder (the [lake.ops] root of the app's .ini)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all)")
    ap.add_argument("--plan", action="store_true", help="check only, write nothing")
    ap.add_argument("--no-derive", action="store_true", help="do not derive metric-daily from metric-sample")
    a = ap.parse_args(argv)
    if not a.data or not a.lake_root:
        print("build_lake: give --data and --lake-root (or DRISHTI_OPS_DATA and DRISHTI_LAKE_ROOT): no folder is fixed", file=sys.stderr)
        return 2
    rc = 0
    if not a.no_derive and not a.plan:
        derive_daily(a.data)
    for kind in [k.strip() for k in a.kinds.split(",") if k.strip()]:
        if kind not in KINDS:
            print(f"build_lake: unknown kind {kind}", file=sys.stderr)
            return 2
        key, latest = KINDS[kind]
        files = os.path.join(a.data, DOMAIN, kind, "*.jsonl.gz")
        cmd = [sys.executable, "-m", "drishti_lake", "load", "--quiet", "--set", f"source.files={files}", "--set", f"source.id={key}",
               "--set", "target.format=delta", "--set", f"target.path={os.path.join(a.lake_root, DOMAIN, kind)}", "--set", f"target.domain={DOMAIN}",
               "--set", f"target.table={kind}", "--set", "target.mode=replace-date"]
        if latest:
            cmd += ["--set", f"source.latest-by={latest}"]
        if a.plan:
            cmd.append("--plan")
        r = subprocess.run(cmd)
        rc = rc or r.returncode
    return rc


if __name__ == "__main__":
    sys.exit(main())
