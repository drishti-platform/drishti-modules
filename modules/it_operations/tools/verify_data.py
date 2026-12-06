#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Checks the it_operations test data against the pack's contracts (the checks of docs/DATA_GUIDE.md "Keys, partitioning, history and contracts").

Every row of every ``<data>/ops/<kind>/*.jsonl.gz`` is checked with the Drishti Lake contract checker (fields, types, enums, patterns, required); then the
module's own checks run: SEVERITY 1 to 4, ``RESOLVED_AT >= OPENED_AT``, COST finite with a currency, ``ATTAINMENT`` between 0 and 1 and equal to good over total
within a millionth, every SERVICE_ID, HOST_ID and SLO_ID exists in its reference kind, and the row ids are unique per business date. Exit code 1 on any problem.
The Lake wheel must be importable (PYTHONPATH).

    python verify_data.py --data <module>/data/testdata
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTRACTS = os.path.join(HERE, "..", "packs", "it_operations", "contracts")
KINDS = ["service", "machine", "slo", "metric-sample", "incident", "change", "slo-result", "cloud-cost", "capacity-observation", "capacity-plan"]
UNIQ = {"incident": ("INCIDENT_ID", "VERSION"), "change": ("CHANGE_ID", "VERSION")}
REFS = {"machine": [("SERVICE_ID", "service")], "metric-sample": [("HOST_ID", "machine")], "incident": [("SERVICE_ID", "service")], "change": [("SERVICE_ID", "service")],
        "slo": [("SERVICE_ID", "service")], "slo-result": [("SLO_ID", "slo")], "cloud-cost": [("SERVICE_ID", "service")]}


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", default=os.environ.get("DRISHTI_OPS_DATA"))
    a = ap.parse_args(argv)
    if not a.data:
        print("verify_data: give --data (or DRISHTI_OPS_DATA)", file=sys.stderr)
        return 2
    from drishti_lake import contracts
    bad = 0
    ids = {"service": set(), "machine": set(), "slo": set()}
    key_of = {"service": "SERVICE_ID", "machine": "HOST_ID", "slo": "SLO_ID"}
    for kind in KINDS:
        c = contracts.load(os.path.join(CONTRACTS, f"{kind}.contract.yaml"))
        con = contracts.reader.Contract(c) if hasattr(contracts.reader, "Contract") else c
        n, seen = 0, set()
        for path in sorted(glob.glob(os.path.join(a.data, "ops", kind, "*.jsonl.gz"))):
            for r in rows(path):
                n += 1
                for p in contracts.record(con, r)[:3]:
                    print(f"{kind} {os.path.basename(path)}: {p}")
                    bad += 1
                key = (r["ROW_ID"] if "ROW_ID" in r else tuple(r[k] for k in UNIQ.get(kind, c["key"])), r["business_date"])
                if key in seen:
                    print(f"{kind}: duplicate key {key}")
                    bad += 1
                seen.add(key)
                if kind in key_of:
                    ids[kind].add(r[key_of[kind]])
                if kind == "incident":
                    if not 1 <= r["SEVERITY"] <= 4:
                        print(f"incident {r['INCIDENT_ID']}: SEVERITY outside 1 to 4")
                        bad += 1
                    if r.get("RESOLVED_AT") and r["RESOLVED_AT"] < r["OPENED_AT"]:
                        print(f"incident {r['INCIDENT_ID']}: RESOLVED_AT before OPENED_AT")
                        bad += 1
                if kind == "cloud-cost" and (not math.isfinite(r["COST"]) or not r.get("CURRENCY")):
                    print(f"cloud-cost {r['ROW_ID']}: COST not finite or no currency")
                    bad += 1
                if kind == "slo-result":
                    if not 0 <= r["ATTAINMENT"] <= 1 or abs(r["GOOD_EVENTS"] / r["TOTAL_EVENTS"] - r["ATTAINMENT"]) > 1e-6:
                        print(f"slo-result {r['ROW_ID']}: ATTAINMENT outside 0 to 1 or not good over total")
                        bad += 1
        print(f"{kind:22s} {n:>8,d} rows")
    for kind, refs in REFS.items():
        for path in sorted(glob.glob(os.path.join(a.data, "ops", kind, "*.jsonl.gz"))):
            for r in rows(path):
                for field, ref in refs:
                    if r.get(field) is not None and r[field] not in ids[ref]:
                        print(f"{kind}: {field} {r[field]} is not in {ref}")
                        bad += 1
    print(f"{bad} problem(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
