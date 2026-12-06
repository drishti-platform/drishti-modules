# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""One run over the energy_markets sample into a scratch lake under ~/drishti-bench-scratch/modules-lane (the root is passed explicitly)."""
import os
import shutil
from datetime import date
from pathlib import Path

import polars as pl
import pytest

pytest.importorskip("drishti_lake", reason="the Drishti Lake loader wheel must be on PYTHONPATH")
from energy_analytics import base
from energy_analytics.registry import ANALYTICS
from energy_analytics.run import exit_code, run
from energy_analytics.sample import build_lake

MODULE = Path(__file__).resolve().parent.parent
SAMPLE = MODULE.parent / "energy_markets" / "data" / "testdata" / "energy"
SCRATCH = Path(os.environ.get("ENERGY_ANALYTICS_SCRATCH", str(Path.home() / "drishti-bench-scratch" / "modules-lane")))
DAY = date(2026, 12, 6)
EXPECTED = {"price-profile": 14, "price-volatility": 7, "hub-correlation": 49, "price-duration": 147, "mix-share": 24, "load-price-fit": 7, "storage-band": 6}


@pytest.fixture(scope="module")
def lake():
    root = SCRATCH / f"pytest-e2e-{os.getpid()}"
    shutil.rmtree(root, ignore_errors=True)
    build_lake(SAMPLE, root / "lake")
    yield root / "lake"
    shutil.rmtree(root, ignore_errors=True)


def energy_files(lake):
    return sorted(str(p.relative_to(lake)) for p in (lake / "energy").rglob("*") if p.is_file())


def test_run_writes_jsonl_and_loads_delta(lake):
    before = energy_files(lake)
    res = run(lake, DAY)
    assert exit_code(res) == 0, [(r.kind, r.status, r.note) for r in res]
    assert {r.kind: r.rows for r in res} == EXPECTED
    for r in res:
        assert Path(r.file) == lake / "energy_analytics_py_results" / r.kind / f"{r.kind}.2026-12-06.jsonl.gz"
        lines = base.read_jsonl(r.file)
        assert len(lines) == r.rows and all(x["METHOD"] and x["INPUTS"] for x in lines)
        t = pl.read_delta(str(lake / "energy_analytics_py" / r.kind))
        assert t.height == r.rows and set(t["business_date"].cast(str)) == {"2026-12-06"}
    assert energy_files(lake) == before                               # the energy_markets tables were only read


def test_rerun_replaces_the_day(lake):
    run(lake, DAY, only=["price-profile"])
    assert pl.read_delta(str(lake / "energy_analytics_py" / "price-profile")).height == EXPECTED["price-profile"]


def test_known_figures_of_the_sample(lake):
    t = pl.read_delta(str(lake / "energy_analytics_py" / "price-profile"))
    docs = pl.read_ndjson(__import__("io").BytesIO("\n".join(t["doc"].to_list()).encode())).filter((pl.col("HUB_ID") == "EHUB-ERCOT-HB-NORTH") & (pl.col("PRICE_TYPE") == "DAY_AHEAD"))
    raw = base.read_table(lake, "power-price", DAY, DAY)
    mine = raw.filter((pl.col("HUB_ID") == "EHUB-ERCOT-HB-NORTH") & (pl.col("PRICE_TYPE") == "DAY_AHEAD"))["PRICE"]
    assert docs["AVG_PRICE"][0] == pytest.approx(mine.mean(), abs=1e-6) and docs["MAX_PRICE"][0] == mine.max()
    mix = base.read_jsonl(lake / "energy_analytics_py_results" / "mix-share" / "mix-share.2026-12-06.jsonl.gz")
    for area in {r["AREA_ID"] for r in mix}:
        assert sum(r["SHARE_PCT"] for r in mix if r["AREA_ID"] == area) == pytest.approx(100, abs=1e-3)
    band = base.read_jsonl(lake / "energy_analytics_py_results" / "storage-band" / "storage-band.2026-12-06.jsonl.gz")
    assert {r["POSITION"] for r in band} == {"NO_BAND"} and all(r["AGENCY_POSITION"] in ("ABOVE", "WITHIN", "BELOW") for r in band)


def test_shipped_sample_matches_a_fresh_run(lake, tmp_path):
    for r in run(lake, DAY, tmp_path / "out", do_load=False):
        shipped = MODULE / "data" / "testdata" / "energy_analytics_py" / r.kind / f"{r.kind}.2026-12-06.jsonl.gz"
        assert base.read_jsonl(shipped) == base.read_jsonl(r.file), r.kind
