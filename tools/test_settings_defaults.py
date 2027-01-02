#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""A module starts on an install that sets nothing of its own: every ``${name}`` in a module's lake, engine or store YAML has a default.

Two names are always set and need none: ``drishti.data.dir`` (the server's data folder) and, in a lake file only, ``lake.root`` (that lake's own folder)."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
INNER = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_.-]*)(:[^${}]*)?\}")
FOLDERS = ("lakes", "engines", "stores")


def values(node):
    if isinstance(node, dict):
        for v in node.values():
            yield from values(v)
    elif isinstance(node, list):
        for v in node:
            yield from values(v)
    elif isinstance(node, str):
        yield node


def without_default(file: Path) -> list[str]:
    """The names a YAML file refers to that nothing gives a value, innermost first."""
    always = {"drishti.data.dir"} | ({"lake.root"} if file.parent.name == "lakes" else set())
    bare = []
    for text in values(yaml.safe_load(file.read_text(encoding="utf-8"))):
        while m := INNER.search(text):
            if m[2] is None and m[1] not in always:
                bare.append(m[1])
            text = text[:m.start()] + "x" + text[m.end():]
    return bare


FILES = sorted(f for d in FOLDERS for f in REPO.glob(f"modules/*/{d}/*.yaml"))


def test_no_setting_without_a_default():
    assert FILES, "no lake, engine or store YAML under modules/"
    bare = [f"{f.relative_to(REPO)}: ${{{n}}}" for f in FILES for n in without_default(f)]
    assert not bare, "settings without a default (an install that does not set them cannot start the module):\n" + "\n".join(bare)


@pytest.mark.parametrize("folder,text,bare", [
    ("engines", "store: { lake: '${lake.root}/x' }", ["lake.root"]),
    ("lakes", "uri: '${lake.root}/x'", []),
    ("lakes", "root: '${lake.a.root}'", ["lake.a.root"]),
    ("stores", "a: ['${lake.a.root:${b.c}}/x']", ["b.c"]),
    ("engines", "a: '${lake.a.root:${drishti.data.dir}}/x'", []),
])
def test_the_rule_sees_a_planted_fault(tmp_path, folder, text, bare):
    (tmp_path / folder).mkdir()
    f = tmp_path / folder / "f.yaml"
    f.write_text(text, encoding="utf-8")
    assert without_default(f) == bare
