# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writer of a module's generated content from its specification (``modules/<id>/tools/build_content.py``).

The specification of a module that does not use the field-table generator (``modgen.py``, ``modgen_fin.py``) is one dict of
``relative path -> entry``. An entry is the text of the file after the licence header, or ``Dump(lead, data, width)``: the comment lines
``lead`` and then ``data`` written as YAML (block style, keys in the given order). The licence header is added here, once, for every file.

    python modules/<id>/tools/build_content.py            # rewrites the generated files
    python modules/<id>/tools/build_content.py --check    # lists every file that differs from the specification; exit 1 on a difference
"""
from __future__ import annotations

import sys
from pathlib import Path

import modgen
import modlib
from modgen import HEADER


class Dump:
    """A YAML file written from data: the comment lines before it, the data, the line width of the writer. ``same`` lists pairs of
    paths (tuples of keys and indexes) that are one object in the file (a YAML anchor and its alias)."""

    def __init__(self, lead: str, data, width: int = 80, same=()):
        self.lead, self.data, self.width, self.same = lead, data, width, same

    def text(self) -> str:
        import yaml
        for src, dst in self.same:
            at = self.data
            for step in dst[:-1]:
                at = at[step]
            ref = self.data
            for step in src:
                ref = ref[step]
            at[dst[-1]] = ref
        return self.lead + yaml.dump(self.data, sort_keys=False, allow_unicode=True, width=self.width)


def render(entry) -> str:
    """The file text of one entry (header included unless the entry is a ``Bare`` text)."""
    if isinstance(entry, Bare):
        return entry.text
    return HEADER + (entry.text() if isinstance(entry, Dump) else entry)


class Bare:
    """A file written exactly as given (it has no standard licence header)."""

    def __init__(self, text: str):
        self.text = text


def write(module: Path, spec: dict) -> int:
    import yaml
    for rel, entry in spec["files"].items():
        path = module / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        text = render(entry)
        if rel == "module.yaml":                       # the kinds' acceptance proofs follow from the module's pack
            packs = [yaml.safe_load(render(e)) for r, e in spec["files"].items() if r.startswith("packs/") and r.endswith("/pack.yaml")]
            text = text.rstrip("\n") + "\n" + "".join(modlib.proofs_block(p) for p in packs)
        path.write_text(text, encoding="utf-8", newline="\n")
    return len(spec["files"])


def run(spec: dict, module: Path, argv: list[str] | None = None) -> None:
    argv = sys.argv[1:] if argv is None else argv
    if "--check" in argv:
        raise SystemExit(modgen.checked(module))
    print(f"{spec['id']}: {write(module, spec)} files written")
