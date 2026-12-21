# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The seven kinds computed from the energy_markets sample as frames (what the kernel hands the engines) equal, row for row, what the sidecar worker
wrote for the same day and what the module ships as its sample: the golden of the move onto the pool (KERNEL_AND_MODULES.md section 4.6.4, step 8).
The shipped JSONL under data/testdata/energy_analytics_py is that golden: the sidecar run's output, kept as it was."""
import gzip
import json
from datetime import date
from pathlib import Path

import pytest

pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")
from energy_analytics.engines import ENGINES, clean
from energy_analytics.run import compute_all, exit_code
from energy_analytics.sample import load_frames
from energy_analytics.version import SOURCE

MODULE = Path(__file__).resolve().parent.parent
SAMPLE = MODULE.parent / "energy_markets" / "data" / "testdata" / "energy"
DAY = date(2026, 12, 6)
EXPECTED = {"price-profile": 14, "price-volatility": 7, "hub-correlation": 49, "price-duration": 147, "mix-share": 24, "load-price-fit": 7, "storage-band": 6}


def shipped(kind: str) -> list[dict]:
    with gzip.open(MODULE / "data" / "testdata" / "energy_analytics_py" / kind / f"{kind}.2026-12-06.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


@pytest.fixture(scope="module")
def results():
    return compute_all(load_frames(SAMPLE), DAY)


def test_every_kind_is_computed(results):
    assert exit_code(results) == 0, [(r.kind, r.status, r.note) for r in results]
    assert {r.kind: len(r.rows) for r in results} == EXPECTED
    assert all(x["METHOD"] and x["INPUTS"] for r in results for x in r.rows)


def figures(rows: list[dict]) -> list[dict]:
    """The rows without ``source`` (the module and version that wrote them): the golden was written by 0.1.0 and is kept as it was."""
    return [{k: v for k, v in row.items() if k != "source"} for row in rows]


def test_the_golden_the_sidecar_run_shipped_equals_the_frames_run(results):
    for r in results:
        got = [{k: clean(v) for k, v in row.items()} for row in r.rows]
        assert figures(got) == figures(shipped(r.kind)), r.kind
        assert {x["source"] for x in shipped(r.kind)} == {"energy_analytics_py 0.1.0"} and {x["source"] for x in got} == {SOURCE}


def test_each_engine_returns_the_rows_of_its_kind(results):
    from energy_analytics.base import Context
    ctx = Context(frames=load_frames(SAMPLE), as_of=DAY)
    for e in ENGINES:
        assert figures(e.rows(ctx)) == figures(shipped(e.kind)), e.kind


def test_known_figures_of_the_sample(results):
    by = {r.kind: r.rows for r in results}
    frames = load_frames(SAMPLE)
    import polars as pl
    raw = frames["power-price"].filter((pl.col("business_date") == DAY.isoformat()) & (pl.col("HUB_ID") == "EHUB-ERCOT-HB-NORTH") & (pl.col("PRICE_TYPE") == "DAY_AHEAD"))["PRICE"]
    row = next(x for x in by["price-profile"] if x["HUB_ID"] == "EHUB-ERCOT-HB-NORTH" and x["PRICE_TYPE"] == "DAY_AHEAD")
    assert row["AVG_PRICE"] == pytest.approx(raw.mean(), abs=1e-6) and row["MAX_PRICE"] == raw.max()
    for area in {r["AREA_ID"] for r in by["mix-share"]}:
        assert sum(r["SHARE_PCT"] for r in by["mix-share"] if r["AREA_ID"] == area) == pytest.approx(100, abs=1e-3)
    assert {r["POSITION"] for r in by["storage-band"]} == {"NO_BAND"} and all(r["AGENCY_POSITION"] in ("ABOVE", "WITHIN", "BELOW") for r in by["storage-band"])
