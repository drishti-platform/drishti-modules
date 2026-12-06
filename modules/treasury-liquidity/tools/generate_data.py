# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the treasury-liquidity module's synthetic test data (JSONL.gz only; no network, no key).

Accounts, cash positions and flows, funding instruments, a liquidity ladder, HQLA holdings and regulatory ratios are invented by a fixed-seed model.
The ladder gaps and the ratios are made-up values standing in for what a treasury system supplies. Writes
``<out>/treasury/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_treasury_liquidity_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import FX_TO_USD, Gen  # noqa: E402

DOMAIN = "treasury"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
BUCKETS = ["OVERNIGHT", "2-7D", "8-30D", "31-90D", "91-180D", "181-365D", "OVER-1Y"]
CATS = ["CUSTOMER_PAYMENT", "DERIVATIVE_SETTLEMENT", "DEBT_SERVICE", "TAX", "PAYROLL", "FX_SETTLEMENT", "SECURITIES_SETTLEMENT"]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    banks = ["Synthetic Bank North", "Synthetic Bank South", "Synthetic Central Bank", "Synthetic Clearing Bank"]
    accts = []
    for i, (ccy, cc) in enumerate([("USD", "US"), ("USD", "US"), ("EUR", "DE"), ("EUR", "FR"), ("GBP", "GB"), ("CAD", "CA"), ("CHF", "CH"), ("JPY", "JP"), ("USD", "US"), ("EUR", "NL")], 1):
        accts.append({"ACCOUNT_ID": f"TAC-{i:04d}", "NAME": f"{ccy} {g.pick(['nostro', 'operating', 'collateral'])} {i:02d}", "LEGAL_ENTITY": g.pick(["Synthetic Bank Group Ltd", "Synthetic Bank Europe SA"]),
                      "CURRENCY": ccy, "ACCOUNT_TYPE": g.pick(["NOSTRO", "OPERATING", "COLLATERAL", "CENTRAL_BANK"], [40, 30, 15, 15]), "BANK_NAME": r.choice(banks), "COUNTRY_ISO2": cc, "STATUS": "ACTIVE"})
    for d in (first, last):
        g.write("liquidity-account", d, accts)
    bal = {a["ACCOUNT_ID"]: g.amt(20, 900) * 1_000_000 for a in accts}
    nf = 0
    for d in g.bdays():
        pos, flows = [], []
        for a in accts:
            ccy = a["CURRENCY"]
            fx = FX_TO_USD[ccy]
            op = bal[a["ACCOUNT_ID"]]
            net = 0.0
            for _ in range(r.randint(1, 3)):
                nf += 1
                amt = round(g.amt(0.1, 60) * 1_000_000, 2)
                inflow = r.random() < 0.5
                net += amt if inflow else -amt
                flows.append({"FLOW_ID": f"TCF-{d:%Y%m%d}-{nf:05d}", "ACCOUNT_ID": a["ACCOUNT_ID"], "VALUE_DATE": d.isoformat(), "DIRECTION": "IN" if inflow else "OUT", "CATEGORY": g.pick(CATS),
                              "AMOUNT": amt, "CURRENCY": ccy, "AMOUNT_USD": round(amt * fx, 2), "STATUS": g.pick(["EXPECTED", "CONFIRMED", "SETTLED", "FAILED"], [10, 20, 65, 5]),
                              "COUNTERPARTY_ID": f"CP-SYN-{r.randint(1, 40):04d}"})
            cl = round(op + net, 2)
            bal[a["ACCOUNT_ID"]] = cl
            pos.append({"POSITION_ID": f"TCP-{a['ACCOUNT_ID'][4:]}-{d:%Y%m%d}", "ACCOUNT_ID": a["ACCOUNT_ID"], "VALUE_DATE": d.isoformat(), "CURRENCY": ccy, "OPENING_BALANCE": round(op, 2), "CLOSING_BALANCE": cl,
                        "PROJECTED_BALANCE": round(cl + g.amt(0.1, 20) * 1_000_000 * r.choice([-1, 1]), 2), "CLOSING_USD": round(cl * fx, 2)})
        g.write("cash-position", d, pos)
        g.write("cash-flow", d, flows)
    funding = []
    for i in range(1, 15):
        ty = g.pick(["DEPOSIT", "REPO", "COMMERCIAL_PAPER", "BOND", "CENTRAL_BANK_FACILITY"], [30, 25, 20, 15, 10])
        st = last - timedelta(days=r.randint(5, 200))
        funding.append({"FUNDING_ID": f"TFN-{i:04d}", "INSTRUMENT_TYPE": ty, "COUNTERPARTY_NAME": r.choice(banks), "CURRENCY": r.choice(["USD", "EUR", "GBP"]), "NOTIONAL": round(g.amt(20, 800) * 1_000_000, 2),
                        "START_DATE": st.isoformat(), "MATURITY_DATE": (st + timedelta(days=r.choice([1, 7, 30, 90, 180, 365, 730]))).isoformat(), "RATE_PCT": round(r.uniform(2.0, 6.0), 3),
                        "SECURED": ty in ("REPO", "CENTRAL_BANK_FACILITY")})
    for d in (first, last):
        g.write("funding-instrument", d, funding)
    hq = []
    for i in range(1, 13):
        lvl = g.pick(["L1", "L2A", "L2B"], [55, 30, 15])
        hq.append({"HOLDING_ID": f"THQ-{i:04d}", "ASSET_CLASS": {"L1": g.pick(["CASH_CENTRAL_BANK", "GOVERNMENT_BOND"]), "L2A": "COVERED_BOND", "L2B": "CORPORATE_BOND"}[lvl], "LEVEL": lvl, "CURRENCY": r.choice(["USD", "EUR", "GBP"]),
                   "MARKET_VALUE_USD": round(g.amt(50, 3000) * 1_000_000, 2), "HAIRCUT_PCT": {"L1": 0.0, "L2A": 15.0, "L2B": 50.0}[lvl], "ENCUMBERED": r.random() < 0.15})
    for d in (first, last):
        g.write("hqla-holding", d, hq)
    for d in g.bdays():
        lad, rat = [], []
        cum = 0.0
        for b in BUCKETS:
            inf, outf = round(g.amt(100, 4000) * 1_000_000, 2), round(g.amt(100, 4000) * 1_000_000, 2)
            cum += inf - outf
            lad.append({"LADDER_ID": f"TLD-{d:%Y%m%d}-{b}", "AS_OF_DATE": d.isoformat(), "BUCKET": b, "CURRENCY": "ALL", "INFLOWS_USD": inf, "OUTFLOWS_USD": outf, "NET_GAP_USD": round(inf - outf, 2), "CUMULATIVE_GAP_USD": round(cum, 2)})
        for name in ("LCR", "NSFR"):
            den = round(g.amt(2000, 9000) * 1_000_000, 2)
            pct = round(r.uniform(104, 160), 2)
            rat.append({"RATIO_ID": f"TRT-{name}-{d:%Y%m%d}", "AS_OF_DATE": d.isoformat(), "RATIO_NAME": name, "NUMERATOR_USD": round(den * pct / 100, 2), "DENOMINATOR_USD": den, "RATIO_PCT": pct, "MINIMUM_PCT": 100.0,
                        "STATUS": "ABOVE_MINIMUM"})
        g.write("liquidity-ladder", d, lad)
        g.write("regulatory-ratio", d, rat)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_TREASURY_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
