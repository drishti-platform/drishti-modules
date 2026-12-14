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
from pathlib import Path

import pytest

pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")

MODULE = Path(__file__).resolve().parent.parent


def group():
    spec = importlib.util.spec_from_file_location("energy_analytics_cli", MODULE / "cli" / "energy_analytics_py_cli.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    top = argparse.ArgumentParser()
    groups = top.add_subparsers()
    mod.register(groups, argparse.ArgumentParser(add_help=False), {})
    return top


def call(argv):
    a = group().parse_args(argv)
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
