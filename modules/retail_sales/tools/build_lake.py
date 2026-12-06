#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Loads the retail_sales module's JSONL test data into Delta tables, one table per kind (JSONL, then Delta, then the connector).

Runs the Drishti Lake Python loader (``python -m drishti_lake load``) once per kind over ``<data>/retail/<kind>/*.jsonl.gz`` (the business
date is read from each file's name) into ``<lake-root>/retail/<kind>``. Nothing is fixed: give --data and --lake-root (or the environment
variables DRISHTI_RETAIL_DATA and DRISHTI_LAKE_ROOT). The Lake wheel must be importable (PYTHONPATH); nothing is installed here.

    python build_lake.py --data <module>/data/testdata --lake-root <lake folder> [--kinds store,product] [--plan]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

DOMAIN = "retail"
# kind -> (id column, latest-by column or None)
KINDS = {"store": ("STORE_ID", None), "product": ("SKU", None), "customer": ("CUSTOMER_ID", None), "promotion": ("PROMO_ID", None),
         "retail-calendar": ("CAL_DATE", None), "sales-line": ("ROW_ID", None), "stock-position": ("ROW_ID", None)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", default=os.environ.get("DRISHTI_RETAIL_DATA"), help="folder holding retail/<kind>/<date>.jsonl.gz")
    ap.add_argument("--lake-root", default=os.environ.get("DRISHTI_LAKE_ROOT"), help="the lake's root folder (the [lake.retail] root of the app's .ini)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all)")
    ap.add_argument("--plan", action="store_true", help="check only, write nothing")
    a = ap.parse_args(argv)
    if not a.data or not a.lake_root:
        print("build_lake: give --data and --lake-root (or DRISHTI_RETAIL_DATA and DRISHTI_LAKE_ROOT): no folder is fixed", file=sys.stderr)
        return 2
    rc = 0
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
