# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Every link rule of the Python risk modules' contracts names a record in the module's own sample data: a link that names no record is not
shipped (the server's quality link rule would fail on the sample)."""
from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest
import yaml

MODULES = Path(__file__).resolve().parent.parent / "modules"
RISK_MODULES = ["sa_cva_py", "sa_ccr_py", "large_exposures_py"]


def _contracts(module: str) -> dict[str, dict]:
    files = sorted((MODULES / module / "packs").glob("*/contracts/*.contract.yaml"))
    return {f.name.removesuffix(".contract.yaml"): yaml.safe_load(f.read_text(encoding="utf-8")) for f in files}


def _rows(module: str, kind: str) -> list[dict]:
    out = []
    for f in sorted((MODULES / module / "data" / "testdata").rglob(f"{kind}.*.jsonl.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as h:
            out += [json.loads(line) for line in h]
    return out


@pytest.mark.parametrize("module", RISK_MODULES)
def test_every_link_rule_holds_on_the_sample_data(module):
    contracts = _contracts(module)
    broken = []
    for kind, contract in contracts.items():
        for rule in contract.get("validation") or []:
            if rule.get("rule") != "link" or rule["kind"] not in contracts:   # a kind of another lake: not in this module's sample
                continue
            key = contracts[rule["kind"]]["key"]
            if len(key) != 1:
                broken.append(f"{kind}.{rule['field']}: {rule['kind']} has no single key")
                continue
            there = {(r.get("business_date"), r.get(key[0])) for r in _rows(module, rule["kind"])}
            missing = sorted({str(r[rule["field"]]) for r in _rows(module, kind)
                              if r.get(rule["field"]) is not None and (r.get("business_date"), r[rule["field"]]) not in there})
            if missing:
                broken.append(f"{kind}.{rule['field']} -> {rule['kind']}: {len(missing)} name no record, e.g. {missing[:3]}")
    assert not broken, "\n  ".join(broken)
