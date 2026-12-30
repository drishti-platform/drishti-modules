# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""``modgen.py new --from sa_cva_py``: a new Python module copied from the template and renamed in one command. The copy lives in a temporary checkout
(the repository's tools, catalogue and pom, and the template module only), so the real modules are never touched."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

import modgen

REPO = Path(__file__).resolve().parent.parent
PY = sys.executable


@pytest.fixture(scope="module")
def home(tmp_path_factory):
    h = tmp_path_factory.mktemp("modules-home")
    ignore = shutil.ignore_patterns("__pycache__", "target", ".pytest_cache")
    shutil.copytree(REPO / "tools", h / "tools", ignore=ignore)
    (h / "modules").mkdir()
    shutil.copytree(REPO / "modules" / "sa_cva_py", h / "modules" / "sa_cva_py", ignore=ignore)
    for f in ("catalogue.yaml", "pom.xml", "pytest.ini", "sdk.pin", "LICENSE", "conftest.py"):
        if (REPO / f).is_file():
            shutil.copy2(REPO / f, h / f)
    subprocess.run(["git", "init", "-q"], cwd=h, check=True)           # the layout rules list the module files with git
    modgen.new_module(h, "sa_cva_py", "demo_py")
    return h


def engines_home() -> dict[str, str]:
    """The root conftest finds the engine SDK beside the repository; the temporary checkout is elsewhere, so it is named (the same search)."""
    if os.environ.get("DRISHTI_ENGINES_HOME"):
        return {"DRISHTI_ENGINES_HOME": os.environ["DRISHTI_ENGINES_HOME"]}
    for h in (REPO.parent / "drishti-engines", REPO.parent / "drishti-platform-engines"):
        if (h / "python" / "worker" / "src" / "drishti_engine_python" / "columns.py").is_file():
            return {"DRISHTI_ENGINES_HOME": str(h)}
    return {}


def run(home, *args):
    return subprocess.run([PY, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider", *args], cwd=home, capture_output=True, text=True, check=False,
                          env={**os.environ, **engines_home()})


def test_the_new_module_has_its_own_names_and_nothing_of_the_sample_but_the_provenance_line(home):
    new = home / "modules" / "demo_py"
    assert (new / "python" / "demo" / "maths.py").is_file() and (new / "python" / "demo" / "sacva-parameters.yaml").is_file()
    assert (new / "engines" / "descriptors" / "demo-sacva.engine.yaml").is_file() and (new / "engines" / "demo-sacva.yaml").is_file()
    rows = __import__("yaml").safe_load((new / "module.yaml").read_text(encoding="utf-8"))["engines"]["python"]
    assert rows == [{"id": "demo-sacva", "entry": "demo.engines:SaCva"}, {"id": "demo-bacva", "entry": "demo.engines:BaCva"}]
    assert not (new / "pom.xml").exists() and not any(p.suffix in (".java", ".jar", ".class") for p in new.rglob("*"))      # all Python: no Java, no pom
    left = []
    for p in new.rglob("*"):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix in modgen._TEXT:
            left += [f"{p.relative_to(new)}: {ln.strip()[:80]}" for ln in p.read_text(encoding="utf-8").splitlines() if "sa_cva" in ln]
        assert "sa_cva" not in p.name
    assert "DEMOSACVA" in (new / "functions.yaml").read_text(encoding="utf-8")
    assert len(left) == 1 and left[0].startswith("README.md: > Created from the SAMPLE module sa_cva_py"), left
    assert 'id: demo_py' in (home / "catalogue.yaml").read_text(encoding="utf-8") and "modules/demo_py" not in (home / "pom.xml").read_text(encoding="utf-8")


def test_the_new_module_passes_the_layout_rules_with_no_allowance(home):
    done = run(home, "tools/test_module_layout.py", "-k", "demo_py")
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-1000:]
    assert "passed" in done.stdout


def test_its_own_tests_pass_and_its_engine_build_is_current(home):
    done = run(home, "modules/demo_py/tests")
    assert done.returncode == 0, done.stdout[-3000:] + done.stderr[-1000:]
    assert subprocess.run([PY, "-B", str(home / "modules" / "demo_py" / "tools" / "refresh_engines.py"), "--check"], cwd=home, check=False).returncode == 0


def test_an_existing_id_a_bad_id_and_an_unknown_template_are_refused_in_words(home):
    with pytest.raises(modgen.NewModuleError, match="already exists"):
        modgen.new_module(home, "sa_cva_py", "demo_py")
    with pytest.raises(modgen.NewModuleError, match="end in _py"):
        modgen.new_module(home, "sa_cva_py", "demo")
    with pytest.raises(modgen.NewModuleError, match="not in"):
        modgen.new_module(home, "nothing_py", "other_py")
    assert modgen.main(["new", "--home", str(home), "--id", "demo_py"]) == 2
