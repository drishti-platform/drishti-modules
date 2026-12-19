# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""What the console and the server do with a module's pack and Home, checked for every module.

* ``console.examples`` of every pack is a list of ``[command, what]`` pairs: the console's /t page unpacks each as ``cmd, what``
  (a text that only looks like a list answered 500).
* No Home places a panel twice in one layout: the server refuses such a Home (``places panel <name> twice``) and /api/v1/homes/view answers 500.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modlib  # noqa: E402

MODULES = sorted(p for p in modlib.MODULES.iterdir() if (p / "module.yaml").exists())


def _packs(m: Path):
    return sorted(m.glob("packs/*/pack.yaml"))


@pytest.mark.parametrize("m", MODULES, ids=lambda m: m.name)
def test_console_examples_unpack_as_the_console_does(m: Path) -> None:
    for f in _packs(m):
        ex = ((yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("console") or {}).get("examples") or []
        for e in ex:
            assert isinstance(e, (list, tuple)) and len(e) == 2, f"{f}: example {e!r} is not a [command, what] pair"
            cmd, what = e
            assert isinstance(cmd, str) and isinstance(what, str) and cmd.split(), f"{f}: example {e!r}"


@pytest.mark.parametrize("m", MODULES, ids=lambda m: m.name)
def test_no_home_places_a_panel_twice(m: Path) -> None:
    for f in sorted(m.glob("homes/*.home.yaml")):
        doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        for lname, lay in (doc.get("layouts") or {}).items():
            variants = {"": lay, **{k: v for k, v in lay.items() if isinstance(v, dict) and "areas" in v}}
            for vname, v in variants.items():
                areas = v.get("areas")
                if not areas:
                    continue
                panels = (v.get("panels") or lay.get("panels") or {})
                named = {a for row in areas for a in str(row).split()}
                seen: list[str] = []
                for a in sorted(named):
                    seen += [str(p) for p in (panels.get(a) or [])]
                dup = {p for p in seen if seen.count(p) > 1}
                assert not dup, f"{f}: layout {lname}{'/' + vname if vname else ''} places {sorted(dup)} twice"
