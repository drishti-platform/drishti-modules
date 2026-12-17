# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. The command line of the module: ``python -m sa_cva kinds|capital|explain``. ``capital`` and ``explain`` read the module's own test data (or a folder
you name with ``--data``, laid out as ``<kind>/<kind>.<date>.jsonl[.gz]``) and call the same maths the engines call; nothing is installed and nothing
is sent anywhere. The engines write the kinds on a server; this is how to look at the figures without one."""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

from . import engines, explain, maths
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
        return explain_day(Path(a.data), a.day, a.risk_class, out)
    except (ParamsError, maths.MathsError) as e:
        print(f"refused: {e}", file=out)
        return 2


if __name__ == "__main__":
    sys.exit(main())
