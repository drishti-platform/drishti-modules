# Project Drishti · Any data. Any domain. One grammar.
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>. All rights reserved.
# Proprietary and confidential: see the LICENSE file at the root of this repository.
"""The shipped role le-analyst opens the golden applications and may ask for the module's one change (a static check of the files)."""
import pathlib

import yaml

MODULE = pathlib.Path(__file__).resolve().parents[1]


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def test_the_analyst_role_covers_the_modules_kinds_and_its_change():
    pack = load(MODULE / "packs/large_exposures_py/pack.yaml")
    role = pack["roles"]["le-analyst"]
    assert set(role["kinds"]) == set(pack["kinds"]) and role["edit"]
    assert not role.get("raw") and not role.get("admin") and not role.get("approve")
    for action in load(MODULE / "module.yaml")["actions"]:
        assert action["kind"] in role["kinds"] and "le-analyst" in action.get("requires", ["le-analyst"])
