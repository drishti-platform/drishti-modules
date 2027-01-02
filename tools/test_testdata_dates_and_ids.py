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

* Dates: the server rolls any date asked for back to a business day (on or before), so records dated after the last business day do not
  open as of it. The newest date of every ``data/testdata/**/<kind>.YYYY-MM-DD.jsonl.gz`` kind of every module is a business day.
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

from sample_dates import HOLIDAYS, quarter_ends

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


#: kinds whose newest sample date is not yet a business day; no kind is added, and a kind leaves the list when its data is redated
PENDING: set[tuple[str, str]] = {
    ("aml", f"aml/{k}/{k}") for k in ("aml-account", "aml-alert", "aml-case", "aml-case-decision", "aml-customer", "aml-transaction")
} | {
    ("energy_markets", f"energy/{k}/{k}") for k in ("generation-mix", "outage", "power-load", "power-price")
} | {
    ("payments", f"payments/{k}/{k}") for k in ("payment", "payment-cutoff", "payment-exception", "payment-flow", "payment-fraud-flag", "payment-settlement")
}


def _business_day(d: date) -> bool:
    """A weekday that is no holiday of the site calendar (tools/sample_dates.py); a quarter end is a reporting date and stands."""
    return d.weekday() < 5 and (d not in HOLIDAYS or d.isoformat() in quarter_ends(d.isoformat(), 1))


def _newest_not_business_day(kinds: dict[tuple[str, str], list[date]]) -> set[tuple[str, str]]:
    """The kinds whose newest date is not a business day."""
    return {key for key, days in kinds.items() if not _business_day(max(days))}


def test_every_dated_kind_has_its_newest_date_on_a_business_day():
    kinds = _dated_kinds()
    assert kinds, "no dated test data found under modules/*/data/testdata"
    late = _newest_not_business_day(kinds)
    new = sorted(f"{mod}: {kind} (newest {max(kinds[(mod, kind)]).isoformat()})" for mod, kind in late - PENDING)
    assert not new, "kinds whose newest date is not a business day (latest records do not open as of the business day):\n" + "\n".join(new)
    fixed = sorted(f"{mod}: {kind}" for mod, kind in PENDING - late)
    assert not fixed, "now on a business day (or gone): remove from PENDING:\n" + "\n".join(fixed)


@pytest.mark.parametrize("newest", ["2026-12-05", "2026-12-06", "2026-12-25"], ids=["saturday", "sunday", "holiday"])
def test_a_newest_date_off_the_business_calendar_is_found(newest):
    """Seeded fault: an earlier business day does not excuse the newest date."""
    kinds = {("m", "d/late"): [date(2026, 12, 4), date.fromisoformat(newest)], ("m", "d/good"): [date(2026, 11, 28), date(2026, 12, 4)]}
    assert _newest_not_business_day(kinds) == {("m", "d/late")}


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
