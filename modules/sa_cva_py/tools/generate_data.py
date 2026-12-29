# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. Writes the module's synthetic test data, seeded (default seed 12): for each sample date (at a release cut the last 10 business days, tools/sample_dates.py), 60 netting sets of 40 counterparties and
about a thousand CVA sensitivity rows (about a hundred of them hedges), then the two capital kinds computed from them by the module's own maths.
The same seed gives the same bytes. The figures are invented; nothing here is a bank's position.

    python modules/sa_cva_py/tools/generate_data.py [--seed 12] [--cut 2027-01-05] [--days 2026-12-04,2026-12-05,2026-12-06]
"""
from __future__ import annotations

import argparse
import gzip
import json
import random
import shutil
import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import engines, maths  # noqa: E402
from sa_cva.params import Rules  # noqa: E402
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402

SECTORS = {"SOV": "1A", "LOCAL": "1B", "FIN": "2", "BASIC": "3", "CONSUMER": "4", "TECH": "5", "HEALTH": "6", "OTHER": "7"}
CCY = ["USD", "EUR", "GBP", "CAD", "JPY", "BRL"]
IR_FACTORS = ["1Y", "2Y", "5Y", "10Y", "30Y", "INFL"]
TENORS = ["0.5Y", "1Y", "3Y", "5Y", "10Y"]
SOURCE = "sa_cva_py synthetic sample (seed {seed})"


def write_jsonl(path: Path, rows: list[dict]) -> None:
    """One JSON object a line, UTF-8, gzip with mtime 0 (the same rows give the same bytes)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as g:
        for r in rows:
            g.write((json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))


def counterparties(rnd: random.Random) -> list[dict]:
    sectors = list(SECTORS)
    return [{"COUNTERPARTY_ID": f"CP{i:03d}", "SECTOR": sectors[i % len(sectors)] if i % 3 else "FIN", "CREDIT_QUALITY": "IG" if rnd.random() < 0.75 else "HY_NR"}
            for i in range(1, 41)]


def day_rows(rnd: random.Random, day: str, cps: list[dict], seed: int) -> tuple[list[dict], list[dict]]:
    src = SOURCE.format(seed=seed)
    exposures, sens, n = [], [], 0

    def add(cp, ns, rc, st, bucket, factor, source, amount, name="", hedge_id=None):
        nonlocal n
        n += 1
        sens.append({"SENS_ID": f"SNS-{day.replace('-', '')}-{n:05d}", "business_date": day, "COUNTERPARTY_ID": cp["COUNTERPARTY_ID"], "NETTING_SET_ID": ns, "RISK_CLASS": rc,
                     "SENS_TYPE": st, "BUCKET": bucket, "RISK_FACTOR": factor, "SENS_SOURCE": source, "HEDGE_ID": hedge_id, "SENSITIVITY": round(amount, 2),
                     "REPORTING_CCY": "CAD", "REFERENCE_NAME": name or None, "CREDIT_QUALITY": cp["CREDIT_QUALITY"] if rc == "CCS" else None, "source": src})

    for i in range(1, 61):
        cp = cps[(i - 1) % len(cps)] if i <= 40 else cps[rnd.randrange(len(cps))]
        ns = f"NS-{i:03d}"
        exposures.append({"EXPOSURE_ID": f"EXP-{day.replace('-', '')}-{ns}", "NETTING_SET_ID": ns, "business_date": day, "COUNTERPARTY_ID": cp["COUNTERPARTY_ID"], "SECTOR": cp["SECTOR"], "CREDIT_QUALITY": cp["CREDIT_QUALITY"],
                          "EAD": round(rnd.uniform(2e5, 5e7), 2), "EFFECTIVE_MATURITY": round(rnd.uniform(0.5, 9.0), 2), "REPORTING_CCY": "CAD", "source": src})
        for ccy in rnd.sample(CCY, rnd.choice([1, 2])):
            for f in IR_FACTORS if ccy != "BRL" else ["PARALLEL", "INFL"]:
                add(cp, ns, "IR", "DELTA", ccy, f, "CVA", rnd.uniform(-3e4, 8e4))
            for f in ("VOL", "INFL"):
                add(cp, ns, "IR", "VEGA", ccy, f, "CVA", rnd.uniform(0, 5e3))
        if rnd.random() < 0.6:
            fx = rnd.choice(["EUR", "GBP", "JPY"])
            add(cp, ns, "FX", "DELTA", fx, "SPOT", "CVA", rnd.uniform(-5e4, 5e4))
            add(cp, ns, "FX", "VEGA", fx, "VOL", "CVA", rnd.uniform(0, 4e3))
        if rnd.random() < 0.5:
            for t in TENORS:
                add(cp, ns, "CCS", "DELTA", SECTORS[cp["SECTOR"]], t, "CVA", rnd.uniform(1e2, 4e3), cp["COUNTERPARTY_ID"])
    deltas = [s for s in sens if s["SENS_TYPE"] == "DELTA"]
    for k, s in enumerate(rnd.sample(deltas, min(100, len(deltas)))):
        cp = next(c for c in cps if c["COUNTERPARTY_ID"] == s["COUNTERPARTY_ID"])
        add(cp, s["NETTING_SET_ID"], s["RISK_CLASS"], s["SENS_TYPE"], s["BUCKET"], s["RISK_FACTOR"], "HEDGE", s["SENSITIVITY"] * rnd.uniform(0.3, 0.9),
            s["REFERENCE_NAME"] or "", f"HDG{k + 1:03d}")
    return exposures, sens


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--seed", type=int, default=12)
    ap.add_argument("--cut", help="the release date: the last 10 business days ending at it (also DRISHTI_CUT_DATE)")
    ap.add_argument("--days", default="2026-12-04,2026-12-05,2026-12-06")
    a = ap.parse_args(argv)
    rules = Rules.load()
    dest = MODULE / "data" / "testdata" / "sa_cva_py"
    shutil.rmtree(dest, ignore_errors=True)
    total = 0
    cut = sample_dates.cut_date(a.cut)
    for d in sample_dates.business_days(cut) if cut else a.days.split(","):
        rnd = random.Random(f"{a.seed}-{d}")
        exposures, sens = day_rows(rnd, d, counterparties(random.Random(a.seed)), a.seed)
        sa = engines.sacva_rows(maths.sa_cva(engines.sens_of(sens, d), rules), d, rules)
        ba = engines.bacva_rows(maths.ba_cva(engines.exposures_of(exposures, d), rules), d, rules)
        for kind, rows in (("cva-sensitivities", sens), ("cva-exposures", exposures), ("sacva-capital", sa), ("bacva-capital", ba)):
            write_jsonl(dest / kind / f"{kind}.{d}.jsonl.gz", rows)
            total += len(rows)
            print(f"{d} {kind:18} {len(rows):5} rows")
    print(f"{total} rows in all")
    return 0


if __name__ == "__main__":
    sys.exit(main())
