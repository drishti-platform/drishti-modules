# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the credit-portfolio module's synthetic test data (JSONL.gz only; no network, no key).

Obligors (invented names), facilities, balances, rating events, collateral and provisions are made up by a fixed-seed model. The ratings, stages, PD, LGD
and ECL are made-up values standing in for what the bank's rating and provisioning systems would supply. Writes
``<out>/credit/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_credit_portfolio_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import FX_TO_USD, Gen  # noqa: E402

DOMAIN = "credit"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
RATINGS = [f"R{i:02d}" for i in range(1, 11)]
SECTORS = ["ENERGY", "UTILITIES", "RETAIL", "REAL_ESTATE", "TECHNOLOGY", "HEALTHCARE", "TRANSPORT", "MANUFACTURING", "AGRICULTURE", "FINANCIALS"]
BUCKETS = ["CURRENT", "1-29", "30-59", "60-89", "90+"]


def bucket(d: int) -> str:
    return "CURRENT" if d == 0 else "1-29" if d < 30 else "30-59" if d < 60 else "60-89" if d < 90 else "90+"


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    obl = []
    for i in range(1, 41):
        seg = g.pick(["CORPORATE", "SME", "RETAIL", "SOVEREIGN", "FINANCIAL"], [35, 30, 20, 5, 10])
        obl.append({"OBLIGOR_ID": f"COB-{i:05d}", "NAME": g.company() if seg != "RETAIL" else g.person(), "SEGMENT": seg, "SECTOR": r.choice(SECTORS), "COUNTRY_ISO2": g.pick(["US", "CA", "GB", "DE", "FR", "SG", "IN", "BR"]),
                    "INTERNAL_RATING": g.pick(RATINGS, [3, 8, 14, 20, 20, 15, 10, 6, 3, 1]), "RATING_DATE": f"2026-{r.randint(1, 11):02d}-{r.randint(1, 28):02d}",
                    "EXTERNAL_RATING": g.pick(["AAA", "AA", "A", "BBB", "BB", "B", "CCC", None], [3, 8, 14, 20, 20, 12, 3, 20]), "PARTY_REF": f"PARTY-SYN-{i:05d}" if r.random() < 0.6 else None})
    fac, coll = [], []
    for i in range(1, 71):
        o = r.choice(obl)
        ccy = g.pick(["USD", "EUR", "GBP", "CAD"], [50, 25, 10, 15])
        start = last - timedelta(days=r.randint(60, 2500))
        com = round(g.amt(0.05, 60) * 1_000_000, 2)
        fac.append({"FACILITY_ID": f"CFC-{i:05d}", "OBLIGOR_ID": o["OBLIGOR_ID"], "FACILITY_TYPE": g.pick(["TERM_LOAN", "REVOLVER", "MORTGAGE", "CARD", "OVERDRAFT", "TRADE_FINANCE"], [30, 25, 20, 8, 7, 10]),
                    "CURRENCY": ccy, "COMMITMENT": com, "ORIGINATION_DATE": start.isoformat(), "MATURITY_DATE": (start + timedelta(days=r.choice([365, 1095, 1825, 3650, 9125]))).isoformat(), "STATUS": g.pick(["ACTIVE", "ACTIVE", "ACTIVE", "WATCH", "DEFAULTED"], [60, 20, 10, 6, 4])})
        for j in range(r.randint(0, 2)):
            coll.append({"COLLATERAL_ID": f"CCL-{len(coll) + 1:05d}", "FACILITY_ID": f"CFC-{i:05d}", "COLLATERAL_TYPE": g.pick(["REAL_ESTATE", "CASH", "SECURITIES", "GUARANTEE", "EQUIPMENT"], [40, 10, 15, 20, 15]),
                         "VALUE_USD": round(com * FX_TO_USD[ccy] * r.uniform(0.3, 1.4), 2), "VALUATION_DATE": f"2026-{r.randint(1, 11):02d}-{r.randint(1, 28):02d}"})
    for d in (first, last):
        g.write("credit-obligor", d, obl)
        g.write("credit-facility", d, fac)
        g.write("credit-collateral", d, coll)
    dpd = {f["FACILITY_ID"]: (0 if f["STATUS"] == "ACTIVE" else r.randint(10, 120)) for f in fac}
    for d in g.bdays():
        bal, prov = [], []
        for f in fac:
            fx = FX_TO_USD[f["CURRENCY"]]
            dpd[f["FACILITY_ID"]] = dpd[f["FACILITY_ID"]] + (1 if dpd[f["FACILITY_ID"]] > 0 else 0)
            dp = dpd[f["FACILITY_ID"]]
            drawn = round(f["COMMITMENT"] * fx * r.uniform(0.3, 1.0), 2)
            stage = "STAGE_1" if dp < 30 else "STAGE_2" if dp < 90 else "STAGE_3"
            bal.append({"BALANCE_ID": f"CBL-{f['FACILITY_ID'][4:]}-{d:%Y%m%d}", "FACILITY_ID": f["FACILITY_ID"], "AS_OF_DATE": d.isoformat(), "OUTSTANDING_USD": drawn,
                        "ACCRUED_INTEREST_USD": round(drawn * r.uniform(0.0005, 0.004), 2), "DAYS_PAST_DUE": dp, "DELINQUENCY_BUCKET": bucket(dp), "STAGE": stage})
            if d in (g.bdays()[0], g.bdays()[-1]):
                pd = {"STAGE_1": r.uniform(0.2, 2.5), "STAGE_2": r.uniform(3, 15), "STAGE_3": 100.0}[stage]
                lgd = r.uniform(20, 60)
                prov.append({"PROVISION_ID": f"CPR-{f['FACILITY_ID'][4:]}-{d:%Y%m%d}", "FACILITY_ID": f["FACILITY_ID"], "AS_OF_DATE": d.isoformat(), "STAGE": stage, "EAD_USD": drawn, "PD_PCT": round(pd, 3),
                             "LGD_PCT": round(lgd, 2), "ECL_USD": round(drawn * pd / 100 * lgd / 100, 2), "MODEL_NAME": g.pick(["ecl-model-retail", "ecl-model-corporate"])})
        g.write("credit-balance", d, bal)
        g.write("credit-provision", d, prov)
    ev = {}
    for i in range(1, 17):
        o = r.choice(obl)
        d = r.choice(g.days)
        a, b = r.sample(RATINGS, 2)
        ev.setdefault(d, []).append({"RATING_EVENT_ID": f"CRE-{i:05d}", "OBLIGOR_ID": o["OBLIGOR_ID"], "EVENT_DATE": d.isoformat(), "OLD_RATING": a, "NEW_RATING": b,
                                     "DIRECTION": "DOWNGRADE" if b > a else "UPGRADE", "SOURCE_TYPE": g.pick(["INTERNAL", "EXTERNAL"], [70, 30])})
    for d, rows in sorted(ev.items()):
        g.write("credit-rating-event", d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_CREDIT_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
