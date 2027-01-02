# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the private_markets module's synthetic test data (JSONL.gz only; no network, no key).

Funds, general partners, investors, commitments, capital calls, distributions, reported NAVs and portfolio companies are invented by a fixed-seed
model. The reported NAVs, fair values and multiples are made-up values standing in for what a general partner or administrator would report. Writes
``<out>/pmarkets/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python generate_data.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen, FIRST  # noqa: E402

DOMAIN = "pmarkets"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
STRAT = ["BUYOUT", "VENTURE", "GROWTH", "REAL_ESTATE", "INFRASTRUCTURE", "PRIVATE_CREDIT"]
SECT = ["SOFTWARE", "HEALTHCARE", "INDUSTRIALS", "CONSUMER", "ENERGY_TRANSITION", "LOGISTICS", "REAL_ASSETS"]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    funds = [{"FUND_ID": f"PFD-{i:04d}", "NAME": f"{r.choice(FIRST)} Capital {['I', 'II', 'III', 'IV', 'V'][r.randint(0, 4)]} (invented)", "STRATEGY": STRAT[(i - 1) % 6], "VINTAGE_YEAR": r.randint(2015, 2025),
              "CURRENCY": "USD", "GP_NAME": f"Synthetic GP {r.randint(1, 5)}", "FUND_SIZE_USD": round(g.amt(300, 8000) * 1_000_000, 2),
              "STATUS": g.pick(["FUNDRAISING", "INVESTING", "HARVESTING", "CLOSED"], [10, 40, 40, 10])} for i in range(1, 9)]
    investors = ["Synthetic Pension Plan", "Synthetic Endowment", "Synthetic Insurance General Account"]
    com = []
    for i in range(1, 17):
        f = funds[(i - 1) % 8]
        c = round(g.amt(10, 300) * 1_000_000, 2)
        com.append({"COMMITMENT_ID": f"PCM-{i:05d}", "FUND_ID": f["FUND_ID"], "INVESTOR_NAME": investors[i % 3], "COMMITTED_USD": c, "COMMITMENT_DATE": f"{f['VINTAGE_YEAR']}-{r.randint(1, 12):02d}-15",
                    "UNFUNDED_USD": round(c * r.uniform(0.05, 0.9), 2), "STATUS": "ACTIVE"})
    comp = [{"COMPANY_ID": f"PPC-{i:05d}", "FUND_ID": r.choice(funds)["FUND_ID"], "NAME": f"{r.choice(FIRST)} {r.choice(['Software', 'Therapeutics', 'Freight', 'Solar', 'Brands', 'Data'])} (invented)", "SECTOR": r.choice(SECT),
             "COUNTRY_ISO2": g.pick(["US", "CA", "GB", "DE", "FR", "IN", "SG"]), "INVESTMENT_DATE": f"{r.randint(2017, 2026)}-{r.randint(1, 12):02d}-10", "INVESTED_USD": round(g.amt(3, 120) * 1_000_000, 2), "FAIR_VALUE_USD": 0.0,
             "STATUS": g.pick(["HELD", "PARTIALLY_REALISED", "REALISED", "WRITTEN_OFF"], [65, 12, 18, 5])} for i in range(1, 41)]
    for c in comp:
        c["FAIR_VALUE_USD"] = 0.0 if c["STATUS"] == "WRITTEN_OFF" else round(c["INVESTED_USD"] * r.uniform(0.6, 2.8), 2)
    for d in (first, last):
        g.write("pm-fund", d, funds)
        g.write("pm-commitment", d, com)
        g.write("pm-portfolio-company", d, comp)
    cc, ds, nv = {}, {}, {}
    ncc = nds = 0
    for c in com:
        for _ in range(r.randint(1, 3)):
            ncc += 1
            d = r.choice(g.days)
            due = d + timedelta(days=10)
            st = "FUNDED" if due < last else g.pick(["NOTIFIED", "OVERDUE"], [85, 15])
            cc.setdefault(d, []).append({"CALL_ID": f"PCC-{ncc:05d}", "COMMITMENT_ID": c["COMMITMENT_ID"], "NOTICE_DATE": d.isoformat(), "DUE_DATE": due.isoformat(), "CALL_AMOUNT_USD": round(c["COMMITTED_USD"] * r.uniform(0.02, 0.12), 2),
                                         "PURPOSE": g.pick(["INVESTMENT", "FEES", "EXPENSES"], [70, 20, 10]), "STATUS": st})
        if r.random() < 0.6:
            nds += 1
            d = r.choice(g.days)
            ds.setdefault(d, []).append({"DISTRIBUTION_ID": f"PDS-{nds:05d}", "COMMITMENT_ID": c["COMMITMENT_ID"], "PAYMENT_DATE": d.isoformat(), "AMOUNT_USD": round(c["COMMITTED_USD"] * r.uniform(0.01, 0.08), 2),
                                         "DISTRIBUTION_TYPE": g.pick(["RETURN_OF_CAPITAL", "GAIN", "INCOME", "RECALLABLE"], [35, 40, 20, 5])})
        d = r.choice(g.days)
        nv.setdefault(d, []).append({"NAV_REPORT_ID": f"PNV-{c['COMMITMENT_ID'][4:]}-{d:%Y%m%d}", "COMMITMENT_ID": c["COMMITMENT_ID"], "REPORT_DATE": "2026-09-30", "RECEIVED_ON": d.isoformat(),
                                     "REPORTED_NAV_USD": round(c["COMMITTED_USD"] * r.uniform(0.3, 1.5), 2), "REPORT_STATUS": g.pick(["PRELIMINARY", "FINAL"], [30, 70]), "STALE_DAYS": (d - __import__("datetime").date(2026, 9, 30)).days})
    pf = {}
    weekdays = [d for d in g.days if d.weekday() < 5][-3:]     # dated only on a weekend, a snapshot is never found as of the business day
    for i, f in enumerate(funds, 1):
        row = {"PERFORMANCE_ID": f"PMP-{i:04d}", "FUND_ID": f["FUND_ID"], "AS_OF_DATE": "2026-09-30", "TVPI": round(r.uniform(0.8, 2.4), 2), "DPI": round(r.uniform(0.0, 1.4), 2),
                                        "RVPI": round(r.uniform(0.2, 1.6), 2), "NET_IRR_PCT": round(r.uniform(-4, 24), 1), "SOURCE": "gp-report"}
        for d in weekdays:
            pf.setdefault(d, []).append(row)
    for kind, bag in (("pm-capital-call", cc), ("pm-distribution", ds), ("pm-nav-report", nv), ("pm-performance", pf)):
        for d, rows in sorted(bag.items()):
            g.write(kind, d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_PMARKETS_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
