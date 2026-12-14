# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
import json
import os
import shutil
import sys
from datetime import date
from pathlib import Path

import pytest

try:
    import polars as pl
except ImportError:                                       # the node's Python lacks it: each test file skips itself with the reason (importorskip)
    pl = None

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))      # the package, without installing it


def pytest_configure(config):
    """Test folders live under the scratch root, never in /tmp, and are removed when the session ends."""
    if config.option.basetemp is None:
        config.option.basetemp = Path.home() / "drishti-bench-scratch" / "modules-lane" / f"pytest-tmp-{os.getpid()}"


def pytest_sessionfinish(session, exitstatus):
    base = session.config.option.basetemp
    if base is not None and Path(base).name.startswith("pytest-tmp-"):
        shutil.rmtree(base, ignore_errors=True)


def frames_of(**tables: list[dict]) -> dict:
    """The frames the kernel hands an engine: kind (underscores for hyphens in the keyword) to a frame of the rows with their fields as columns."""
    return {k.replace("_", "-"): pl.DataFrame(rows) for k, rows in tables.items()}


def price_rows(hub: str, day: str, prices: list[float], ptype: str = "DAY_AHEAD") -> list[dict]:
    return [{"PRICE_ID": f"PWR-{hub}-{day}-{i + 1:02d}", "HUB_ID": f"EHUB-{hub}", "DELIVERY_DATE": day, "HOUR_ENDING": i + 1, "PRICE_TYPE": ptype, "PRICE": v,
             "business_date": day} for i, v in enumerate(prices)]


def hub_row(hub: str, area: str, day: str = "2026-12-01", unit: str = "$/MWh") -> dict:
    return {"HUB_ID": f"EHUB-{hub}", "AREA_ID": area, "PRICE_UNIT": unit, "business_date": day}


@pytest.fixture
def frame():
    """A polars frame of price rows with dates as dates (what the readers hand to the analytics)."""
    def make(rows):
        return pl.DataFrame(rows).with_columns(pl.col("DELIVERY_DATE").str.to_date("%Y-%m-%d"))
    return make
