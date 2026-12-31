# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the module's synthetic test data, seeded (default seed 13): one book of 300 netting sets of 120 counterparties and about 3,000
trades of every asset class and transaction type, then for each sample date (at a release cut the last 10 business days, tools/sample_dates.py) the book a day older and re-marked, and the EAD
computed from it by the module's own engine. The same seed gives the same bytes. The figures are invented; nothing here is a bank's position.

It also writes the bank's own SA-CCR figures for twelve netting sets of the last date (the kind ``sa-ccr``, the table ``credit.sa-ccr`` of
the lake ``demo``): the module's figures moved by up to 3 % either way, as another engine's would be, so that the SA-CCR page shows a
difference beside the module's figure.

    python modules/sa_ccr_py/tools/generate_data.py [--seed 13] [--cut 2027-01-05] [--days 2026-12-16,2026-12-17,2026-12-18]
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import shutil
import sys
from datetime import date
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_ccr import engines, maths  # noqa: E402
from sa_ccr.params import Rules  # noqa: E402
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402

CCY = ["USD", "EUR", "CAD", "GBP", "JPY"]
PAIRS = ["EURUSD", "USDCAD", "GBPUSD", "USDJPY", "EURCAD"]
RATINGS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]
NAMES = [f"Issuer {i:02d}" for i in range(1, 41)]
EQUITIES = [f"Stock {i:02d}" for i in range(1, 31)] + ["S&P/TSX 60", "S&P 500", "EURO STOXX 50"]
COMMODITIES = [("ENERGY", "OIL_GAS", "Crude oil"), ("ENERGY", "OIL_GAS", "Natural gas"), ("ENERGY", "ELECTRICITY", "Power"),
               ("METALS", "METALS", "Gold"), ("METALS", "METALS", "Copper"), ("AGRICULTURAL", "AGRICULTURAL", "Wheat"),
               ("AGRICULTURAL", "AGRICULTURAL", "Corn"), ("OTHER", "OTHER", "Freight")]
SOURCE = "sa_ccr_py synthetic sample (seed {seed})"
CLASS_NAMES = {"IR": "Interest rate", "FX": "Foreign exchange", "CREDIT": "Credit", "EQUITY": "Equity", "COMMODITY": "Commodity"}
CURRENCIES = {"AUD", "CAD", "CHF", "EUR", "GBP", "JPY", "USD"}      # the hedging sets the supplied kind's contract lists


def supplied(ead: list[dict], rnd: random.Random, day: str, src: str, count: int = 12) -> list[dict]:
    """The bank's own SA-CCR figures (kind sa-ccr) for the first ``count`` netting sets: each moved by up to 3 % from the module's, two left equal."""
    out = []
    for i, ns in enumerate([r for r in ead if r["LEVEL"] == "NETTING_SET"][:count]):
        f = 1.0 if i < 2 else 1 + rnd.uniform(-0.03, 0.03)
        mine = [r for r in ead if r.get("NETTING_SET_ID") == ns["NETTING_SET_ID"]]
        ead_s = round(ns["EAD"] * f)
        out.append({"CALC_ID": f"SACCR-{ns['NETTING_SET_ID']}", "REPLACEMENT_COST": round(ns["RC"] * f), "ADD_ON": round(ns["ADDON"] * f),
                    "MULTIPLIER": round(ns["MULTIPLIER"], 4), "EAD": ead_s, "RWA": ead_s,           # a 100 % risk weight
                    "ADD_ONS": [{"ASSET_CLASS": CLASS_NAMES[r["ASSET_CLASS"]], "ADD_ON": round(r["ADDON"] * f)} for r in mine if r["LEVEL"] == "ASSET_CLASS"],
                    "HEDGING_SETS": [{"ASSET_CLASS": CLASS_NAMES[r["ASSET_CLASS"]], "HEDGING_SET": r["HEDGING_SET"], "EFFECTIVE_NOTIONAL": round(r["EFFECTIVE_NOTIONAL"]),
                                      "SF": round(r["ADDON"] / abs(r["EFFECTIVE_NOTIONAL"]), 6)}
                                     for r in mine if r["LEVEL"] == "HEDGING_SET" and r["HEDGING_SET"] in CURRENCIES and r["EFFECTIVE_NOTIONAL"]],
                    "NETTING_SET": ns["NETTING_SET_ID"], "ALPHA": 1.4, "business_date": day, "source": src})
    return out


def write_jsonl(path: Path, rows: list[dict]) -> None:
    """One JSON object a line, UTF-8, gzip with mtime 0 (the same rows give the same bytes)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as g:
        for r in rows:
            g.write((json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))


def netting_sets(rnd: random.Random) -> list[dict]:
    out = []
    for i in range(1, 301):
        margined = rnd.random() < 0.4
        cleared = margined and rnd.random() < 0.1
        out.append({"NETTING_SET_ID": f"NS-{i:04d}", "COUNTERPARTY_ID": f"CP-{(i - 1) % 120 + 1:03d}", "MARGINED": margined, "CLEARED": cleared,
                    "THRESHOLD": float(rnd.choice([0, 0, 250_000, 1_000_000])) if margined else 0.0,
                    "MTA": float(rnd.choice([0, 100_000, 250_000, 500_000])) if margined else 0.0,
                    "NICA": float(round(rnd.uniform(-2e5, 3e6), -3)) if margined and rnd.random() < 0.6 else 0.0,
                    "VM_HELD": 0.0, "MPOR_DAYS": float(rnd.choice([0, 0, 0, 15])) if margined else 0.0,
                    "MARGIN_FREQUENCY_DAYS": float(rnd.choice([1, 1, 1, 5])) if margined else 1.0,
                    "DISPUTES": rnd.choice([0, 0, 0, 0, 3]) if margined else 0, "ILLIQUID_COLLATERAL": margined and rnd.random() < 0.05,
                    "REPORTING_CCY": "CAD"})
    return out


def trade(rnd: random.Random, n: int, ns: dict) -> dict:
    t = {"TRADE_ID": f"TRD-{n:05d}", "NETTING_SET_ID": ns["NETTING_SET_ID"], "COUNTERPARTY_ID": ns["COUNTERPARTY_ID"], "ASSET_CLASS": None,
         "HEDGING_SET": None, "SUBCLASS": None, "REFERENCE": None, "IS_INDEX": False, "TRANSACTION_TYPE": "LINEAR",
         "DIRECTION": rnd.choice(["LONG", "SHORT"]), "NOTIONAL": None, "START_YEARS": None, "END_YEARS": None, "MATURITY_YEARS": None,
         "EXERCISE_YEARS": None, "OPTION_TYPE": None, "BOUGHT_SOLD": None, "STRIKE": None, "UNDERLYING_PRICE": None, "SHIFT": None,
         "ATTACHMENT": None, "DETACHMENT": None, "MTM": None, "REPORTING_CCY": "CAD"}
    cls = rnd.choices(["IR", "FX", "CREDIT", "EQUITY", "COMMODITY"], [45, 25, 12, 10, 8])[0]
    t["ASSET_CLASS"] = cls
    notional = float(round(rnd.lognormvariate(16.5, 0.9), -4))
    t["NOTIONAL"] = notional
    life = round(rnd.uniform(0.2, 15.0), 4)
    if cls == "IR":
        t["HEDGING_SET"] = rnd.choice(CCY)
        start = round(rnd.choice([0.0, 0.0, 0.0, rnd.uniform(0.25, 2.0)]), 4)
        t.update(START_YEARS=start, END_YEARS=round(start + life, 4), MATURITY_YEARS=round(start + life, 4))
        u = rnd.random()
        if u < 0.1:
            t.update(TRANSACTION_TYPE="OPTION", OPTION_TYPE=rnd.choice(["CALL", "PUT"]), BOUGHT_SOLD=rnd.choice(["BOUGHT", "SOLD"]),
                     EXERCISE_YEARS=start or 1.0, UNDERLYING_PRICE=round(rnd.uniform(0.01, 0.05), 4), STRIKE=round(rnd.uniform(0.01, 0.05), 4),
                     DIRECTION=None)
            if not start:
                t.update(START_YEARS=1.0, END_YEARS=round(1.0 + life, 4), MATURITY_YEARS=round(1.0 + life, 4))
        elif u < 0.15:
            t.update(TRANSACTION_TYPE="BASIS", HEDGING_SET=t["HEDGING_SET"] + "-SOFR/TERM")
    elif cls == "FX":
        t.update(HEDGING_SET=rnd.choice(PAIRS), MATURITY_YEARS=round(rnd.uniform(0.05, 3.0), 4))
        if rnd.random() < 0.15:
            t.update(TRANSACTION_TYPE="OPTION", OPTION_TYPE=rnd.choice(["CALL", "PUT"]), BOUGHT_SOLD=rnd.choice(["BOUGHT", "SOLD"]), DIRECTION=None,
                     EXERCISE_YEARS=t["MATURITY_YEARS"], UNDERLYING_PRICE=1.0, STRIKE=round(rnd.uniform(0.9, 1.1), 4))
    elif cls == "CREDIT":
        idx = rnd.random() < 0.25
        t.update(IS_INDEX=idx, SUBCLASS=rnd.choice(["IG", "IG", "SG"]) if idx else rnd.choice(RATINGS),
                 REFERENCE=rnd.choice(["CDX.NA.IG", "CDX.NA.HY", "iTraxx Europe"]) if idx else rnd.choice(NAMES), START_YEARS=0.0)
        life = round(rnd.uniform(1.0, 10.0), 4)
        t.update(END_YEARS=life, MATURITY_YEARS=life)
        if idx and rnd.random() < 0.2:
            a = rnd.choice([0.0, 0.03, 0.07, 0.15])
            t.update(TRANSACTION_TYPE="CDO_TRANCHE", ATTACHMENT=a, DETACHMENT=round(a + rnd.choice([0.03, 0.04, 0.08]), 2))
    elif cls == "EQUITY":
        ref = rnd.choice(EQUITIES)
        t.update(REFERENCE=ref, IS_INDEX=not ref.startswith("Stock"), MATURITY_YEARS=round(rnd.uniform(0.1, 3.0), 4))
        u = rnd.random()
        if u < 0.3:
            p = round(rnd.uniform(20, 200), 2)
            t.update(TRANSACTION_TYPE="OPTION", OPTION_TYPE=rnd.choice(["CALL", "PUT"]), BOUGHT_SOLD=rnd.choice(["BOUGHT", "SOLD"]), DIRECTION=None,
                     EXERCISE_YEARS=t["MATURITY_YEARS"], UNDERLYING_PRICE=p, STRIKE=round(p * rnd.uniform(0.8, 1.2), 2))
        elif u < 0.35:
            t.update(TRANSACTION_TYPE="VOLATILITY", HEDGING_SET="VOL-" + ref)
    else:
        hs, sub, ref = rnd.choice(COMMODITIES)
        t.update(HEDGING_SET=hs, SUBCLASS=sub, REFERENCE=ref, MATURITY_YEARS=round(rnd.uniform(0.1, 4.0), 4))
    t["MTM"] = float(round(rnd.gauss(0, 0.015) * notional, 2))
    return t


def day_of(book: list[dict], sets: list[dict], days_on: int, rnd: random.Random, day: str, src: str) -> tuple[list[dict], list[dict]]:
    """The book ``days_on`` days later: every time shorter by days_on / 365 (a trade past its maturity drops out), MTM re-marked."""
    dt = days_on / 365.0
    trades = []
    for t in book:
        if t["MATURITY_YEARS"] - dt <= 0.003:
            continue
        r = dict(t)
        for k in ("START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS"):
            if r[k] is not None:
                r[k] = round(max(r[k] - dt, 0.0), 6)
        if r["TRANSACTION_TYPE"] == "OPTION" and (r["EXERCISE_YEARS"] or 0) <= 0:
            continue
        if r["TRANSACTION_TYPE"] == "OPTION" and r["SHIFT"] is None:
            r["SHIFT"] = 0.0                                    # no shift (para 134): written, so every day's table holds the SHIFT column
        r["MTM"] = float(round(r["MTM"] + rnd.gauss(0, 0.002) * r["NOTIONAL"], 2))
        r["TRADE_ID"] = r["TRADE_ID"]
        trades.append({**r, "business_date": day, "source": src})
    by = {}
    for t in trades:
        by[t["NETTING_SET_ID"]] = by.get(t["NETTING_SET_ID"], 0.0) + t["MTM"]
    terms = []
    for s in sets:
        r = dict(s)
        if r["MARGINED"]:                                   # variation margin called on yesterday's value, above the threshold and MTA
            v = by.get(r["NETTING_SET_ID"], 0.0) * rnd.uniform(0.9, 1.0)
            vm = max(v - r["THRESHOLD"], 0.0) if v > 0 else min(v + r["THRESHOLD"], 0.0)
            r["VM_HELD"] = float(round(vm if abs(vm) >= r["MTA"] else 0.0, 2))
        terms.append({**r, "business_date": day, "source": src})
    return terms, trades


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--cut", help="the release date: the last 10 business days ending at it (also DRISHTI_CUT_DATE)")
    ap.add_argument("--days", default="2026-12-16,2026-12-17,2026-12-18")
    a = ap.parse_args(argv)
    rules = Rules.load()
    rnd = random.Random(a.seed)
    sets = netting_sets(rnd)
    book, n = [], 0
    for s in sets:
        for _ in range(rnd.choice([1, 2, 3, 5, 8, 10, 12, 15, 20, 25])):
            n += 1
            book.append(trade(rnd, n, s))
    dest = MODULE / "data" / "testdata" / "sa_ccr_py"
    shutil.rmtree(dest, ignore_errors=True)
    bank = dest / "sa-ccr"                                              # the bank's own figures, loaded into credit.sa-ccr of the lake demo
    cut = sample_dates.cut_date(a.cut)
    labels = a.days.split(",")
    days = sample_dates.plan(cut, labels)
    first = date.fromisoformat(labels[0])
    src = SOURCE.format(seed=a.seed)
    total = 0
    for d, label in days:                                              # a day is seeded and aged by its label (tools/sample_dates.py)
        terms, trades = day_of(book, sets, (date.fromisoformat(label) - first).days, random.Random(f"{a.seed}-{label}"), d, src)
        s, t = engines.book_of(terms, trades, d)
        ead = engines.ead_rows(maths.ead_all(s, t, rules), d, rules)
        for kind, rows in (("saccr-netting-sets", terms), ("saccr-trades", trades), ("saccr-ead", ead)):
            write_jsonl(dest / kind / f"{kind}.{d}.jsonl.gz", rows)
            total += len(rows)
            print(f"{d} {kind:18} {len(rows):5} rows")
        print(f"{d} EAD {ead[0]['EAD']:,.0f} over {ead[0]['NETTING_SETS']} netting sets")
    mine = supplied(ead, random.Random(f"{a.seed}-supplied"), days[-1][0], "bank's own SA-CCR engine (synthetic sample)")
    write_jsonl(bank / f"sa-ccr.{days[-1][0]}.jsonl.gz", mine)
    print(f"{days[-1][0]} sa-ccr (supplied)  {len(mine):5} rows")
    print(f"{total} rows in all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
