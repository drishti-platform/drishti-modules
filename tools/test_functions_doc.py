#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
"""The generated function and engine tables of every module's README and GUIDE equal what the code says (tools/functions_doc.py --check),
and the readers of the generator work on a planted Python module."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import functions_doc  # noqa: E402

IDS = functions_doc.module_ids()
# EMPTY (2026-12-06): every README and GUIDE table is generated. List a module here (dated) only while its docs are being regenerated.
DOCS_PENDING: tuple = ()
PARAMS = [pytest.param(m, id=m, marks=[pytest.mark.xfail(reason="README function table not generated yet (2026-12-06)", strict=False)]
                       if m in DOCS_PENDING else []) for m in IDS]


@pytest.mark.parametrize("mid", PARAMS)
def test_docs_are_in_step_with_the_code(mid: str, capsys) -> None:
    assert functions_doc.run([mid], check=True) == 0, capsys.readouterr().out


def test_the_generator_sees_the_modules() -> None:
    assert "energy_analytics_py" in IDS and "retail_sales" in IDS and "it_operations" in IDS


def test_python_functions_are_read_from_functions_py(tmp_path, monkeypatch) -> None:
    mod = tmp_path / "demo-py"
    pkg = mod / "python" / "demo"
    pkg.mkdir(parents=True)
    (mod / "python" / "module-python.yaml").write_text("package: demo\nfolder: python\n")
    (pkg / "functions.py").write_text(
        'def half(x):\n    """Half of x; None when x is missing."""\n    return None if x is None else x / 2\n\n'
        'FUNCTIONS = {"demo_half": half}\nEXAMPLES = {"demo_half": "demo_half(AMOUNT)"}\nWORKED = ["demo_half(10) = 5"]\n')
    monkeypatch.setattr(functions_doc, "MODULES", tmp_path)
    fns = functions_doc.py_functions("demo-py")
    assert fns == [{"name": "demo_half", "args": "x", "about": "Half of x; None when x is missing.", "example": "demo_half(AMOUNT)",
                    "worked": ["demo_half(10) = 5"]}]


def test_the_package_is_read_from_the_manifests_python_section(tmp_path, monkeypatch) -> None:
    mod = tmp_path / "demo_py"
    (mod / "python" / "demo").mkdir(parents=True)
    (mod / "module.yaml").write_text('id: demo_py\npython:\n  version: "3.11"\n  path: [python]\n  engines: ["demo.engines:Half"]\n')
    monkeypatch.setattr(functions_doc, "MODULES", tmp_path)
    assert functions_doc.py_package("demo_py") == mod / "python" / "demo"
