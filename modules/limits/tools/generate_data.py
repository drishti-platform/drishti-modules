# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the limits module's synthetic test data (JSONL.gz only; no network, no key).

A small scope tree (firm, desks, books, counterparties, countries), limit definitions on supplied measures, a daily utilisation per limit made by a
fixed-seed random walk, the breaches that walk crosses, and temporary-excess requests. Writes
``<out>/limits/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_limits_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen  # noqa: E402

DOMAIN = "limits"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
SCOPES = [("FIRM-ALL", "FIRM", "Firm", None), ("DESK-RATES", "DESK", "Rates desk", "FIRM-ALL"), ("DESK-FX", "DESK", "FX desk", "FIRM-ALL"), ("DESK-CREDIT", "DESK", "Credit desk", "FIRM-ALL"),
          ("BOOK-RATES-USD", "BOOK", "Rates USD book", "DESK-RATES"), ("BOOK-RATES-EUR", "BOOK", "Rates EUR book", "DESK-RATES"), ("BOOK-FX-G10", "BOOK", "FX G10 book", "DESK-FX"),
          ("CPTY-ALDER", "COUNTERPARTY", "Alder Capital (invented)", "FIRM-ALL"), ("CPTY-BRIAR", "COUNTERPARTY", "Briar Trading (invented)", "FIRM-ALL"),
          ("CTRY-BR", "COUNTRY", "Brazil exposure", "FIRM-ALL"), ("CTRY-IN", "COUNTRY", "India exposure", "FIRM-ALL"), ("SECT-ENERGY", "SECTOR", "Energy sector", "FIRM-ALL")]
MEASURES = [("Value at risk, 99%, 1 day", "USD"), ("Gross notional", "USD"), ("Net exposure", "USD"), ("PV01", "USD"), ("Potential future exposure", "USD"), ("Concentration", "PERCENT")]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    scopes = [{"SCOPE_ID": f"LSC-{c}", "SCOPE_TYPE": t, "NAME": n, "PARENT_SCOPE_ID": f"LSC-{p}" if p else None} for c, t, n, p in SCOPES]
    owners = [f"LIM-OWN-{i:02d}" for i in range(1, 6)]
    limits = []
    for i in range(1, 25):
        sc = r.choice(scopes[1:])
        ms, unit = r.choice(MEASURES)
        val = round(g.amt(2, 80), 1) * (1 if unit == "PERCENT" else 1_000_000)
        if unit == "PERCENT":
            val = float(r.choice([10, 15, 20, 25]))
        limits.append({"LIMIT_ID": f"LDF-{i:05d}", "NAME": f"{sc['NAME']}: {ms}", "MEASURE": ms, "SCOPE_ID": sc["SCOPE_ID"], "SCOPE_TYPE": sc["SCOPE_TYPE"], "LIMIT_VALUE": float(val), "UNIT": unit,
                       "LIMIT_TYPE": g.pick(["HARD", "SOFT", "EARLY_WARNING"], [50, 35, 15]), "OWNER_ID": r.choice(owners), "EFFECTIVE_FROM": f"2026-{r.randint(1, 6):02d}-01", "STATUS": g.pick(["ACTIVE", "SUSPENDED"], [95, 5])})
    for d in (first, last):
        g.write("limit-scope", d, scopes)
        g.write("limit-definition", d, limits)
    nb = 0
    state = {l["LIMIT_ID"]: r.uniform(0.4, 0.95) for l in limits}
    for d in g.bdays():
        ut, br = [], []
        for l in limits:
            u = max(0.1, state[l["LIMIT_ID"]] + r.uniform(-0.07, 0.08))
            state[l["LIMIT_ID"]] = u
            mv = round(l["LIMIT_VALUE"] * u, 2)
            status = "BREACH" if u > 1.0 else "WARNING" if u >= 0.85 else "OK"
            ut.append({"UTIL_ID": f"LUT-{l['LIMIT_ID'][4:]}-{d:%Y%m%d}", "LIMIT_ID": l["LIMIT_ID"], "AS_OF_DATE": d.isoformat(), "MEASURE_VALUE": mv, "LIMIT_VALUE": l["LIMIT_VALUE"],
                       "UTILISATION_PCT": round(u * 100, 2), "HEADROOM": round(l["LIMIT_VALUE"] - mv, 2), "STATUS": status})
            if status == "BREACH":
                nb += 1
                br.append({"BREACH_ID": f"LBR-{nb:06d}", "LIMIT_ID": l["LIMIT_ID"], "DETECTED_ON": d.isoformat(), "BREACH_AMOUNT": round(mv - l["LIMIT_VALUE"], 2), "PERCENT_OVER": round((u - 1) * 100, 2),
                           "SEVERITY": "HIGH" if u > 1.1 else "MEDIUM", "STATUS": g.pick(["OPEN", "ACKNOWLEDGED", "EXCUSED", "RESOLVED"], [30, 25, 15, 30]), "OWNER_ID": l["OWNER_ID"],
                           "DUE_DATE": (d + timedelta(days=5)).isoformat()})
        g.write("limit-utilisation", d, ut)
        g.write("limit-breach", d, br)
    na = 0
    for d in g.bdays():
        rows = []
        for _ in range(r.randint(0, 2)):
            na += 1
            l = r.choice(limits)
            st = g.pick(["PENDING", "APPROVED", "REJECTED"], [30, 55, 15])
            rows.append({"REQUEST_ID": f"LAP-{na:06d}", "LIMIT_ID": l["LIMIT_ID"], "REQUEST_TYPE": g.pick(["TEMPORARY_EXCESS", "INCREASE", "DECREASE"], [60, 30, 10]),
                         "REQUESTED_VALUE": round(l["LIMIT_VALUE"] * r.uniform(1.05, 1.3), 2), "REQUESTER_ID": r.choice(owners), "REQUESTED_ON": d.isoformat(),
                         "APPROVER_ID": None if st == "PENDING" else f"LIM-APP-{r.randint(1, 3):02d}", "STATUS": st, "EXPIRES_ON": (d + timedelta(days=r.randint(5, 30))).isoformat()})
        g.write("limit-request", d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_LIMITS_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
