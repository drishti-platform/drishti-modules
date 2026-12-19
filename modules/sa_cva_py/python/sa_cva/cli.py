# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. The command line of the module: ``python -m sa_cva kinds|capital|explain|playground``. ``capital`` and ``explain`` read the module's own test data (or a folder
you name with ``--data``, laid out as ``<kind>/<kind>.<date>.jsonl[.gz]``) and call the same maths the engines call; nothing is installed and nothing
is sent anywhere. The engines write the kinds on a server; this is how to look at the figures without one. ``playground`` prints what the SA-CVA
Playground shows (the demo book, or one netting set with ``--netting-set`` and ``--day``), from the same code the engines answer the page with."""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

from . import engines, explain, maths, playground as play
from .params import ParamsError, Rules
from .schema import OUTPUTS

MODULE = Path(__file__).resolve().parent.parent.parent
INPUTS = ("cva-sensitivities", "cva-exposures")


def read_kind(data: Path, kind: str, day: str) -> list[dict]:
    """The rows of ``kind`` for ``day`` from ``<data>/<kind>/<kind>.<day>.jsonl[.gz]``; an empty list when the file is not there."""
    for suffix in (".jsonl.gz", ".jsonl"):
        f = data / kind / f"{kind}.{day}{suffix}"
        if f.is_file():
            with (gzip.open(f, "rt", encoding="utf-8") if suffix.endswith("gz") else open(f, encoding="utf-8")) as fh:
                return [json.loads(line) for line in fh if line.strip()]
    return []


def capital(data: Path, day: str, out=None, rules: Rules | None = None) -> int:
    out = out or sys.stdout
    rules = rules or Rules.load()
    sens = engines.sens_of(read_kind(data, "cva-sensitivities", day), day)
    exposures = engines.exposures_of(read_kind(data, "cva-exposures", day), day)
    if not sens and not exposures:
        print(f"no sensitivities or exposures for {day} in {data}", file=out)
        return 1
    if sens:
        sa = maths.sa_cva(sens, rules)
        print(f"SA-CVA capital {day}: {sa.capital:,.2f}  (parameters version {rules.version}, OSFI CAR 2027 Ch.8)", file=out)
        for c in sa.classes:
            print(f"  {c.risk_class:3} {c.sens_type:5} {c.capital:>16,.2f}  ({len(c.buckets)} buckets)", file=out)
    if exposures:
        ba = maths.ba_cva(exposures, rules)
        print(f"BA-CVA reduced capital {day}: {ba.capital:,.2f}  ({len(ba.counterparties)} counterparties, K_reduced {ba.k_reduced:,.2f})", file=out)
    return 0


def explain_day(data: Path, day: str, risk_class: str, out=None, rules: Rules | None = None) -> int:
    out = out or sys.stdout
    rules = rules or Rules.load()
    sens = engines.sens_of(read_kind(data, "cva-sensitivities", day), day)
    result = maths.sa_cva(sens, rules) if sens else None
    if result is None:
        print(f"no sensitivities for {day} in {data}", file=out)
        return 1
    shown = [b for c in result.classes for b in c.buckets if b.risk_class == risk_class.upper()]
    if not shown:
        print(f"no {risk_class.upper()} buckets on {day}; the classes are {', '.join(sorted({c.risk_class for c in result.classes}))}", file=out)
        return 1
    for b in shown:
        print(explain.explain_text(b, rules), file=out)
    return 0


def playground(data: Path, day: str, netting_set: str, what_if: dict, out=None) -> int:
    """The Playground in text: the headline, each class's waterfall, each bucket with its cap, and the BA-CVA beside it."""
    out = out or sys.stdout
    rules = play.what_if(Rules.load(), what_if)
    if netting_set:
        book, day = play.book_of_lake(read_kind(data, "cva-sensitivities", day), day, netting_set)
        expo = play.exposures_of_lake(read_kind(data, "cva-exposures", day), day, netting_set)[0]
        name = f"netting set {netting_set} of {day}"
    else:
        book, expo, name = play.demo_book(), play.demo_exposures(), f"demo book {play.demo_name()}"
    rows = play.sacva_answer(book, rules, day)
    t = play.summary(rows)
    ba = play.bacva_answer(expo, rules, day, sa_cva=t["capital"])[-1]
    print(f"SA-CVA Playground, {name}: {len(book)} rows, parameters version {rules.version}"
          + (f", what-if {', '.join(f'{k} {v:g}' for k, v in what_if.items())}" if what_if else ""), file=out)
    print(f"  SA-CVA capital {t['capital']:,.2f}   without the hedges {t['unhedged']:,.2f}   buckets capped {t['capped']} of {t['buckets']}   "
          f"m_CVA {t['m_cva']:g}", file=out)
    print(f"  BA-CVA (reduced) {ba['CAPITAL']:,.2f}   SA-CVA / BA-CVA {ba['RATIO']:.2f}", file=out)
    for c in (r for r in rows if r["LEVEL"] == "CLASS"):
        g = "" if c["GAMMA"] is None else f" (γ {c['GAMMA']:g})"
        print(f"  {c['RISK_CLASS']:3} {c['SENS_TYPE']:5} √ΣK_b² {c['ROOT_OWN']:>12,.2f}  + cross{g} {c['GAMMA_ADDS']:>11,.2f}  + m_CVA {c['M_ADDS']:>9,.2f}"
              f"  = {c['CAPITAL']:>12,.2f}", file=out)
        for b in (r for r in rows if r["LEVEL"] == "BUCKET" and (r["RISK_CLASS"], r["SENS_TYPE"]) == (c["RISK_CLASS"], c["SENS_TYPE"])):
            print(f"      {b['RISK_CLASS']} {b['SENS_TYPE']} {b['BUCKET']:4} Σ WS {b['WS']:>12,.2f}  K_b {b['K_B']:>12,.2f}  S_b {b['S_B']:>12,.2f}"
                  + ("  capped" if b["CAPPED"] else ""), file=out)
    return 0


def main(argv=None, out=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m sa_cva", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds and their columns")
    for name in ("capital", "explain"):
        p = sub.add_parser(name)
        p.add_argument("--day", required=True, help="the business date, YYYY-MM-DD")
        p.add_argument("--data", default=str(MODULE / "data" / "testdata" / "sa_cva_py"), help="a folder of <kind>/<kind>.<date>.jsonl[.gz]")
        if name == "explain":
            p.add_argument("--class", dest="risk_class", default="IR", help="IR, FX or CCS")
    p = sub.add_parser("playground", help="what the SA-CVA Playground shows: the demo book, or one netting set of a day")
    p.add_argument("--netting-set", default="", help="a netting set of the test data (as NS-003); absent: the demo book")
    p.add_argument("--day", default="", help="the business date of --netting-set, YYYY-MM-DD")
    p.add_argument("--data", default=str(MODULE / "data" / "testdata" / "sa_cva_py"), help="a folder of <kind>/<kind>.<date>.jsonl[.gz]")
    for name in play.WHAT_IF_PARAMS:
        p.add_argument(f"--{name}", type=float, default=None, help=f"a what-if value of {play.WHAT_IF_PARAMS[name]}")
    a = ap.parse_args(argv)
    out = out or sys.stdout
    try:
        if a.cmd == "kinds":
            for kind, cols in OUTPUTS.items():
                print(f"{kind}: {', '.join(n for n, _ in cols)}", file=out)
            print(f"inputs: {', '.join(INPUTS)}", file=out)
            return 0
        if a.cmd == "capital":
            return capital(Path(a.data), a.day, out)
        if a.cmd == "playground":
            if a.netting_set and not a.day:
                print("refused: --netting-set needs --day", file=out)
                return 2
            wi = {n: getattr(a, n.replace("-", "_")) for n in play.WHAT_IF_PARAMS if getattr(a, n.replace("-", "_")) is not None}
            return playground(Path(a.data), a.day, a.netting_set, wi, out)
        return explain_day(Path(a.data), a.day, a.risk_class, out)
    except (ParamsError, maths.MathsError, play.PlaygroundError) as e:
        print(f"refused: {e}", file=out)
        return 2


if __name__ == "__main__":
    sys.exit(main())
