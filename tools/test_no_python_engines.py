# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Guard (i12, Python packaging): no first-party module uses the old form of a module's Python, ``python.engines`` and ``python.pool`` (frozen, removed in
i14). A Python engine of a module is an engine JAR: the Maven project ``engines/<project>/``, the JAR named in ``engines: {jars: [...]}`` of module.yaml, the
engine's settings ``engines/<id>.yaml``."""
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
            assert "engines" not in py and "pool" not in py, f"{f.relative_to(REPO)}: python.engines / python.pool is the old form (removed in i14): ship an engine JAR"


def test_a_module_that_names_engine_jars_has_the_project_and_the_settings():
    for f in MANIFESTS:
        m = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
        if not m.get("engines"):
            continue
        folder = f.parent / "engines"
        assert set(m["engines"]) == {"jars"} and m["engines"]["jars"], f"{f.parent.name}: engines is {{jars: [name.jar]}}"
        assert (folder / m["id"] / "pom.xml").is_file(), f"{f.parent.name}: the engine JAR's Maven project is engines/{m['id']}/"
        assert list(folder.glob("*.yaml")), f"{f.parent.name}: each engine's settings are engines/<id>.yaml"
