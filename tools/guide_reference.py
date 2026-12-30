# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the generated reference pages of the Module Developer's Guide in docs/guide/.

Each page is produced from its source; nothing in the output is typed by hand.
Pages done here: R2 (folder standard, from tools/module-standard.yaml) and R9 (book_library files, tools/example_listing.py).
Pages still to add: R1, R3 to R8 (see the module developer guide plan).

    python tools/guide_reference.py            # rewrite R2
    python tools/guide_reference.py --check    # exit 1 when R2 differs from its source
"""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
SOURCE = REPO / "tools" / "module-standard.yaml"
OUT = REPO / "docs" / "guide" / "R2-folder-standard.md"
HEAD = """---
title: R2 Module folder standard
audience: module developers
summary: "The folder tree, naming rules, required files and layout guard of a Drishti module (generated from the module standard)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R2 Module folder standard · [‹ previous](R1-module-yaml-keys.md) · [contents](README.md) · [next ›](R3-module-settings.md)

# R2 Module folder standard

This page is generated from `tools/module-standard.yaml`, the rules file of the layout guard. Edit the rules file, then run `python tools/guide_reference.py`.
"""
FOOT = """
---

Guide › R2 Module folder standard · [‹ previous](R1-module-yaml-keys.md) · [contents](README.md) · [next ›](R3-module-settings.md)
"""


def cell(value) -> str:
    if isinstance(value, dict):
        return "<br>".join(f"`{k}`: {cell(v)}" for k, v in value.items())
    if isinstance(value, list):
        return ", ".join(f"`{v}`" for v in value) if value else "none"
    return f"`{value}`" if value is not None else "none"


def table(title: str, data: dict) -> list[str]:
    rows = [f"## {title}", "", "| Rule | Value |", "| --- | --- |"]
    for key, value in data.items():
        rows.append(f"| `{key}` | {cell(value)} |")
    return rows + [""]


def text() -> str:
    data = yaml.safe_load(SOURCE.read_text(encoding="utf-8"))
    out = [HEAD]
    for section, body in data.items():
        if section == "format":
            out.append(f"Rules file format: {body}.\n")
            continue
        if isinstance(body, dict):
            out += table(f"`{section}`", body)
        else:
            out += [f"## `{section}`", "", cell(body), ""]
    return "\n".join(out) + FOOT


def main(argv: list[str]) -> int:
    t = text()
    if "--check" in argv:
        return 0 if OUT.read_text(encoding="utf-8") == t else 1
    OUT.write_text(t, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
