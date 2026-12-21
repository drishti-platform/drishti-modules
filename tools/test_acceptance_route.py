# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Guard: a module's "is loaded" acceptance check asks a route that exists. The console's page of a module's commands, ``/modules/<id>/commands``
(signed in; 404 when the module is not loaded or not the person's), and never the server's ``/api/v1/modules/<id>``, which no controller maps."""
import re
from pathlib import Path

import yaml

import modgen

REPO = Path(__file__).resolve().parent.parent
FILES = sorted(REPO.glob("modules/*/tests/*.acceptance.yaml")) + sorted(REPO.glob("examples/**/tests/*.acceptance.yaml"))
NO_ROUTE = re.compile(r"/api/v1/modules/[a-z0-9_]+(?![a-z0-9_/])")


def test_an_is_loaded_check_asks_the_commands_page():
    assert len(FILES) >= 26
    for f in FILES:
        mid = f.name[: -len(".acceptance.yaml")]
        checks = (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).get("acceptance", {}).get("checks", [])
        loaded = [c for c in checks if c.get("name") == f"{mid} is loaded"]       # a module with its own API checks (it_operations) may have none
        assert not loaded or loaded[0]["get"] == f"/modules/{mid}/commands" and loaded[0].get("via", "console") == "console", f"{f.relative_to(REPO)}"


def test_no_generator_or_file_names_the_missing_route():
    for f in FILES + sorted(REPO.glob("modules/*/tools/*.py")) + [REPO / "tools" / "modgen.py"]:
        assert not NO_ROUTE.search(f.read_text(encoding="utf-8")), f"{f.relative_to(REPO)} asks /api/v1/modules/<id>, a route no server maps"


def test_modgen_writes_the_commands_page():
    src = (REPO / "tools" / "modgen.py").read_text(encoding="utf-8")
    assert '"get": f"/modules/{S[\'id\']}/commands"' in src and hasattr(modgen, "generate")
