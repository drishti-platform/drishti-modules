# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's CLI group (cli/energy_analytics_cli.py), driven the way the framework's drishti.py registers it."""
import argparse
import importlib.util
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent.parent


def group():
    spec = importlib.util.spec_from_file_location("energy_analytics_cli", MODULE / "cli" / "energy_analytics_cli.py")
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
    assert call(["energy-analytics-py", "kinds"]) == 0
    out = capsys.readouterr().out
    assert "PVOL" in out and "price-volatility" in out and out.count("\n") == 7
    assert call(["energy-analytics-py", "explain", "storage-band"]) == 0
    assert "NO_BAND" in capsys.readouterr().out
    assert call(["energy-analytics-py", "check"]) == 0


def test_run_through_the_group(tmp_path, capsys):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from conftest import price_rows, write_table
    write_table(tmp_path / "lake", "power-price", price_rows("A", "2026-12-02", [1.0] * 24))
    assert call(["energy-analytics-py", "run", "--lake", str(tmp_path / "lake"), "--as-of", "2026-12-02", "--no-load", "--only", "price-profile"]) == 0
    assert "price-profile" in capsys.readouterr().out
    assert call(["energy-analytics-py", "run", "--lake", "bare-name", "--as-of", "2026-12-02"]) == 1
    assert "absolute" in capsys.readouterr().out
