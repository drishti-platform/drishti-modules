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

A cut that was stopped is run again with the same command: the old dates are saved before the data is generated, the moved documents are
written beside their files and renamed only when all are written, so a date never moves twice. Screenshots (docs/img) are not redrawn: the
cut lists them, to be taken again. It ends by running the sample-date check with the cut date set.

    python tools/cut_samples.py --cut 2027-01-05
"""
from __future__ import annotations

import argparse
import json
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
IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".svg")
STAGED = ".cut-new"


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
    """The text with every old date (2026-12-04, 20261204, "4 December 2026" and "4 December") replaced, all at once."""
    table: dict[str, str] = {}
    for a, b in mapping.items():
        table.update({a: b, a.replace("-", ""): b.replace("-", ""), _words(a): _words(b), f"{_words(a)} {a[:4]}": f"{_words(b)} {b[:4]}"})
    if not table:
        return text
    pattern = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    return re.sub(rf"(?<!\d)(?:{pattern})(?!\d)", lambda m: table[m.group(0)], text)


def _texts(module: Path):
    for f in sorted(module.rglob("*")):
        if f.is_file() and f.suffix in TEXT and not any(f.name.endswith(s) if "." in s else s in f.relative_to(module).parts for s in SKIP):
            yield f


def _generate(module: Path, day: str) -> None:
    subprocess.run([sys.executable, "-B", str(module / "tools" / "generate_data.py"), "--cut", day], cwd=REPO, check=True,
                   env={**os.environ, "DRISHTI_CUT_DATE": day})


def cut(module: Path, day: str, generate=_generate) -> dict[str, str]:
    """One module's cut; its state between the steps is ``<module>/cut-pending.json``, gone when the cut is whole."""
    pending = module / "cut-pending.json"
    state = json.loads(pending.read_text(encoding="utf-8")) if pending.is_file() else {}
    if state and state["day"] != day:
        raise SystemExit(f"{module.name}: a cut for {state['day']} was stopped; finish it first (--cut {state['day']})")
    if "staged" not in state:
        if not state:
            state = {"day": day, "old": sample_dates.written(module)}
            pending.write_text(json.dumps(state), encoding="utf-8")
        generate(module, day)                                       # seeded by label: the same data every time
        state["mapping"] = moves(state["old"], sample_dates.written(module), module.name in QUARTERLY)
        state["staged"] = []
        for f in _texts(module):
            if f == pending:
                continue
            text = f.read_text(encoding="utf-8")
            moved = redate(text, state["mapping"])
            if moved != text:
                Path(f"{f}{STAGED}").write_text(moved, encoding="utf-8")
                state["staged"].append(f.relative_to(module).as_posix())
        pending.write_text(json.dumps(state), encoding="utf-8")     # every new text is on disk: from here only renames remain
    for name in state["staged"]:
        new = module / f"{name}{STAGED}"
        if new.is_file():
            new.replace(module / name)
            print(f"  {module.name}/{name}")
    pending.unlink()
    return state["mapping"]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--cut", required=True, help="the release date (YYYY-MM-DD)")
    a = ap.parse_args(argv)
    for m in MODULES:
        print(m)
        cut(REPO / "modules" / m, a.cut)
    for m in MODULES:
        for f in sorted((REPO / "modules" / m).rglob("*")):
            if f.suffix in IMAGES and "img" in f.parts:
                print(f"take again (it shows the old dates): {f.relative_to(REPO)}")
    return subprocess.run([sys.executable, "-B", "-m", "pytest", "-q", "tools/test_sample_dates.py"], cwd=REPO,
                          env={**os.environ, "DRISHTI_CUT_DATE": a.cut}).returncode


if __name__ == "__main__":
    sys.exit(main())
