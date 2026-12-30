#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""The generated reference pages of the guide are current with their sources (see tools/guide_reference.py)."""
import os
import subprocess
import sys
from pathlib import Path

import pytest

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))


def _run(*args):
    return subprocess.run([sys.executable, str(TOOLS / "guide_reference.py"), *args], capture_output=True, text=True)


def test_folder_standard_page_is_current():
    result = _run("--check")
    assert "stale: R2-folder-standard.md" not in result.stdout, result.stdout


@pytest.mark.skipif(not os.environ.get("DRISHTI_HOME"), reason="DRISHTI_HOME not set")
def test_settings_and_cli_pages_are_current():
    result = _run("--check")
    assert "stale: R3" not in result.stdout and "stale: R4" not in result.stdout, result.stdout


@pytest.mark.skipif(not os.environ.get("DRISHTI_API_HOME"), reason="DRISHTI_API_HOME not set")
def test_descriptor_page_is_current():
    result = _run("--check")
    assert "stale: R5" not in result.stdout, result.stdout


@pytest.mark.skipif(not os.environ.get("DRISHTI_PLATFORM_HOME"), reason="DRISHTI_PLATFORM_HOME not set")
def test_versions_page_is_current():
    result = _run("--check")
    assert "stale: R8" not in result.stdout, result.stdout
