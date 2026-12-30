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

    R2  folder standard       tools/module-standard.yaml (this repository)
    R3  module settings       docs/admin/CONFIGURATION.md of the drishti repository   (DRISHTI_HOME)
    R4  module CLI commands   tools/modulecli.py of the drishti repository, read through its argparse parser (DRISHTI_HOME)
    R5  engine descriptor     spec/1/descriptor.schema.json of the drishti-api repository (DRISHTI_API_HOME)
    R8  versions              COMPATIBILITY.md of the drishti-platform repository, the current row (DRISHTI_PLATFORM_HOME)
    R9  book_library files    tools/example_listing.py (this repository)
    R1, R6, R7 are not generated yet (see the guide plan): R1 waits for the module.yaml keys on develop, R6 for a rule
    table in the doctor code, R7 for a check table in tools/conformance.py.

    python tools/guide_reference.py            # rewrite the pages whose sources are set
    python tools/guide_reference.py --check    # exit 1 when a page differs from its source; a page whose source is not set is reported, not failed
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
GUIDE = REPO / "docs" / "guide"
SOURCE = REPO / "tools" / "module-standard.yaml"
OUT = GUIDE / "R2-folder-standard.md"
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


def _chrome(title: str, prev: str, nxt: str | None, label: str) -> str:
    link_next = f"[next ›]({nxt})" if nxt else "next ›"
    line = f"Guide › {label} · [‹ previous]({prev}) · [contents](README.md) · {link_next}"
    return line


HEAD_TMPL = """---
title: {title}
audience: module developers
summary: "{summary}"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

{nav}

# {title}

{intro}
"""


def page(stem: str, title: str, summary: str, intro: str, body: list[str], prev: str, nxt: str | None) -> str:
    label = title.split(" ", 1)[0] + " " + title.split(" ", 1)[1] if " " in title else title
    nav = _chrome(title, prev, nxt, label)
    head = HEAD_TMPL.format(title=title, summary=summary, nav=nav, intro=intro)
    return head + "\n" + "\n".join(body) + "\n\n---\n\n" + nav + "\n"


def _md_cell(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def r3_text(home: Path) -> str:
    doc = (home / "docs" / "admin" / "CONFIGURATION.md").read_text(encoding="utf-8")
    groups: list[tuple[str, list[list[str]]]] = []
    header: list[str] | None = None
    for line in doc.splitlines():
        if line.startswith("| Key | Type"):
            header = [c.strip() for c in line.strip("|").split("|")]
            groups.append((header, []))
            continue
        if not line.startswith("| `") or header is None:
            if line.strip() == "" or line.startswith("#"):
                header = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        key = cells[0].strip("`")
        if key.startswith(("drishti.modules.", "drishti.engines.")):
            groups[-1][1].append(cells)
    keep = ["Key", "Type", "Default", "Env var", "Meaning", "Restart or live", "Tier"]
    out: list[str] = []
    for hdr, rows in groups:
        if not rows:
            continue
        idx = [hdr.index(k) for k in keep]
        out += ["| " + " | ".join(keep) + " |", "| " + " | ".join(["---"] * len(keep)) + " |"]
        out += ["| " + " | ".join(r[i] for i in idx) + " |" for r in rows]
        out.append("")
    return page("R3", "R3 Module settings",
                "Every setting of the module switches and the engines, from the settings reference (generated)",
                "Generated from the settings reference of the server. Module and engine keys only; every other key is in the server's configuration reference.",
                ["## Settings", ""] + out, "R2-folder-standard.md", "R4-module-cli-commands.md")


def r4_text(home: Path) -> str:
    sys.path.insert(0, str(home / "tools"))
    import modulecli  # the module CLI's own register(): read through argparse, nothing re-typed

    root = argparse.ArgumentParser(prog="drishti.py")
    top = root.add_subparsers(dest="cmd")
    mod = top.add_parser("module").add_subparsers(dest="module_cmd")
    subs: dict[str, argparse.ArgumentParser] = {}

    def add(sub, name, fn, help_text, parents, epilog):
        p = sub.add_parser(name, help=help_text, epilog=epilog, formatter_class=argparse.RawDescriptionHelpFormatter)
        subs[name] = p
        return p

    modulecli.register(None, mod, add, None, None)
    out: list[str] = []
    for name, p in subs.items():
        out += [f"## `module {name}`", "", (p.description or "") + "", ""]
        out += ["| Option | Meaning |", "| --- | --- |"]
        for action in p._actions:
            if isinstance(action, argparse._HelpAction):
                continue
            flags = ", ".join(f"`{f}`" for f in action.option_strings) or f"`{action.metavar or action.dest}`"
            out.append(f"| {flags} | {_md_cell(action.help or '')} |")
        out.append("")
    return page("R4", "R4 Module CLI commands",
                "The module commands of the operator command line, read from the command's own definitions (generated)",
                "Generated from the module command definitions. Run `python tools/drishti.py module <command> --help` for the same text.",
                out, "R3-module-settings.md", "R5-engine-descriptor-options.md")


def r5_text(api: Path) -> str:
    schema = json.loads((api / "spec" / "1" / "descriptor.schema.json").read_text(encoding="utf-8"))
    required = set(schema.get("required", []))
    rows = ["| Key | Type | Required | Meaning |", "| --- | --- | --- | --- |"]
    for key, spec in schema.get("properties", {}).items():
        typ = spec.get("type") or ("ref " + spec["$ref"].rsplit("/", 1)[-1] if "$ref" in spec else "any")
        if isinstance(typ, list):
            typ = " or ".join(typ)
        rows.append(f"| `{key}` | {typ} | {'yes' if key in required else 'no'} | {_md_cell(spec.get('description', ''))} |")
    return page("R5", "R5 Engine descriptor options",
                "The top-level keys of the engine descriptor, from the API's descriptor schema (generated)",
                "Generated from the descriptor schema of the engine API. The normative text is the API specification; this page lists the keys.",
                ["## Top-level keys", ""] + rows + [""], "R4-module-cli-commands.md", "R6-doctor-acceptance-rules.md")


def r8_text(platform: Path) -> str:
    lines = (platform / "COMPATIBILITY.md").read_text(encoding="utf-8").splitlines()
    start = next(i for i, ln in enumerate(lines) if ln.startswith("| Platform release |"))
    header = [c.strip() for c in lines[start].strip("|").split("|")]
    row = [c.strip() for c in lines[start + 2].strip("|").split("|")]
    keep = ["Platform release", "Drishti API", "Rachana", "Elements", "Lake", "Drishti Modules", "Drishti"]
    idx = [header.index(k) for k in keep if k in header]
    body = ["| " + " | ".join(header[i] for i in idx) + " |", "| " + " | ".join(["---"] * len(idx)) + " |",
            "| " + " | ".join(row[i] for i in idx) + " |", ""]
    return page("R8", "R8 Versions and compatibility",
                "The component versions of the current platform release (generated)",
                "Generated from the compatibility table of the platform repository: the newest row, with the components a module developer uses.",
                ["## Current release", ""] + body, "R7-conformance-checks.md", "R9-book-library-files.md")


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


def sources() -> dict[str, tuple[Path, object]]:
    env = os.environ
    out = {}
    if env.get("DRISHTI_HOME"):
        out["R3-module-settings.md"] = (Path(env["DRISHTI_HOME"]), r3_text)
        out["R4-module-cli-commands.md"] = (Path(env["DRISHTI_HOME"]), r4_text)
    if env.get("DRISHTI_API_HOME"):
        out["R5-engine-descriptor-options.md"] = (Path(env["DRISHTI_API_HOME"]), r5_text)
    if env.get("DRISHTI_PLATFORM_HOME"):
        out["R8-versions-and-compatibility.md"] = (Path(env["DRISHTI_PLATFORM_HOME"]), r8_text)
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    code = 0
    outputs = {OUT.name: text()}
    for name, (home, fn) in sources().items():
        outputs[name] = fn(home)
    for name, t in outputs.items():
        target = GUIDE / name
        if check:
            if target.read_text(encoding="utf-8") != t:
                print(f"stale: {name}")
                code = 1
        else:
            target.write_text(t, encoding="utf-8")
            print(f"wrote: {name}")
    for name in ("R3-module-settings.md", "R4-module-cli-commands.md", "R5-engine-descriptor-options.md", "R8-versions-and-compatibility.md"):
        if name not in outputs:
            print(f"not set, skipped: {name}")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
