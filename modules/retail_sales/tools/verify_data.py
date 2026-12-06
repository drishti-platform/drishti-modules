#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Checks the retail_sales test data against the pack's contracts (the checks of docs/DATA_GUIDE.md "Keys, partitioning, history and contracts").

Every row of every ``<data>/retail/<kind>/*.jsonl.gz`` is checked with the Drishti Lake contract checker (fields, types, enums, patterns,
required); then the module's own relationship checks run: every STORE_ID, SKU and PROMO_ID exists in its reference kind, QTY is not zero,
NET_AMOUNT equals GROSS_AMOUNT minus DISCOUNT_AMOUNT within a cent (reported as a review point), SALE_DATE equals business_date, and the
row ids are unique. Exit code 1 on any problem. The Lake wheel must be importable (PYTHONPATH).

    python verify_data.py --data <module>/data/testdata
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CONTRACTS = os.path.join(HERE, "..", "packs", "retail_sales", "contracts")
KINDS = ["store", "product", "customer", "promotion", "retail-calendar", "sales-line", "stock-position"]


def rows(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--data", default=os.environ.get("DRISHTI_RETAIL_DATA"))
    a = ap.parse_args(argv)
    if not a.data:
        print("verify_data: give --data (or DRISHTI_RETAIL_DATA)", file=sys.stderr)
        return 2
    from drishti_lake import contracts
    bad, review, ids = 0, 0, {}
    for kind in KINDS:
        c = contracts.load(os.path.join(CONTRACTS, f"{kind}.contract.yaml"))
        con = contracts.reader.Contract(c) if hasattr(contracts.reader, "Contract") else c
        n = 0
        seen = set()
        for path in sorted(glob.glob(os.path.join(a.data, "retail", kind, "*.jsonl.gz"))):
            for r in rows(path):
                n += 1
                for p in contracts.record(con, r)[:3]:
                    print(f"{kind} {os.path.basename(path)}: {p}")
                    bad += 1
                key = r.get("ROW_ID") or tuple(r.get(k) for k in c["key"]) + (r.get("business_date"),)
                if key in seen:
                    print(f"{kind}: duplicate key {key}")
                    bad += 1
                seen.add(key)
                if kind == "sales-line":
                    if r["QTY"] == 0:
                        print(f"sales-line {r['ROW_ID']}: QTY is zero")
                        bad += 1
                    if abs(r["GROSS_AMOUNT"] - r["DISCOUNT_AMOUNT"] - r["NET_AMOUNT"]) > 0.011:
                        review += 1
                    if r["SALE_DATE"] != r["business_date"]:
                        print(f"sales-line {r['ROW_ID']}: SALE_DATE differs from business_date")
                        bad += 1
        ids[kind] = {k[0] if isinstance(k, tuple) else k for k in seen} if kind in ("store", "product", "promotion") else set()
        print(f"{kind:16s} {n:>8,d} rows")
    for kind, f_ref in (("sales-line", (("STORE_ID", "store"), ("SKU", "product"), ("PROMO_ID", "promotion"))), ("stock-position", (("STORE_ID", "store"), ("SKU", "product")))):
        for path in sorted(glob.glob(os.path.join(a.data, "retail", kind, "*.jsonl.gz"))):
            for r in rows(path):
                for field, ref in f_ref:
                    if r.get(field) is not None and r[field] not in ids[ref]:
                        print(f"{kind} {r['ROW_ID']}: {field} {r[field]} is not in {ref}")
                        bad += 1
    print(f"{bad} problem(s); {review} review point(s) (net not equal to gross less discount)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
