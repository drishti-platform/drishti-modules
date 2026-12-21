# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Guard (Python packaging): no first-party module uses the old form of a module's Python, ``python.engines`` and ``python.pool`` (frozen, removed in
i14). A Python engine of a module is a class of its package, named in module.yaml (``engines: {python: [{id, entry}]}``), with its descriptor
``engines/descriptors/<id>.engine.yaml`` and its settings ``engines/<id>.yaml``: no Java, no pom, no JAR."""
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
MANIFESTS = sorted(REPO.glob("modules/*/module.yaml")) + sorted(REPO.glob("examples/**/module.yaml"))


def test_there_are_manifests_to_guard():
    assert len(MANIFESTS) >= 26


def test_no_first_party_manifest_names_python_engines_or_a_pool():
    for f in MANIFESTS:
        py = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("python")
        if isinstance(py, dict):
            assert "engines" not in py and "pool" not in py, f"{f.relative_to(REPO)}: python.engines / python.pool is the old form (removed in i14): name the engines in engines.python"


def test_a_module_with_python_engines_has_each_descriptor_and_settings_and_no_java():
    for f in MANIFESTS:
        m = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        if not m.get("engines"):
            continue
        folder, name = f.parent / "engines", f.parent.name
        assert set(m["engines"]) == {"python"} and m["engines"]["python"], f"{name}: a first-party module's engines are engines.python rows"
        for row in m["engines"]["python"]:
            assert set(row) == {"id", "entry"}, f"{name}: a row is {{id, entry: package.module:Class}}"
            assert (folder / "descriptors" / f"{row['id']}.engine.yaml").is_file(), f"{name}: engines/descriptors/{row['id']}.engine.yaml"
            assert (folder / f"{row['id']}.yaml").is_file(), f"{name}: engines/{row['id']}.yaml"
        assert not (f.parent / "pom.xml").exists() and not any(p.suffix in (".java", ".jar", ".class") for p in f.parent.rglob("*")), f"{name}: no Java"
