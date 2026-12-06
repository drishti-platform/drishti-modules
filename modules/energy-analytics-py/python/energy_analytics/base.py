# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""What every analytic shares: the parameters, the row envelope (METHOD, INPUTS, business_date, source), the readers of the
energy-markets tables and the writer of the JSONL results.

Which library does what, in this package: polars for group-bys and joins, numpy for the maths, pandas for calendar work
(resampling and week alignment) and scipy for statistics. Nothing here prices, forecasts or learns: every figure is a
statistic of supplied data, and every row says which statistic (METHOD) and which data (INPUTS)."""
from __future__ import annotations

import gzip
import io
import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

import polars as pl

VERSION = "0.1.0"
SOURCE = f"energy-analytics-py {VERSION}"
IN_DOMAIN = "energy"               # the domain folder of the energy-markets module
OUT_DOMAIN = "energy-analytics-py"    # this module's own domain folder: the only tables it writes
LOW_CARBON = ("nuclear", "hydro", "wind", "solar")


class MissingInput(Exception):
    """A table the analytic needs is not in the lake (the message says which, and where it looked)."""


@dataclass(frozen=True)
class Params:
    """Every constant of the maths, in one place; each appears in the METHOD of the rows it shapes."""
    price_type: str = "DAY_AHEAD"      # the price series used by volatility, correlation, duration and the load fit
    threshold: float = 100.0           # price-profile: hours above this, in the hub's own price unit
    peak_from: int = 7                 # on-peak: hours ending 7 to 22, Monday to Friday (no holiday calendar)
    peak_to: int = 22
    vol_window: int = 30               # calendar days of daily log changes
    vol_min_obs: int = 5               # fewer log changes: no row, never a guess
    annualisation: int = 365           # days per year: power trades every day
    corr_window: int = 30
    corr_min_obs: int = 5
    duration_step: int = 5             # percentile step, 0 to 100
    fit_min_obs: int = 24              # hours needed for a fit
    band_years: int = 5                # earlier years of the storage band
    low_carbon: tuple = LOW_CARBON


def finish(rows: list[dict], kind: str, id_field: str, as_of: date, method: str, inputs: str, key: list[str]) -> list[dict]:
    """Adds the envelope every row carries and returns the rows in key order."""
    for r in rows:
        r["METHOD"] = method
        r["INPUTS"] = inputs
        r["business_date"] = as_of.isoformat()
        r["source"] = SOURCE
    rows.sort(key=lambda r: tuple(str(r.get(k)) for k in key))
    return rows


def code(hub_or_area: str) -> str:
    return hub_or_area[5:] if hub_or_area.startswith("EHUB-") else hub_or_area


def describe(table: str, df: pl.DataFrame, what: str = "", dates: str = "DELIVERY_DATE") -> str:
    """One INPUTS item: the table, a note, the dates it covered and its row count."""
    if df.height == 0:
        return f"{table} {what} (no rows)".replace("  ", " ")
    lo, hi = df[dates].min(), df[dates].max()
    span = f"{lo}" if lo == hi else f"{lo}..{hi}"
    return f"{table}{' ' + what if what else ''} {span} ({df.height} rows)"


# ---------------------------------------------------------------- reading the energy-markets tables

def table_path(lake: str | Path, domain: str, kind: str) -> Path:
    return Path(lake) / domain / kind


def read_table(lake: str | Path, kind: str, start: date | None = None, end: date | None = None, domain: str = IN_DOMAIN) -> pl.DataFrame:
    """A Delta table of the lake as a flat frame: the loader's ``doc`` column decoded to its fields, with the partition ``business_date``
    between start and end (partition pruning). Raises MissingInput, with the path, when the table is not there."""
    path = table_path(lake, domain, kind)
    if not (path / "_delta_log").is_dir():
        raise MissingInput(f"{domain}.{kind}: no Delta table at {path} (load the energy-markets data first)")
    lf = pl.scan_delta(str(path))
    if start is not None:
        lf = lf.filter(pl.col("business_date") >= start)
    if end is not None:
        lf = lf.filter(pl.col("business_date") <= end)
    df = lf.select("doc").collect()
    if df.height == 0:
        return pl.DataFrame()
    return pl.read_ndjson(io.BytesIO("\n".join(df["doc"].to_list()).encode("utf-8")), infer_schema_length=None)


def dated(df: pl.DataFrame, *cols: str) -> pl.DataFrame:
    """Text dates to dates."""
    return df.with_columns([pl.col(c).str.to_date("%Y-%m-%d") for c in cols if c in df.columns and df.schema[c] == pl.String])


@dataclass
class Context:
    """One run: the lake, the day and the parameters, with each table read once."""
    lake: Path
    as_of: date
    p: Params = field(default_factory=Params)
    _cache: dict = field(default_factory=dict)

    def table(self, kind: str, days_back: int | None = None) -> pl.DataFrame:
        """A table up to as_of; days_back limits it to that many calendar days before (None: all history)."""
        key = (kind, days_back)
        if key not in self._cache:
            start = None if days_back is None else self.as_of - timedelta(days=days_back)
            df = read_table(self.lake, kind, start, self.as_of)
            self._cache[key] = dated(df, "DELIVERY_DATE", "REPORT_DATE") if df.height else df
        return self._cache[key]

    def hubs(self, required: bool = False) -> pl.DataFrame:
        """The energy-hub snapshot in force on the day: the latest one on or before it; when the hubs were first loaded after the day, the earliest
        snapshot there is (a hub reference is not a series; INPUTS shows the snapshot date used). A missing table is an empty frame (the unit or the
        hub list is then left out and INPUTS says so), or MissingInput when the analytic cannot run without it (required)."""
        if "hubs" not in self._cache:
            try:
                df = dated(read_table(self.lake, "energy-hub"), "business_date")
            except MissingInput:
                if required:
                    raise
                df = pl.DataFrame()
            if df.height:
                before = df.filter(pl.col("business_date") <= self.as_of) if "business_date" in df.columns else df
                df = before if before.height else df.filter(pl.col("business_date") == df["business_date"].min())
                df = df.sort("business_date").unique("HUB_ID", keep="last")
            self._cache["hubs"] = df
        return self._cache["hubs"]


# ---------------------------------------------------------------- writing the JSONL

def jsonl_path(out: str | Path, kind: str, as_of: date) -> Path:
    return Path(out) / kind / f"{kind}.{as_of.isoformat()}.jsonl.gz"


def _clean(v):
    if isinstance(v, float):
        return None if v != v or v in (float("inf"), float("-inf")) else round(v, 6)
    if isinstance(v, date):
        return v.isoformat()
    return v


def write_jsonl(out: str | Path, kind: str, as_of: date, rows: list[dict]) -> Path:
    """<out>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz: one JSON object a line, UTF-8, the JSONL-only rule."""
    path = jsonl_path(out, kind, as_of)
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as g:         # mtime 0: the same rows give the same bytes
        for r in rows:
            g.write((json.dumps({k: _clean(v) for k, v in r.items()}, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
    return path


def read_jsonl(path: str | Path) -> list[dict]:
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]
