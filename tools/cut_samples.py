# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The release cut of the Python risk modules' samples: each module's generator writes the data of the cut (tools/sample_dates.py), then every
date the module's documents, examples, packs and console files name moves with it. Figures do not change (a day is seeded by its label), so no
golden needs regenerating.

    python tools/cut_samples.py --cut 2027-01-05
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import sample_dates

REPO = Path(__file__).resolve().parent.parent
MODULES = ["sa_ccr_py", "sa_cva_py", "large_exposures_py"]          # large exposures reads the SA-CCR sample: after it
QUARTERLY = {"large_exposures_py"}
#: never rewritten: the data (the generator's), the generators (their labels), tests (they read the data) and signed certificates
SKIP = ("data", "tests", "__pycache__", "generate_data.py", ".certificate.json")
TEXT = (".md", ".yaml", ".yml", ".json", ".html", ".py", ".js")


def moves(old: list[str], new: list[str], quarterly: bool) -> dict[str, str]:
    """Old date to new date: quarter ends to quarter ends, and the other days newest to newest."""
    out: dict[str, str] = {}
    if quarterly:
        was, now = ([d for d in sample_dates.quarter_ends(days[-1]) if d in days] for days in (old, new))
        out.update(zip(was[::-1], now[::-1]))
        old, new = [d for d in old if d not in was], [d for d in new if d not in now]
    out.update(zip(old[::-1], new[::-1]))
    return out


def _words(d: str) -> str:
    x = date.fromisoformat(d)
    return f"{x.day} {x:%B}"


def redate(text: str, mapping: dict[str, str]) -> str:
    """The text with every old date (2026-12-04, 20261204 and "4 December") replaced, all at once."""
    table: dict[str, str] = {}
    for a, b in mapping.items():
        table.update({a: b, a.replace("-", ""): b.replace("-", ""), _words(a): _words(b)})
    if not table:
        return text
    pattern = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    return re.sub(rf"(?<!\d)(?:{pattern})(?!\d)", lambda m: table[m.group(0)], text)


def cut(module: Path, day: str) -> dict[str, str]:
    old = sample_dates.written(module)
    subprocess.run([sys.executable, "-B", str(module / "tools" / "generate_data.py"), "--cut", day], cwd=REPO, check=True,
                   env={**os.environ, "DRISHTI_CUT_DATE": day})
    mapping = moves(old, sample_dates.written(module), module.name in QUARTERLY)
    for f in sorted(module.rglob("*")):
        if f.is_file() and f.suffix in TEXT and not any(f.name.endswith(s) if "." in s else s in f.relative_to(module).parts for s in SKIP):
            text = f.read_text(encoding="utf-8")
            moved = redate(text, mapping)
            if moved != text:
                f.write_text(moved, encoding="utf-8")
                print(f"  {f.relative_to(REPO)}")
    return mapping


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cut", required=True, help="the release date (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    for m in MODULES:
        print(m)
        cut(REPO / "modules" / m, a.cut)
    return 0


if __name__ == "__main__":
    sys.exit(main())
