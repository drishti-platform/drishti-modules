# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The envelope, the JSONL and the reading of Delta tables."""
import gzip
import json
from datetime import date
from pathlib import Path

import pytest
import yaml

from conftest import hub_row, price_rows, write_table
from energy_analytics import base, cli, registry
from energy_analytics.run import run

MODULE = Path(__file__).resolve().parent.parent.parent


def test_jsonl_name_format_and_nan(tmp_path):
    rows = [{"A": 1.23456789012, "B": float("nan"), "C": date(2026, 12, 6), "D": "x", "business_date": "2026-12-06"}]
    p = base.write_jsonl(tmp_path, "price-profile", date(2026, 12, 6), rows)
    assert p == tmp_path / "price-profile" / "price-profile.2026-12-06.jsonl.gz"
    lines = gzip.open(p, "rt", encoding="utf-8").read().splitlines()
    assert len(lines) == 1 and json.loads(lines[0]) == {"A": 1.234568, "B": None, "C": "2026-12-06", "D": "x", "business_date": "2026-12-06"}
    q = base.write_jsonl(tmp_path / "again", "price-profile", date(2026, 12, 6), rows)
    assert p.read_bytes() == q.read_bytes()                            # the same rows, the same bytes


def test_every_row_carries_method_and_inputs_and_envelope(tmp_path):
    lake = tmp_path / "lake"
    rows = []
    for d in range(1, 7):
        day = f"2026-12-{d:02d}"
        rows += price_rows("A", day, [10.0 + d + (h % 4) for h in range(24)]) + price_rows("B", day, [20.0 + 2 * d + (h % 3) for h in range(24)])
    write_table(lake, "power-price", rows)
    write_table(lake, "energy-hub", [hub_row("A", "AA"), hub_row("B", "BB")])
    res = run(lake, date(2026, 12, 6), tmp_path / "out", do_load=False, only=["price-profile", "price-volatility", "hub-correlation", "price-duration"])
    assert [r.status for r in res] == ["ok"] * 4
    for r in res:
        for row in base.read_jsonl(r.file):
            assert row["METHOD"] and row["INPUTS"].startswith("energy.power-price")
            assert row["business_date"] == "2026-12-06" and row["source"] == "energy-analytics-py 0.1.0"
        assert Path(r.file).name == f"{r.kind}.2026-12-06.jsonl.gz"


def test_missing_table_is_named_and_the_rest_run(tmp_path):
    lake = tmp_path / "lake"
    write_table(lake, "power-price", price_rows("A", "2026-12-02", [1.0] * 24))
    res = {r.kind: r for r in run(lake, date(2026, 12, 2), tmp_path / "out", do_load=False)}
    assert res["price-profile"].status == "ok"                           # the hub table is optional for it: no price unit, and INPUTS says so
    assert "energy-hub (not found" in base.read_jsonl(res["price-profile"].file)[0]["INPUTS"]
    assert res["load-price-fit"].status == "skipped" and "energy.power-load" in res["load-price-fit"].note
    assert res["mix-share"].status == "skipped" and "energy.generation-mix" in res["mix-share"].note and str(lake) in res["mix-share"].note
    assert res["storage-band"].status == "skipped"
    assert res["price-volatility"].status == "empty"                    # one day: below the minimum observations, no row and no guess


def test_lake_must_be_an_absolute_folder():
    with pytest.raises(ValueError, match="absolute"):
        run("lakes/energy", date(2026, 12, 6))


def test_hub_snapshot_after_the_day_is_used_and_shown(tmp_path):
    lake = tmp_path / "lake"
    write_table(lake, "energy-hub", [hub_row("A", "AA", day="2026-12-06")])
    from energy_analytics.base import Context
    assert Context(lake, date(2026, 12, 2)).hubs()["AREA_ID"].to_list() == ["AA"]


def test_registry_agrees_with_contracts_and_lake_form():
    lake = yaml.safe_load((MODULE / "lakes" / "energy-analytics-py.yaml").read_text(encoding="utf-8"))["tables"]
    for kind, mod in registry.ANALYTICS.items():
        c = yaml.safe_load((MODULE / "packs" / "energy-analytics-py" / "contracts" / f"{kind}.contract.yaml").read_text(encoding="utf-8"))
        assert c["key"] == mod.KEY and c["mnemonic"] == registry.WORDS[kind]
        names = [f["name"] for f in c["fields"]]
        assert registry.IDS[kind] in names and "METHOD" in names and "INPUTS" in names
        req = {f["name"] for f in c["fields"] if f["presence"] == "required"}
        assert {"METHOD", "INPUTS", registry.IDS[kind]} <= req
        assert lake[f"energy-analytics-py.{kind}"]["promote"] == registry.PROMOTE[kind] and lake[f"energy-analytics-py.{kind}"]["id"] == registry.IDS[kind]
        assert set(registry.PROMOTE[kind]) <= set(names)


def test_module_python_yaml_and_requirements_agree():
    mp = yaml.safe_load((MODULE / "python" / "module-python.yaml").read_text(encoding="utf-8"))
    assert mp["package"] == "energy_analytics" and set(mp["entry-points"]) == {"run", "check", "explain", "kinds"}
    assert mp["data"]["writes-only"] == ["energy-analytics-py"]
    floors = dict(cli.requirements())
    assert {k: ">=" + v for k, v in floors.items()} == mp["requires"]["libraries"]
    assert set(mp["entry-points"]["run"]["writes"]) == {f"energy-analytics-py.{k}" for k in registry.ANALYTICS}


def test_check_prints_and_never_installs(capsys, monkeypatch):
    import importlib.metadata as md
    real = md.version
    monkeypatch.setattr(md, "version", lambda d: (_ for _ in ()).throw(md.PackageNotFoundError(d)) if d == "scipy" else real(d))
    import io
    out = io.StringIO()
    assert cli.check(out) == 1
    text = out.getvalue()
    assert "MISSING scipy" in text and 'python -m pip install "scipy>=' in text and "never installs" in text
