# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The command line of the module: ``python -m large_exposures kinds|run|explain|playground|osfi930``. ``run``, ``explain`` and ``osfi930`` read
the module's own test data (or a folder you name with ``--data``, laid out as ``<kind>/<kind>.<date>.jsonl[.gz]``; ``--saccr`` names a folder
holding the SA-CCR engine's ``saccr-ead``) and call the same code the engine calls; nothing is installed and nothing is sent anywhere. The engine
writes the kind on a server; this is how to look at the figures, or write the OSFI930-shaped files, without one."""
from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path

from . import engines, explain, maths, osfi930, playground as play, report
from .params import ParamsError, Rules
from .schema import OUTPUTS

MODULE = Path(__file__).resolve().parent.parent.parent
DATA = MODULE / "data" / "testdata" / "large_exposures_py"
INPUTS = ("le-counterparties", "le-exposures", "le-capital")


def read_kind(data: Path, kind: str, day: str | None = None) -> list[dict]:
    """The rows of ``kind`` for ``day`` (every day when None) from ``<data>/<kind>/<kind>.<day>.jsonl[.gz]``."""
    out = []
    for f in sorted((data / kind).glob(f"{kind}.{day or '*'}.jsonl*")):
        with (gzip.open(f, "rt", encoding="utf-8") if f.suffix == ".gz" else open(f, encoding="utf-8")) as fh:
            out += [json.loads(line) for line in fh if line.strip()]
    return out


def latest(data: Path) -> str:
    days = sorted({f.name.split(".")[1] for f in (data / "le-exposures").glob("le-exposures.*.jsonl*")})
    if not days:
        raise SystemExit(f"no le-exposures files under {data}")
    return days[-1]


def compute(data: Path, day: str, rules: Rules, saccr: Path | None = None, largest=None) -> maths.Run:
    cap, cps, xs = engines.book_of(read_kind(data, "le-counterparties", day), read_kind(data, "le-exposures", day),
                                   read_kind(data, "le-capital", day), day)
    sm = engines.saccr_map(read_kind(saccr, "saccr-ead"), day) if saccr else None
    return maths.run(cap, cps, xs, rules, sm, largest)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="python -m large_exposures", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds", help="the kinds and outputs with their columns")
    for name, help_ in (("run", "every counterparty and group of a date against Tier 1"), ("explain", "one counterparty or group step by step"),
                        ("osfi930", "the OSFI930-shaped worksheets: printed, or written as CSV and XLSX")):
        p = sub.add_parser(name, help=help_)
        p.add_argument("--date", help="the business date (default: the latest the data holds)")
        p.add_argument("--data", type=Path, default=DATA, help="the folder of the input kinds (default: the module's test data)")
        p.add_argument("--saccr", type=Path, help="a folder holding saccr-ead/ (the SA-CCR engine's output); without it the supplied EAD is used")
        p.add_argument("--largest", type=int, help="the length of the largest-exposures list (default: the parameter file's, 20)")
        p.add_argument("--json", action="store_true", help="the rows as JSON")
        if name == "explain":
            p.add_argument("entity", help="a group (GRP-CP-001) or a counterparty (CP-007)")
        if name == "osfi930":
            p.add_argument("--csv-dir", type=Path, help="write connected.csv and individual.csv here")
            p.add_argument("--xlsx", type=Path, help="write the two worksheets to this .xlsx file")
    p = sub.add_parser("playground", help="what the Playground shows for the demo book")
    p.add_argument("--entity", default="", help="the counterparty or group to explain (default: the largest)")
    p.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        rules = Rules.load()
        if a.cmd == "kinds":
            for k, cols in {**OUTPUTS, **engines.COLUMNS}.items():
                print(f"{k}: {', '.join(n for n, _ in cols)}")
            return 0
        if a.cmd == "playground":
            cap, cps, xs = play.demo_book()
            rows = play.answer(cap, cps, xs, rules, a.entity, source=play.demo_name())
            if a.json:
                print(json.dumps(rows, indent=1))
            else:
                for r in rows:
                    if r["LEVEL"] == "ENTITY":
                        print(f"{r['ENTITY_ID']:12} {r['ENTITY_NAME']:28} {explain.pc(r['SHARE_OF_TIER1']):>9} limit {explain.pc(r['LIMIT'])}"
                              + ("  BREACH" if r["BREACH"] else "") + (f"  exempt {explain.pc(r['EXEMPT_SHARE_OF_TIER1'])}" if r["EXEMPT_TOTAL"] else ""))
                    elif r["LEVEL"] == "STEP":
                        print(f"  {r['ROW_NO']}. {r['LABEL']}: {r['FORMULA']} [{r['PARA']}]")
            return 0
        day = a.date or latest(a.data)
        run = compute(a.data, day, rules, a.saccr, a.largest)
        if a.cmd == "run":
            rows = report.kind_rows(run, day, rules, "cli", OUTPUTS["large-exposures"])
            if a.json:
                print(json.dumps(rows, indent=1))
                return 0
            t = rows[0]
            print(f"{day}: Tier 1 {explain.m0(t['TIER1'])}, {t['LARGE_COUNT']} at or above 10 %, {t['BREACHES']} breach(es)")
            for e in run.entities:
                if e.in_largest or e.large or e.exempt_large:
                    flag = "  OVER LIMIT by " + explain.m0(e.over) if e.breach else ("  exempt " + e.exempt_code if e.exempt_large else "")
                    print(f"{(e.rank or '-')!s:>3} {e.entity_id:14} {e.name[:30]:30} {explain.pc(e.share if e.figures.net else e.exempt_share):>9}{flag}")
            return 0
        if a.cmd == "explain":
            e = run.entity(a.entity) or run.entity_of(a.entity)
            if e is None:
                print(f"refused: no counterparty or group {a.entity} on {day} [LEX-D20]", file=sys.stderr)
                return 2
            if a.json:
                print(json.dumps(report.explain_rows(run, e, rules, day, "cli"), indent=1))
            else:
                print(explain.explain_text(run, e, rules))
            return 0
        rows = report.osfi930_rows(run, day, "cli")
        if a.csv_dir:
            a.csv_dir.mkdir(parents=True, exist_ok=True)
            for name in ("CONNECTED", "INDIVIDUAL"):
                (a.csv_dir / f"{name.lower()}.csv").write_text(osfi930.to_csv(rows, name), encoding="utf-8")
            print(f"wrote {a.csv_dir / 'connected.csv'} and {a.csv_dir / 'individual.csv'}")
        if a.xlsx:
            a.xlsx.parent.mkdir(parents=True, exist_ok=True)
            a.xlsx.write_bytes(osfi930.to_xlsx(rows))
            print(f"wrote {a.xlsx}")
        if not a.csv_dir and not a.xlsx:
            print(json.dumps(rows, indent=1) if a.json else osfi930.to_csv(rows, "CONNECTED"), end="")
        return 0
    except (maths.MathsError, ParamsError, play.PlaygroundError, engines.ComputeError) as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
