# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""A module's menu entry and landing link open its own Home: ``landing: home:<id>`` becomes the address ``/home/<id>``, which the server answers
with the Home named ``<id>`` (whatever the person's start Home or an administrator's View as is). So the landing must name a Home the module ships
(the file its ``home:`` section names, else ``homes/<id>.home.yaml``, whose ``home:`` is that id), offered with the module on (``modules:`` names it), with cards
(panels laid out). The Python modules are named so a rename never slips past."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

MODULES = Path(__file__).resolve().parent.parent / "modules"
PYTHON = ("sa_cva_py", "sa_ccr_py", "large_exposures_py")
#: the rows the page draws itself above and below a Home's areas (HomeTemplate.STATUS, KPIS, LAUNCH): an area of the same name overlaps them (DRS-2059)
RESERVED = {"status", "kpis", "launch"}


def _landed():
    for m in sorted(p for p in MODULES.iterdir() if (p / "module.yaml").is_file()):
        landing = str((yaml.safe_load((m / "module.yaml").read_text(encoding="utf-8")) or {}).get("landing") or "")
        if landing.startswith("home:"):
            yield m.name


@pytest.mark.parametrize("module", sorted(set(_landed()) | set(PYTHON)))
def test_the_landing_names_a_home_the_module_ships_with_its_cards(module):
    m = MODULES / module
    manifest = yaml.safe_load((m / "module.yaml").read_text(encoding="utf-8"))
    landing = str(manifest.get("landing") or "")
    assert landing == f"home:{module}", f"{module}: the landing is its own Home (/home/{module}), not {landing!r}"
    section = manifest.get("home") or {}
    rel = section.get("file") or f"homes/{module}.home.yaml"           # its home: section's file, else the Home file the homes/ folder holds
    assert section.get("home") in (None, module), f"{module}: module.yaml home: names another Home ({section.get('home')!r})"
    assert (m / rel).is_file(), f"{module}: no Home file {rel}"
    home = yaml.safe_load((m / rel).read_text(encoding="utf-8"))
    assert home.get("home") == module, f"{module}: {rel} is the Home {home.get('home')!r}"
    assert module in (home.get("modules") or []), f"{module}: the Home is offered with the module on (modules: [{module}])"
    layouts = home.get("layouts") or {}
    panels = [p for lay in layouts.values() for ps in (lay.get("panels") or {}).values() for p in ps] if layouts else home.get("panels") or []
    assert panels, f"{module}: the Home has cards"
    for name, lay in layouts.items():
        for pic in (lay.get("areas") or [], (lay.get("large") or {}).get("areas") or []):
            used = {a for row in pic for a in str(row).split()}
            assert not used & RESERVED, f"{module}: layout {name} names the area(s) {sorted(used & RESERVED)}, which the page draws itself"
            assert used <= set(lay.get("panels") or {}), f"{module}: layout {name} has areas with no panels: {sorted(used - set(lay.get('panels') or {}))}"


def test_the_book_library_example_keeps_the_reserved_rows_free():
    home = yaml.safe_load((MODULES.parent / "examples" / "book_library" / "homes" / "book_library.home.yaml").read_text(encoding="utf-8"))
    used = {a for lay in home["layouts"].values() for pic in (lay.get("areas") or [], (lay.get("large") or {}).get("areas") or []) for row in pic for a in row.split()}
    assert not used & RESERVED
