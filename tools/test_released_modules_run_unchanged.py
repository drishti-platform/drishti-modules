# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The modules 0.2.0 as on develop (ab25457), before the engines read through the SDK's columns (0.1.0 where that is a module's first), run
unchanged on the new server: each is taken from ``DRISHTI_BASELINE_REF`` of this repository, packed with the server's own command and put through the engine kit
with its own cases of that time: each engine it had cases for, alone (a package of then may carry engines with no case, which today's kit refuses). Marked ``server``: needs ``DRISHTI_HOME`` and ``DRISHTI_PYTHON``."""
from __future__ import annotations

import io
import os
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
HOME = Path(os.environ.get("DRISHTI_HOME", "/nonexistent"))
JARS = sorted((HOME / "lib").glob("drishti-server-*-exec.jar")) if HOME.is_dir() else []
JAVA = Path(os.environ.get("DRISHTI_JAVA", "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"))
REF = os.environ.get("DRISHTI_BASELINE_REF", "ab25457")          # develop before the reader: sa_cva_py and energy 0.2.0, sa_ccr and large exposures 0.1.0
MODULES = ("sa_cva_py", "energy_analytics_py", "sa_ccr_py", "large_exposures_py")

pytestmark = [pytest.mark.server, pytest.mark.skipif(not JARS or not os.environ.get("DRISHTI_PYTHON") or not JAVA.is_file() or sys.platform == "win32",
                                                     reason="needs DRISHTI_HOME, DRISHTI_PYTHON and a Java runtime; Linux")]


def _run(*args: str, cwd: Path) -> None:
    done = subprocess.run([str(JAVA), "-jar", str(JARS[-1]), "module", *args], cwd=cwd, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr


@pytest.mark.parametrize("module", MODULES)
def test_the_package_of_before_passes_its_own_kit_cases(tmp_path, module):
    old = subprocess.run(["git", "-C", str(REPO), "archive", REF, f"modules/{module}"], capture_output=True, check=True)
    with tarfile.open(fileobj=io.BytesIO(old.stdout)) as t:
        t.extractall(tmp_path, filter="data")
    folder = tmp_path / "modules" / module
    _run("pack", str(folder), "--out", str(tmp_path / "dist"), cwd=tmp_path)
    dmod = next((tmp_path / "dist").glob(f"{module}-*.dmod"))
    cased = sorted(d.name for d in (folder / "tests" / "kit").iterdir() if d.is_dir())       # the engines it had cases for: those cases still pass
    assert cased, f"{module} at {REF} has no kit case"
    for engine in cased:                                           # energy 0.2.0 shipped seven engines and cases for one; today's kit asks a case of each
        _run("kit", str(dmod), "--cases", str(folder / "tests" / "kit"), "--id", engine, "--out", str(tmp_path / "kit" / engine), cwd=tmp_path)
