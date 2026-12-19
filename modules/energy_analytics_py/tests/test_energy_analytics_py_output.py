# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The envelope, the values of the produced rows and the frames of the energy_markets tables."""
import math
from datetime import date
from pathlib import Path

import pytest
import yaml

from conftest import frames_of, hub_row, price_rows
pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")

from energy_analytics import base, cli, engines, registry
from energy_analytics.run import compute_all

MODULE = Path(__file__).resolve().parent.parent


def test_values_are_cleaned_the_way_the_jsonl_standard_wrote_them():
    assert engines.clean(1.23456789012) == 1.234568 and engines.clean(float("nan")) is None and engines.clean(math.inf) is None
    assert engines.clean(date(2026, 12, 6)) == "2026-12-06" and engines.clean("x") == "x" and engines.clean(7) == 7


def six_days():
    rows = []
    for d in range(1, 7):
        day = f"2026-12-{d:02d}"
        rows += price_rows("A", day, [10.0 + d + (h % 4) for h in range(24)]) + price_rows("B", day, [20.0 + 2 * d + (h % 3) for h in range(24)])
    return rows


def test_every_row_carries_method_and_inputs_and_envelope():
    frames = frames_of(power_price=six_days(), energy_hub=[hub_row("A", "AA"), hub_row("B", "BB")])
    res = compute_all(frames, date(2026, 12, 6), only=["price-profile", "price-volatility", "hub-correlation", "price-duration"])
    assert [r.status for r in res] == ["ok"] * 4
    for r in res:
        for row in r.rows:
            assert row["METHOD"] and row["INPUTS"].startswith("energy.power-price")
            assert row["business_date"] == "2026-12-06" and row["source"] == "energy_analytics_py 0.1.0"


def test_the_loaders_doc_column_is_decoded_to_its_fields():
    import json
    import polars as pl
    rows = six_days()
    doc = {"power-price": pl.DataFrame({"id": [str(i) for i in range(len(rows))], "doc": [json.dumps(r) for r in rows]}),
           "energy-hub": pl.DataFrame({"doc": [json.dumps(hub_row("A", "AA")), json.dumps(hub_row("B", "BB"))]})}
    a = compute_all(doc, date(2026, 12, 6), only=["price-profile"])
    b = compute_all(frames_of(power_price=rows, energy_hub=[hub_row("A", "AA"), hub_row("B", "BB")]), date(2026, 12, 6), only=["price-profile"])
    assert a[0].status == "ok" and a[0].rows == b[0].rows


def test_missing_table_is_named_and_the_rest_run():
    res = {r.kind: r for r in compute_all(frames_of(power_price=price_rows("A", "2026-12-02", [1.0] * 24)), date(2026, 12, 2))}
    assert res["price-profile"].status == "ok"                           # the hub table is optional for it: no price unit, and INPUTS says so
    assert "energy-hub (not found" in res["price-profile"].rows[0]["INPUTS"]
    assert res["load-price-fit"].status == "skipped" and "energy.power-load" in res["load-price-fit"].note
    assert res["mix-share"].status == "skipped" and "energy.generation-mix" in res["mix-share"].note
    assert res["storage-band"].status == "skipped"
    assert res["price-volatility"].status == "empty"                    # one day: below the minimum observations, no row and no guess


def test_hub_snapshot_after_the_day_is_used_and_shown():
    from energy_analytics.base import Context
    assert Context(frames_of(energy_hub=[hub_row("A", "AA", day="2026-12-06")]), date(2026, 12, 2)).hubs()["AREA_ID"].to_list() == ["AA"]


def test_business_date_window_works_on_text_and_date_columns():
    import polars as pl
    t = pl.DataFrame({"business_date": ["2026-12-01", "2026-12-05"]})
    assert base.window(t, date(2026, 12, 2), date(2026, 12, 6)).height == 1
    assert base.window(t.with_columns(pl.col("business_date").str.to_date("%Y-%m-%d")), None, date(2026, 12, 1)).height == 1


def test_registry_agrees_with_contracts_and_lake_form():
    lake = yaml.safe_load((MODULE / "lakes" / "energy_analytics_py.yaml").read_text(encoding="utf-8"))["tables"]
    for kind, mod in registry.ANALYTICS.items():
        c = yaml.safe_load((MODULE / "packs" / "energy_analytics_py" / "contracts" / f"{kind}.contract.yaml").read_text(encoding="utf-8"))
        assert c["key"] == mod.KEY and c["mnemonic"] == registry.WORDS[kind]
        names = [f["name"] for f in c["fields"]]
        assert registry.IDS[kind] in names and "METHOD" in names and "INPUTS" in names
        req = {f["name"] for f in c["fields"] if f["presence"] == "required"}
        assert {"METHOD", "INPUTS", registry.IDS[kind]} <= req
        assert lake[f"energy_analytics_py.{kind}"]["promote"] == registry.PROMOTE[kind] and lake[f"energy_analytics_py.{kind}"]["id"] == registry.IDS[kind]
        assert set(registry.PROMOTE[kind]) <= set(names)


def test_the_manifests_python_section_names_the_host_libraries_and_the_engine_jar():
    m = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))
    py = m["python"]
    assert py["version"] == "3.11" and py["path"] == ["python"]
    assert set(py["host-requires"]) == {"numpy", "pandas", "polars", "scipy"}      # no deltalake, no pyarrow, no loader: the kernel moves the frames
    assert "engines" not in py and "pool" not in py and m["engines"] == {"jars": ["energy_analytics_py.jar"]}      # the engines are one JAR, never the old pool form
    assert m["resources"]["memory-mb"] == 1024
    assert not (MODULE / "python" / "module-python.yaml").exists() and not (MODULE / "python" / "requirements.txt").exists()
    assert dict(cli.host_requires()) == py["host-requires"]


def test_check_prints_and_never_installs(capsys, monkeypatch):
    import importlib.metadata as md
    real = md.version
    monkeypatch.setattr(md, "version", lambda d: (_ for _ in ()).throw(md.PackageNotFoundError(d)) if d == "scipy" else real(d))
    import io
    out = io.StringIO()
    assert cli.check(out) == 1
    text = out.getvalue()
    assert "MISSING scipy" in text and 'python -m pip install "scipy>=1.13"' in text and "never installs" in text


def test_conditions_are_read_like_the_kernel_reads_them():
    assert cli.meets("2.2.0", ">=2.2") and not cli.meets("2.1.4", ">=2.2") and cli.meets("2.9", ">=2.0,<3") and not cli.meets("3.0", ">=2.0,<3")
