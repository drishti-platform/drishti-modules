#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Every module's committed test data is findable and keeps one id per record.

* Dates: the server rolls any date asked for back to a business day (on or before), so a kind whose files are all dated on a weekend is
  never found. Every ``data/testdata/**/<kind>.YYYY-MM-DD.jsonl.gz`` kind of every module has at least one weekday date.
* Ids: ``<module> build`` hands lake build the whole record id (the pack's ``lake: tables: <domain>.<kind>: id:``), never the first part
  of a compound key; with that id every record of energy_markets is its own row.
"""
from __future__ import annotations

import argparse
import contextlib
import gzip
import importlib.util
import io
import json
import re
from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
DATED = re.compile(r"^(?P<kind>.+)\.(?P<day>\d{4}-\d{2}-\d{2})\.jsonl\.gz$")


def _dated_kinds() -> dict[tuple[str, str], list[date]]:
    out: dict[tuple[str, str], list[date]] = defaultdict(list)
    for f in sorted(REPO.glob("modules/*/data/testdata/**/*.jsonl.gz")):
        m = DATED.match(f.name)
        if m:
            module = f.relative_to(REPO / "modules").parts[0]
            out[(module, str(f.parent.relative_to(REPO / "modules" / module / "data" / "testdata")) + "/" + m["kind"])].append(date.fromisoformat(m["day"]))
    return out


#: kinds known to be dated only on a weekend (2026-12-06, a Sunday) when this guard was written: each is fixed in its own module's
#: generator and removed from here; no kind is added
KNOWN_WEEKEND_ONLY = {
    ("aml", "aml/aml-report/aml-report"),
    ("geography", "geography/admin1/admin1"), ("geography", "geography/boundary/boundary"), ("geography", "geography/city/city"),
    ("geography", "geography/country/country"), ("geography", "geography/postal-area/postal-area"), ("geography", "geography/time-zone/time-zone"),
    ("private_markets", "pmarkets/pm-performance/pm-performance"),
}


def test_every_dated_kind_has_a_weekday_date():
    kinds = _dated_kinds()
    assert kinds, "no dated test data found under modules/*/data/testdata"
    weekend_only = {(mod, kind) for (mod, kind), days in kinds.items() if all(d.weekday() >= 5 for d in days)}
    new = sorted(f"{mod}: {kind} ({', '.join(d.isoformat() for d in kinds[(mod, kind)])})" for mod, kind in weekend_only - KNOWN_WEEKEND_ONLY)
    assert not new, "kinds dated only on a weekend (the server rolls a date back to a business day, so they are never found):\n" + "\n".join(new)
    fixed = sorted(f"{mod}: {kind}" for mod, kind in KNOWN_WEEKEND_ONLY - weekend_only)
    assert not fixed, "now dated on a weekday (or gone): remove from KNOWN_WEEKEND_ONLY:\n" + "\n".join(fixed)


# ------------------------------------------------------------------------------------------------ the record id lake build is given

class _CliError(Exception):
    def __init__(self, msg, rc=1):
        super().__init__(msg)
        self.rc = rc


def _cli(module: str):
    m = REPO / "modules" / module
    rel = (yaml.safe_load((m / "module.yaml").read_text(encoding="utf-8")).get("cli") or [])[0]
    spec = importlib.util.spec_from_file_location(f"cli_ids_{module}", m / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _dry_run_keys(module: str) -> dict[str, str | None]:
    """{kind: the --key the module's build passes to lake build} from a dry run."""
    mod = _cli(module)
    ap = argparse.ArgumentParser()
    groups = ap.add_subparsers(dest="group")
    mod.register(groups, argparse.ArgumentParser(add_help=False), {"Api": None, "CliError": _CliError, "say_json": print, "root": str(REPO)})
    a = ap.parse_args([module, "build", "--lake", "scratch", "--dry-run"])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        assert a.func(a, []) == 0
    keys = {}
    for line in buf.getvalue().splitlines():
        words = line.split()
        if "--kind" in words:
            kind = words[words.index("--kind") + 1]
            keys[kind] = words[words.index("--key") + 1] if "--key" in words else None
    return keys


def _table_ids(module: str) -> dict[str, str]:
    out = {}
    for y in (REPO / "modules" / module / "packs").glob("*/pack.yaml"):
        for name, t in (((yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("lake") or {}).get("tables") or {}).items():
            if isinstance(t, dict) and t.get("id"):
                out[name.rpartition(".")[2]] = t["id"]
    return out


GENERATED = sorted(f.parent.parent.name for f in REPO.glob("modules/*/cli/*_cli.py") if "def _row_id(" in f.read_text(encoding="utf-8"))


@pytest.mark.parametrize("module", GENERATED)
def test_build_passes_the_whole_record_id(module):
    keys, ids = _dry_run_keys(module), _table_ids(module)
    for kind, key in keys.items():
        assert key is None or "+" not in key, f"{module} {kind}: --key {key} is a compound key"
        if kind in ids:
            assert key == ids[kind], f"{module} {kind}: build passes --key {key}, the pack's table id is {ids[kind]}"


def test_energy_markets_ids_are_unique_per_record():
    """With the id build passes, each energy_markets record is its own row: as many distinct (id, business_date) as records."""
    keys = _dry_run_keys("energy_markets")
    assert keys.get("power-price") == "PRICE_ID"
    for kind, key in keys.items():
        rows = [json.loads(line) for f in sorted((REPO / "modules/energy_markets/data/testdata/energy" / kind).glob("*.jsonl.gz"))
                for line in gzip.open(f, "rt", encoding="utf-8") if line.strip()]
        assert rows, kind
        ids = {(r.get(key), r.get("business_date")) for r in rows}
        assert None not in {i for i, _ in ids}, f"{kind}: records without {key}"
        assert len(ids) == len(rows), f"{kind}: {len(rows)} records but {len(ids)} distinct {key}"
