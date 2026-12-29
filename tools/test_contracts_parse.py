#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Repository guard: every shipped data contract (*.contract.yaml) is valid YAML.

The server's contract readers and ModuleConformance read these files; a file that does not parse is a contract nobody gets (an unescaped
apostrophe in a single-quoted line is enough: write it twice, ''). Static: reads the tracked files, starts nothing.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent


def contract_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files", "*.contract.yaml"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    return [REPO / line for line in out.splitlines() if line.strip()]


def contract_faults() -> list[str]:
    faults = []
    for path in contract_files():
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            faults.append(f"{path.relative_to(REPO)}: {str(e).splitlines()[0]} ({getattr(e, 'problem_mark', '')})")
            continue
        if not isinstance(doc, dict):
            faults.append(f"{path.relative_to(REPO)}: not a mapping")
    return faults


def test_the_repository_ships_contracts():
    assert len(contract_files()) > 100


def test_every_shipped_contract_parses():
    assert contract_faults() == []


def test_an_unescaped_apostrophe_is_caught(tmp_path):
    bad = "review:\n- 'the bank's own engine'\n"
    try:
        yaml.safe_load(bad)
    except yaml.YAMLError:
        return
    raise AssertionError("the YAML reader accepted an unescaped apostrophe in a single-quoted line")
