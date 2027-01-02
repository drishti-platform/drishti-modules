# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's CLI group (cli/energy_analytics_py_cli.py), driven the way the framework's drishti.py registers it."""
import argparse
import importlib.util
import os
from pathlib import Path

import pytest

pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")

MODULE = Path(__file__).resolve().parent.parent


def group(root=""):
    spec = importlib.util.spec_from_file_location("energy_analytics_cli", MODULE / "cli" / "energy_analytics_py_cli.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    top = argparse.ArgumentParser()
    groups = top.add_subparsers()
    mod.register(groups, argparse.ArgumentParser(add_help=False), {"root": root, "CliError": RuntimeError})
    return top


def call(argv, root=""):
    a = group(root).parse_args(argv)
    return a.func(a, [])


def test_kinds_explain_check(capsys):
    assert call(["energy_analytics_py", "kinds"]) == 0
    out = capsys.readouterr().out
    assert "PVOL" in out and "price-volatility" in out and out.count("\n") == 7
    assert call(["energy_analytics_py", "explain", "storage-band"]) == 0
    assert "NO_BAND" in capsys.readouterr().out
    assert call(["energy_analytics_py", "check"]) == 0


def test_there_is_no_run_command_any_more():
    import pytest
    with pytest.raises(SystemExit):
        call(["energy_analytics_py", "run", "--lake", "/x", "--as-of", "2026-12-02"])      # the outputs are the engines', in the kernel's pool


KINDS = ["price-profile", "price-volatility", "hub-correlation", "price-duration", "mix-share", "load-price-fit", "storage-band"]


def test_build_loads_every_output_of_the_test_data_into_a_lake(tmp_path, capsys):
    """``build`` writes the seven committed outputs into the lake named, so a fresh install has them before the first 06:30 refresh. Needs a
    Drishti home (``DRISHTI_HOME``: its ``lake build`` is the one loader)."""
    home = os.environ.get("DRISHTI_HOME", "")
    assert call(["energy_analytics_py", "build", "--lake", str(tmp_path / "dry"), "--dry-run"]) == 0
    dry = capsys.readouterr().out
    assert all(f"--kind {k} " in dry for k in KINDS) and not (tmp_path / "dry").exists()
    if not home:
        pytest.skip("DRISHTI_HOME names no Drishti home: lake build cannot run")
    lake = tmp_path / "lake"
    assert call(["energy_analytics_py", "build", "--lake", str(lake)], root=home) == 0
    for k in KINDS:
        assert list((lake / "energy_analytics_py" / k / "_delta_log").glob("*.json")), k
