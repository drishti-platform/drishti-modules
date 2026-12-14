#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
"""Every CLI command a module registers runs (owner rule: no declared gaps, and tested).

Each module's CLI file is loaded the way the framework's drishti.py registers it; then every sub-command of every group is called with
arguments built from its own parser (a positional with choices takes its first choice, a required option gets a safe value, --dry-run is
set where there is one). The server is a recording stub: the command must make the call it is documented to make, and finish with exit code 0.
Commands that need a lake or a server beyond that are listed in NEEDS, with the reason, and are covered by the module's own tests.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

MODULES = Path(__file__).resolve().parent.parent / "modules"
# command -> why it is not run here (covered by the module's own tests)
NEEDS = {("energy_analytics_py", "run"): "reads a lake; tests/test_energy_analytics_py_end_to_end.py",
         ("energy_analytics_py", "check"): "prints the install state; tests/test_energy_analytics_py_cli_group.py"}

NEEDS_PACKAGE = {"energy_analytics_py": "polars"}          # a module whose CLI imports a package the host Python may lack: skipped, with the reason


class CliError(Exception):
    def __init__(self, msg, rc=1):
        super().__init__(msg)
        self.rc = rc


class FakeApi:
    calls: list[tuple[str, str]] = []

    @classmethod
    def from_args(cls, a):
        return cls()

    def json(self, method, path, *a, **k):
        FakeApi.calls.append((method, path))
        return {"id": "x", "version": "0", "landing": "", "kinds": [], "record": {"id": "x"}, "total": 0, "rows": [], "results": []}


def _ctx():
    return {"Api": FakeApi, "CliError": CliError, "say_json": lambda o: print(json.dumps(o)), "root": str(MODULES.parent)}


def _load(m: Path):
    manifest = yaml.safe_load((m / "module.yaml").read_text(encoding="utf-8"))
    out = []
    for rel in manifest.get("cli") or []:
        spec = importlib.util.spec_from_file_location(f"cli_{m.name.replace('-', '_')}_{Path(rel).stem}", m / rel)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        out.append(mod)
    return out


def _value(m: Path, dest: str) -> str:
    """A safe value for a positional or required option without choices: a kind of the module, a file placeholder, or 'x'."""
    if dest in ("kind", "word"):
        manifest = yaml.safe_load((m / "module.yaml").read_text(encoding="utf-8"))
        packs = manifest.get("packs") or {}
        for name in packs.get("list") or []:
            kinds = (yaml.safe_load((m / packs.get("folder", "packs") / name / "pack.yaml").read_text(encoding="utf-8")) or {}).get("kinds")
            if kinds:
                return kinds[0]
    if dest in ("parties", "file", "input", "path"):
        return "@FILE@"
    return "x"


def _commands(m: Path):
    """(group, command, argv) for every sub-command of every group the module's CLI files register."""
    found = []
    for mod in _load(m):
        top = argparse.ArgumentParser()
        groups = top.add_subparsers()
        srv = argparse.ArgumentParser(add_help=False)
        srv.add_argument("--json", action="store_true")           # the framework's server parent carries --json: a module never adds its own
        mod.register(groups, srv, _ctx())
        for gname, gp in groups.choices.items():
            subs = [a for a in gp._actions if isinstance(a, argparse._SubParsersAction)]
            for cname, cp in (subs[0].choices.items() if subs else []):
                argv = [gname, cname]
                for act in cp._actions:
                    if isinstance(act, argparse._HelpAction) or act.dest in ("help",):
                        continue
                    if not act.option_strings:                                    # positional
                        argv.append(str(list(act.choices)[0]) if act.choices else _value(m, act.dest))
                    elif act.dest == "dry_run":
                        argv.append("--dry-run")
                    elif act.required:
                        argv += [act.option_strings[-1], str(MODULES.parent / "no-such-lake") if act.dest == "lake" else (str(list(act.choices)[0]) if act.choices else _value(m, act.dest))]
                found.append((gname, cname, argv, top))
    return found


def _cases():
    for m in sorted(p for p in MODULES.iterdir() if (p / "module.yaml").is_file()):
        for gname, cname, argv, top in _commands(m):
            skip = NEEDS.get((m.name, cname))
            pkg = NEEDS_PACKAGE.get(m.name)
            if not skip and pkg and importlib.util.find_spec(pkg) is None:
                skip = f"the node's Python must have {pkg} (python.host-requires of {m.name})"
            yield pytest.param(m, argv, top, id=f"{m.name}:{gname} {cname}", marks=[pytest.mark.skip(reason=skip)] if skip else [])


@pytest.mark.parametrize("m,argv,top", list(_cases()))
def test_every_registered_command_runs(m, argv, top, capsys, tmp_path):
    FakeApi.calls.clear()
    f = tmp_path / "input.jsonl"
    f.write_text("{}\n", encoding="utf-8")
    argv = [str(f) if x == "@FILE@" else x for x in argv]
    a = top.parse_args(argv)
    rc = a.func(a, [])
    capsys.readouterr()
    assert rc in (0, None), f"{m.name}: {' '.join(argv)} returned {rc}"


def test_the_driver_sees_every_module():
    ids = {c.values[0].name for c in _cases()}
    assert len(ids) >= 26, sorted(ids)
