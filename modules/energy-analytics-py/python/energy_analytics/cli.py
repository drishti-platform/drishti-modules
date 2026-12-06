# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The command line of the worker: ``python -m energy_analytics run|check|explain|kinds``. ``check`` never installs anything."""
from __future__ import annotations

import argparse
import importlib
import importlib.metadata as md
import json
import re
import sys
from datetime import date
from pathlib import Path

from .base import SOURCE, VERSION, Params
from .registry import ANALYTICS, IDS, PROMOTE, READS, WORDS
from .run import default_out, exit_code, run

PKG = Path(__file__).resolve().parent.parent


def requirements() -> list[tuple[str, str]]:
    """(distribution, floor) from python/requirements.txt."""
    out = []
    for line in (PKG / "requirements.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^([A-Za-z0-9_.-]+)\s*>=\s*([0-9][0-9.]*)", line.strip())
        if m:
            out.append((m.group(1), m.group(2)))
    return out


def _ver(text: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", text)[:3])


def check(out=None) -> int:
    """What is installed, what is missing; prints the install command and exits 1 when something is missing. Installs nothing."""
    out = out or sys.stdout
    missing = []
    print(f"energy-analytics-py {VERSION} on Python {sys.version.split()[0]}", file=out)
    for dist, floor in requirements():
        try:
            have = md.version(dist)
        except md.PackageNotFoundError:
            have = None
        ok = have is not None and _ver(have) >= _ver(floor)
        print(f"  {'ok     ' if ok else 'MISSING'} {dist:10} floor {floor:8} installed {have or '-'}", file=out)
        if not ok:
            missing.append(f"{dist}>={floor}")
    try:
        importlib.import_module("drishti_lake")
        print("  ok      drishti_lake (the Lake loader that writes the Delta tables)", file=out)
    except ImportError:
        print("  MISSING drishti_lake: add the Drishti Lake wheel to PYTHONPATH (a worker without it still writes the JSONL: run --no-load)", file=out)
    if missing:
        print("install (run it yourself; this command never installs):", file=out)
        print("  python -m pip install " + " ".join(f'"{m}"' for m in missing), file=out)
        return 1
    return 0


def explain(kind: str, out=None) -> int:
    out = out or sys.stdout
    if kind not in ANALYTICS:
        print(f"unknown kind {kind}; one of {', '.join(ANALYTICS)}", file=out)
        return 2
    m = ANALYTICS[kind]
    print(f"{kind} ({WORDS[kind]})\n  key      {' + '.join(m.KEY)}\n  id       {IDS[kind]}\n  reads    {', '.join('energy.' + t for t in READS[kind])}", file=out)
    print(f"  method   {m.method(Params())}", file=out)
    return 0


def kinds(out=None) -> int:
    out = out or sys.stdout
    for k, m in ANALYTICS.items():
        print(f"{WORDS[k]:6} {k:17} key {' + '.join(m.KEY):40} reads {', '.join(READS[k])}", file=out)
    return 0


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="energy_analytics", description=f"{SOURCE}: statistics on the energy-markets tables, as JSONL and Delta")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="compute the outputs of one day and load them")
    r.add_argument("--lake", required=True, help="the lake root folder (absolute); reads <lake>/energy/*, writes <lake>/energy-analytics-py/*")
    r.add_argument("--as-of", required=True, help="the business date, YYYY-MM-DD")
    r.add_argument("--out", help="the folder for the JSONL results (default <lake>/energy-analytics-py-results)")
    r.add_argument("--no-load", action="store_true", help="write the JSONL only")
    r.add_argument("--only", action="append", choices=list(ANALYTICS), help="one output (repeatable)")
    r.add_argument("--price-type", default=Params.price_type)
    r.add_argument("--threshold", type=float, default=Params.threshold, help="price-profile: hours above this price")
    r.add_argument("--json", action="store_true")
    sub.add_parser("check", help="the libraries and the loader this module needs; prints the install command, never installs")
    e = sub.add_parser("explain", help="the method, key and inputs of one output")
    e.add_argument("kind", choices=list(ANALYTICS))
    sub.add_parser("kinds", help="the outputs, their command words, keys and inputs")
    return ap


def main(argv=None, out=None) -> int:
    out = out or sys.stdout
    a = parser().parse_args(argv)
    if a.cmd == "check":
        return check(out)
    if a.cmd == "explain":
        return explain(a.kind, out)
    if a.cmd == "kinds":
        return kinds(out)
    try:
        day = date.fromisoformat(a.as_of)
        res = run(a.lake, day, a.out, not a.no_load, a.only, Params(price_type=a.price_type, threshold=a.threshold))
    except ValueError as e:
        print(f"energy-analytics-py: {e}", file=out)
        return 1
    if a.json:
        print(json.dumps([r.__dict__ for r in res], indent=2), file=out)
    else:
        for r in res:
            print(f"{r.kind:17} {r.status:8} {r.rows:5} rows  {r.file or r.note}", file=out)
    return exit_code(res)
