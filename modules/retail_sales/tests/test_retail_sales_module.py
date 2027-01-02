# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Module checks that need no server: every YAML parses, the manifest matches its files, the contracts pass the Lake contract checker, the
committed sample is deterministic, small (10,000 rows a table at most) and valid against the contracts.

    PYTHONPATH=<unpacked Lake wheel> python -m pytest tests -q        (the Lake wheel is imported, never installed)
"""
import glob
import gzip
import json
import os
import subprocess
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, ".."))
KINDS = ["store", "product", "customer", "promotion", "retail-calendar", "sales-line", "stock-position"]


def _run_cli(mid, *argv):
    """Registers the module's CLI group the way drishti.py does and runs one command; returns its exit code."""
    import argparse
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"{mid}_cli", os.path.join(MOD, "cli", f"{mid}_cli.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    top = argparse.ArgumentParser()
    mod.register(top.add_subparsers(), argparse.ArgumentParser(add_help=False), {"Api": None, "CliError": RuntimeError, "say_json": print})
    a = top.parse_args([mid, *argv])
    return a.func(a, [])


def load(rel):
    with open(os.path.join(MOD, rel), encoding="utf-8") as f:
        return yaml.safe_load(f)


def test_every_yaml_parses():
    files = [p for p in glob.glob(os.path.join(MOD, "**", "*.yaml"), recursive=True) if "/target/" not in p]
    assert len(files) > 30
    for p in files:
        yaml.safe_load(open(p, encoding="utf-8"))


def test_manifest_matches_files():
    m = load("module.yaml")
    assert m["id"] == "retail_sales" and m["version"] == "0.1.4"
    assert m["landing"] == "home:retail_sales"
    assert set(m["provides"]["kinds"]["retail_sales"]) == set(KINDS)
    words = set(m["functions"])
    pack = load("packs/retail_sales/pack.yaml")
    assert words == set(pack["mnemonics"])
    for c in m["cli"]:
        assert os.path.exists(os.path.join(MOD, c)), c
    assert os.path.exists(os.path.join(MOD, m["lenses"]))
    for d in ("README.md", "docs/GUIDE.md", "docs/DATA_GUIDE.md"):
        assert "COMMANDS" in open(os.path.join(MOD, d), encoding="utf-8").read() or d.endswith("DATA_GUIDE.md")
    for k in KINDS:
        assert os.path.exists(os.path.join(MOD, f"packs/retail_sales/contracts/{k}.contract.yaml"))
        assert os.path.exists(os.path.join(MOD, f"packs/retail_sales/sutras/retail_sales/{k}.v1.sutra.yaml"))
    assert {n["kind"] for n in load("data/needs.yaml")["needs"]} >= set(KINDS)


def test_contracts_pass_the_checker():
    from drishti_lake import contracts
    prof = contracts.Profile(properties={"mnemonic": {"type": "string"}, "pack": {"type": "string"}, "class": {"type": "string"}, "binding-hint": {"type": "object"}}, required=())
    for k in KINDS:
        c = contracts.load(os.path.join(MOD, f"packs/retail_sales/contracts/{k}.contract.yaml"))
        assert contracts.schema_problems(c, prof) == [], k


def test_sample_is_valid_and_small():
    assert _run_cli("retail_sales", "verify", "--data", os.path.join(MOD, "data/testdata")) == 0
    for k in KINDS:
        n = 0
        for p in glob.glob(os.path.join(MOD, "data/testdata/retail", k, "*.jsonl.gz")):
            n += sum(1 for _ in gzip.open(p, "rt", encoding="utf-8"))
        assert 0 < n <= 10000, (k, n)


def test_generator_is_deterministic(tmp_path):
    for out in ("a", "b"):
        subprocess.run([sys.executable, os.path.join(MOD, "tools/generate_data.py"), "--out", str(tmp_path / out)], check=True, capture_output=True)
    for p in glob.glob(str(tmp_path / "a" / "retail" / "*" / "*.jsonl.gz")):
        q = p.replace(str(tmp_path / "a"), str(tmp_path / "b"))
        assert gzip.open(p).read() == gzip.open(q).read()
        assert gzip.open(p).read() == gzip.open(p.replace(str(tmp_path / "a"), os.path.join(MOD, "data/testdata"))).read()


def test_build_and_verify_installed_as_a_package_read_the_package_s_own_data(tmp_path, monkeypatch):
    """A module is installed as one .dmod file: its commands run out of it, so ``build`` and ``verify`` unpack the data they read."""
    import argparse
    import zipfile
    package = tmp_path / "retail_sales-1.dmod"
    with zipfile.ZipFile(package, "w") as z:
        for folder in ("cli", "data/testdata", "packs"):
            for base, _dirs, files in os.walk(os.path.join(MOD, folder)):
                for f in files:
                    if not f.endswith(".pyc"):
                        z.write(os.path.join(base, f), os.path.relpath(os.path.join(base, f), MOD))
    name = f"{package}!/cli/retail_sales_cli.py"
    with zipfile.ZipFile(package) as z:
        code = compile(z.read("cli/retail_sales_cli.py"), name, "exec")
    ns = {"__name__": "packaged_cli", "__file__": name}
    exec(code, ns)
    top = argparse.ArgumentParser()
    ns["register"](top.add_subparsers(), argparse.ArgumentParser(add_help=False), {"Api": None, "CliError": RuntimeError, "say_json": print})
    loaded = []

    def run(cmd, **_kwargs):
        files = next(c for c in cmd if c.startswith("source.files=")).split("=", 1)[1]
        loaded.append(bool(glob.glob(files)))
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", run)
    a = top.parse_args(["retail_sales", "build", "--lake", str(tmp_path / "lake")])
    assert a.func(a, []) == 0
    assert loaded and all(loaded), loaded
    a = top.parse_args(["retail_sales", "verify"])
    assert a.func(a, []) == 0
