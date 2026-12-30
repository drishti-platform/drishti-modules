# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The generated module command line, installed as a package: the framework reads the command file straight out of the .dmod
(``<x>.dmod!/cli/<file>``), so the module's data files and packs come out of the package. ``build`` hands the settings files of the run on
to the loader, lays each table out as its pack declares and stops on the loader's first non-zero exit code; ``build`` and ``verify`` stop
with an error when no data file is found."""
from __future__ import annotations

import argparse
import subprocess
import sys
import types
import zipfile
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
#: every module whose command line is written from the one template (tools/modgen.py cli_py); a module's own (CLI_OWN) is not
GENERATED = tuple(sorted(f.parent.parent.name for f in (REPO / "modules").glob("*/cli/*_cli.py") if "def _pack_of(" in f.read_text(encoding="utf-8")))
OWN = ("energy_analytics_py", "it_operations", "retail_sales")


def test_every_module_but_those_with_a_command_line_of_their_own_uses_the_one_template():
    every = {f.parent.parent.name for f in (REPO / "modules").glob("*/cli/*_cli.py")}
    assert set(GENERATED) == every - set(OWN) and {"sa_cva_py", "aml", "workforce", "watchlists"} <= set(GENERATED)


class CliError(Exception):
    def __init__(self, msg, rc=1):
        super().__init__(msg)
        self.rc = rc


def _dmod(tmp: Path, module: str, with_data: bool = True) -> Path:
    src = REPO / "modules" / module
    out = tmp / f"{module}-9.9.9.dmod"
    tracked = subprocess.run(["git", "ls-files", "."], cwd=src, capture_output=True, text=True, check=True).stdout.split()
    with zipfile.ZipFile(out, "w") as z:
        for rel in tracked:
            if with_data or not rel.startswith("data/"):
                z.write(src / rel, rel)
    return out


def _load(dmod: Path, module: str):
    """The command file as the framework's drishti_parser.load_module_cli reads it out of a package."""
    rel = f"cli/{module}_cli.py"
    with zipfile.ZipFile(dmod) as z:
        source = z.read(rel).decode("utf-8")
    mod = types.ModuleType(f"modcli_{module}_test")
    mod.__file__ = f"{dmod}!/{rel}"
    exec(compile(source, mod.__file__, "exec"), mod.__dict__)
    return mod


def _run(mod, module: str, argv: list[str]) -> int:
    top = argparse.ArgumentParser()
    groups = top.add_subparsers()
    srv = argparse.ArgumentParser(add_help=False)
    srv.add_argument("--json", action="store_true")
    mod.register(groups, srv, {"Api": None, "CliError": CliError, "say_json": print, "root": "/drishti"})
    a = top.parse_args([module, *argv])
    return a.func(a, [])


@pytest.fixture
def settings(monkeypatch):
    """drishti.py's record of the settings files it was started with (javacmd.settings())."""
    fake = types.ModuleType("javacmd")
    fake.settings = lambda: ("/site/base.ini,/site/banking.ini", {})
    monkeypatch.setitem(sys.modules, "javacmd", fake)


@pytest.mark.parametrize("module", GENERATED)
def test_build_from_a_package_reads_its_data_and_hands_the_settings_on(module, tmp_path, monkeypatch, capsys, settings):
    monkeypatch.setenv("TMPDIR", str(tmp_path / "scratch"))
    (tmp_path / "scratch").mkdir()
    import tempfile
    monkeypatch.setattr(tempfile, "tempdir", None)
    mod = _load(_dmod(tmp_path, module), module)
    calls = []
    monkeypatch.setattr(subprocess, "run", lambda cmd, *a, **k: calls.append(cmd) or types.SimpleNamespace(returncode=0))
    assert _run(mod, module, ["build", "--lake", "demo"]) == 0
    assert calls, "no lake build started: the package's data files were not found"
    for cmd in calls:
        assert cmd[2:4] == ["--settings", "/site/base.ini,/site/banking.ini"] and cmd[4:6] == ["lake", "build"]
        pack = Path(cmd[cmd.index("--pack") + 1])
        assert pack.name and "--new-table" not in cmd and "--table" not in cmd
        assert str(pack).startswith(str(tmp_path / "scratch"))
    assert not any((tmp_path / "scratch").iterdir()), "the scratch copy of the package was left behind"
    assert _run(mod, module, ["verify"]) == 0
    assert "rows checked" in capsys.readouterr().out


@pytest.mark.parametrize("module", GENERATED)
def test_a_package_without_data_files_fails_loudly(module, tmp_path):
    mod = _load(_dmod(tmp_path, module, with_data=False), module)
    for argv in (["build", "--lake", "demo", "--dry-run"], ["verify"]):
        with pytest.raises(CliError, match="no data files") as e:
            _run(mod, module, argv)
        assert e.value.rc == 1


def test_the_loaders_exit_code_is_the_commands(tmp_path, monkeypatch):
    mod = _load(_dmod(tmp_path, "sa_cva_py"), "sa_cva_py")
    monkeypatch.setattr(subprocess, "run", lambda cmd, *a, **k: types.SimpleNamespace(returncode=2))
    with pytest.raises(CliError, match="failed") as e:
        _run(mod, "sa_cva_py", ["build", "--lake", "demo"])
    assert e.value.rc == 2


def test_without_settings_the_child_gets_none(tmp_path, monkeypatch, capsys):
    monkeypatch.delitem(sys.modules, "javacmd", raising=False)
    mod = _load(_dmod(tmp_path, "sa_cva_py"), "sa_cva_py")
    _run(mod, "sa_cva_py", ["build", "--lake", "demo", "--dry-run", "--only", "sacva-capital"])
    out = capsys.readouterr().out
    assert "lake build" in out and "--settings" not in out and "--pack" in out


def test_tally_and_a_modules_own_command_read_the_package(tmp_path, capsys):
    mod = _load(_dmod(tmp_path, "aml"), "aml")
    assert _run(mod, "aml", ["tally", "aml-alert", "--by", "STATUS"]) == 0
    assert capsys.readouterr().out.strip(), "a count per value"
    wl = _load(_dmod(tmp_path, "watchlists"), "watchlists")
    parties = tmp_path / "parties.jsonl"
    parties.write_text('{"PARTY_ID": "P1", "ID_TYPE": "LEI", "ID_VALUE": "none"}\n', encoding="utf-8")
    assert _run(wl, "watchlists", ["match", "--parties", str(parties)]) == 0
    assert "listed; matched on identifiers only" in capsys.readouterr().out
    assert _run(mod, "aml", ["verify"]) == 0, "the module's rules hold on its own data"
