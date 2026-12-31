# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The command line of the module: ``python -m sa_ccr kinds|ead|explain|playground|proxy``. ``ead`` and ``explain`` read the module's own test data
(or a folder you name with ``--data``, laid out as ``<kind>/<kind>.<date>.jsonl[.gz]``) and call the same code the engine calls; nothing is
installed and nothing is sent anywhere. The engine writes the kind on a server; this is how to look at the figures without one. ``playground``
prints what the Playground shows (the demo book, or one netting set with ``--netting-set``), ``proxy`` the exposure what-if's scale of one trade."""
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
DATA = MODULE / "data" / "testdata" / "sa_ccr_py"
INPUTS = ("saccr-trades", "saccr-netting-sets")


def read_kind(data: Path, kind: str, day: str) -> list[dict]:
    """The rows of ``kind`` for ``day`` from ``<data>/<kind>/<kind>.<day>.jsonl[.gz]``; an empty list when the file is not there."""
    for suffix in (".jsonl.gz", ".jsonl"):
        f = data / kind / f"{kind}.{day}{suffix}"
        if f.is_file():
            with (gzip.open(f, "rt", encoding="utf-8") if suffix.endswith("gz") else open(f, encoding="utf-8")) as fh:
                return [json.loads(line) for line in fh if line.strip()]
    return []


def results(data: Path, day: str, rules: Rules) -> list:
    sets, trades = engines.book_of(read_kind(data, "saccr-netting-sets", day), read_kind(data, "saccr-trades", day), day)
    if not sets:
        raise play.PlaygroundError(f"no netting sets for {day} in {data} [SACCR-D21]")
    return maths.ead_all(sets, trades, rules)


def ead(data: Path, day: str, top: int, out=None) -> int:
    out = out or sys.stdout
    rules = Rules.load()
    rs = results(data, day, rules)
    rows = engines.ead_rows(rs, day, rules)
    t = rows[0]
    print(f"SA-CCR EAD {day}: {t['EAD']:,.0f}  RC {t['RC']:,.0f}  PFE {t['PFE']:,.0f}  ({t['NETTING_SETS']} netting sets, {t['TRADES']} trades; "
          f"parameters version {rules.version}, OSFI CAR Ch.7)", file=out)
    for c in (r for r in rows if r["LEVEL"] == "ASSET_CLASS" and not r["NETTING_SET_ID"]):
        print(f"  add-on {c['ASSET_CLASS']:9} {c['ADDON']:>18,.0f}  ({c['NETTING_SETS']} netting sets)", file=out)
    print(f"  largest {top} netting sets:", file=out)
    for r in sorted(rs, key=lambda r: -r.ead)[:top]:
        ns = r.netting_set
        print(f"    {ns.netting_set} {ns.counterparty:8} {'margined  ' if ns.margined else 'unmargined'} EAD {r.ead:>16,.0f}  RC {r.rc:>14,.0f}  "
              f"PFE {r.pfe:>14,.0f}" + ("  capped" if r.capped else ""), file=out)
    return 0


def explain_set(data: Path, day: str, netting_set: str, out=None) -> int:
    out = out or sys.stdout
    rules = Rules.load()
    sets, trades = engines.book_of([r for r in read_kind(data, "saccr-netting-sets", day) if r.get("NETTING_SET_ID") == netting_set],
                                   read_kind(data, "saccr-trades", day), day)
    if not sets:
        print(f"refused: no netting set {netting_set} on {day} in {data}", file=out)
        return 2
    r = maths.netting_set_ead(sets[0], [t for t in trades if t.netting_set == netting_set], rules)
    print(explain.explain_text(r, rules), file=out)
    return 0


def playground(data: Path, day: str, netting_set: str, what_if: dict, out=None) -> int:
    """The Playground in text: the headline, the add-ons and the steps."""
    out = out or sys.stdout
    rules = play.what_if(Rules.load(), what_if)
    if netting_set:
        terms, book, day = play.book_of_lake(read_kind(data, "saccr-netting-sets", day), read_kind(data, "saccr-trades", day), day, netting_set)
        name = f"netting set {netting_set} of {day}"
    else:
        (terms, book), name = play.demo_book(), f"demo book {play.demo_name()}"
    rows = play.answer(terms, book, rules, day)
    s = next(r for r in rows if r["LEVEL"] == "SET")
    print(f"SA-CCR Playground, {name}: {len(book)} trades, parameters version {rules.version}"
          + (f", what-if {', '.join(f'{k} {v:g}' for k, v in what_if.items())}" if what_if else ""), file=out)
    print(f"  EAD {s['EAD']:,.2f}   RC {s['RC']:,.2f}   PFE {s['PFE']:,.2f}   add-on {s['ADDON']:,.2f}   multiplier {s['MULTIPLIER']:.6f}"
          + (f"   MPOR {s['MPOR']:g} days" if s["MARGINED"] else "") + ("   capped" if s["CAPPED"] else ""), file=out)
    for c in (r for r in rows if r["LEVEL"] == "ASSET_CLASS"):
        print(f"  add-on {c['ASSET_CLASS']:9} {c['ADDON']:>16,.2f}  [{c['PARA']}]", file=out)
    return 0


def proxy(asset_class: str, notional: float, delta: float, life: float, out=None) -> int:
    out = out or sys.stdout
    r = play.proxy_rows([{"ID": "C1", "ASSET_CLASS": asset_class, "NOTIONAL": notional, "DELTA": delta, "LIFE_YEARS": life}], Rules.load(), "")[0]
    sd = "" if r["SD"] is None else f" x SD {r['SD']:.6f}"
    print(f"{asset_class!r} reads as {r['ASSET_CLASS']}{(' ' + r['SUBCLASS']) if r['SUBCLASS'] else ''}: scale = SF {r['SF']:.2%} x d ({abs(notional):,.0f}{sd} = "
          f"{r['ADJUSTED_NOTIONAL']:,.2f}) x |delta| {abs(delta):g} = {r['SCALE']:,.2f}  [{r['PARA']}]", file=out)
    return 0


def main(argv=None, out=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m sa_ccr", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds and their columns")
    p = sub.add_parser("ead", help="the EAD of a day: the total, each asset class's add-on and the largest netting sets")
    p.add_argument("--day", required=True, help="the business date, YYYY-MM-DD")
    p.add_argument("--top", type=int, default=10, help="how many of the largest netting sets to list")
    p.add_argument("--data", default=str(DATA), help="a folder of <kind>/<kind>.<date>.jsonl[.gz]")
    p = sub.add_parser("explain", help="one netting set of a day, step by step, each step with its paragraph")
    p.add_argument("--day", required=True, help="the business date, YYYY-MM-DD")
    p.add_argument("--netting-set", required=True, help="the netting set, as NS-0007")
    p.add_argument("--data", default=str(DATA), help="a folder of <kind>/<kind>.<date>.jsonl[.gz]")
    p = sub.add_parser("playground", help="what the Playground shows: the demo book, or one netting set of a day")
    p.add_argument("--netting-set", default="", help="a netting set of the test data; absent: the demo book")
    p.add_argument("--day", default="", help="the business date of --netting-set (blank: the latest)")
    p.add_argument("--data", default=str(DATA), help="a folder of <kind>/<kind>.<date>.jsonl[.gz]")
    for name in play.WHAT_IF_PARAMS:
        p.add_argument(f"--{name}", type=float, default=None, help=f"a what-if value of {play.WHAT_IF_PARAMS[name]}")
    p = sub.add_parser("proxy", help="the exposure what-if's SA-CCR scale of one trade")
    p.add_argument("--asset-class", required=True, help="the asset class in words, as the trade names it (Rates, FX, Credit ...)")
    p.add_argument("--notional", type=float, required=True)
    p.add_argument("--delta", type=float, default=1.0)
    p.add_argument("--life-years", type=float, default=1.0)
    a = ap.parse_args(argv)
    out = out or sys.stdout
    try:
        if a.cmd == "kinds":
            for kind, cols in OUTPUTS.items():
                print(f"{kind}: {', '.join(n for n, _ in cols)}", file=out)
            print(f"inputs: {', '.join(INPUTS)}", file=out)
            return 0
        if a.cmd == "ead":
            return ead(Path(a.data), a.day, a.top, out)
        if a.cmd == "explain":
            return explain_set(Path(a.data), a.day, a.netting_set, out)
        if a.cmd == "proxy":
            return proxy(a.asset_class, a.notional, a.delta, a.life_years, out)
        if a.netting_set and not a.day:
            a.day = max((f.name.split(".")[1] for f in DATA.glob("saccr-trades/*.jsonl.gz")), default="") if Path(a.data) == DATA else ""
        wi = {n: getattr(a, n.replace("-", "_")) for n in play.WHAT_IF_PARAMS if getattr(a, n.replace("-", "_")) is not None}
        return playground(Path(a.data), a.day, a.netting_set, wi, out)
    except (ParamsError, maths.MathsError, play.PlaygroundError, engines.ComputeError) as e:
        print(f"refused: {e}", file=out)
        return 2


if __name__ == "__main__":
    sys.exit(main())
