# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The command line of the module: ``python -m energy_analytics check|explain|kinds``. ``check`` never installs anything; the outputs are computed by the
engines in the kernel's worker pool, not here."""
from __future__ import annotations

import argparse
import importlib.metadata as md
import re
import sys
from pathlib import Path

from .version import SOURCE, VERSION

MODULE = Path(__file__).resolve().parent.parent.parent


def host_requires() -> dict:
    """{distribution: condition} of ``python.host-requires`` in module.yaml: the one place the module declares what the node's Python must have."""
    import yaml
    m = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8")) or {}
    return dict(((m.get("python") or {}).get("host-requires")) or {})


def _ver(text: str) -> tuple:
    nums = [int(x) for x in re.match(r"[0-9]+(?:\.[0-9]+)*", text.strip()).group(0).split(".")]
    while nums and nums[-1] == 0:
        nums.pop()
    return tuple(nums)


def meets(have: str, condition: str) -> bool:
    """True when the installed version meets every clause of the condition (``>=2.0,<3``)."""
    for clause in condition.split(","):
        m = re.fullmatch(r"\s*(>=|<=|==|>|<)\s*(\S+)\s*", clause)
        if not m or not {">=": _ver(have) >= _ver(m.group(2)), "<=": _ver(have) <= _ver(m.group(2)), "==": _ver(have) == _ver(m.group(2)),
                         ">": _ver(have) > _ver(m.group(2)), "<": _ver(have) < _ver(m.group(2))}[m.group(1)]:
            return False
    return True


def check(out=None) -> int:
    """What this Python has of the module's host libraries and what is missing; prints the install command and exits 1 when something is missing.
    Installs nothing (the kernel makes the same check when it starts the module, and refuses it with the same words)."""
    out = out or sys.stdout
    missing = []
    print(f"energy_analytics_py {VERSION} on Python {sys.version.split()[0]}", file=out)
    for dist, cond in host_requires().items():
        try:
            have = md.version(dist)
        except md.PackageNotFoundError:
            have = None
        ok = have is not None and meets(have, cond)
        print(f"  {'ok     ' if ok else 'MISSING'} {dist:10} needs {cond:10} installed {have or '-'}", file=out)
        if not ok:
            missing.append(f"{dist}{cond}")
    if missing:
        print("install (run it yourself; this command never installs):", file=out)
        print("  python -m pip install " + " ".join(f'"{m}"' for m in missing), file=out)
        return 1
    return 0


def explain(kind: str, out=None) -> int:
    from .base import Params
    from .registry import ANALYTICS, IDS, READS, WORDS
    out = out or sys.stdout
    if kind not in ANALYTICS:
        print(f"unknown kind {kind}; one of {', '.join(ANALYTICS)}", file=out)
        return 2
    m = ANALYTICS[kind]
    print(f"{kind} ({WORDS[kind]})\n  key      {' + '.join(m.KEY)}\n  id       {IDS[kind]}\n  reads    {', '.join('energy.' + t for t in READS[kind])}", file=out)
    print(f"  method   {m.method(Params())}", file=out)
    return 0


def kinds(out=None) -> int:
    from .registry import ANALYTICS, READS, WORDS
    out = out or sys.stdout
    for k, m in ANALYTICS.items():
        print(f"{WORDS[k]:6} {k:17} key {' + '.join(m.KEY):40} reads {', '.join(READS[k])}", file=out)
    return 0


def parser() -> argparse.ArgumentParser:
    from .registry import ANALYTICS
    ap = argparse.ArgumentParser(prog="energy_analytics", description=f"{SOURCE}: statistics on the energy_markets tables (the kernel runs the engines; this reads the module)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check", help="the libraries this module needs from the node's Python (python.host-requires); prints the install command, never installs")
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
    return kinds(out)
