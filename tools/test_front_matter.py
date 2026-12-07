#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Repository guard: every Markdown file's front matter is valid YAML.

GitHub renders a README's front matter and shows "Error in user YAML" when it does not parse (a value holding ": " must be quoted).
The module tools read the same block, so a broken one is a real fault, not only a display problem.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent


def front_matter_faults() -> list[str]:
    files = subprocess.run(["git", "ls-files", "*.md"], cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    faults = []
    for rel in files:
        text = (REPO / rel).read_text(encoding="utf-8")
        if not text.startswith("---\n"):
            continue
        end = text.find("\n---", 4)
        if end < 0:
            faults.append(f"{rel}: front matter has no closing ---")
            continue
        try:
            yaml.safe_load(text[4:end])
        except yaml.YAMLError as e:
            faults.append(f"{rel}: {str(e).splitlines()[0]} (quote a value that holds ': ')")
    return faults


def test_every_front_matter_is_valid_yaml():
    faults = front_matter_faults()
    assert not faults, "\n".join(faults)
