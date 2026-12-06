# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""What every analytic shares: the parameters, the row envelope (METHOD, INPUTS, business_date, source) and the frames of the
energy_markets tables the kernel hands the engine (read as the caller, row rules applied). The module opens no lake and writes no file:
the engine returns its rows and the kernel writes the produced kinds.

Which library does what, in this package: polars for group-bys and joins, numpy for the maths, pandas for calendar work
(resampling and week alignment) and scipy for statistics. Nothing here prices, forecasts or learns: every figure is a
statistic of supplied data, and every row says which statistic (METHOD) and which data (INPUTS)."""
from __future__ import annotations

import io
from dataclasses import dataclass, field
from datetime import date, timedelta

import polars as pl

from .version import SOURCE, VERSION  # noqa: E402,F401  (the module's version lives apart: check must run without polars)
IN_DOMAIN = "energy"               # the domain folder of the energy_markets module
OUT_DOMAIN = "energy_analytics_py"    # this module's own domain folder: the only tables it writes
LOW_CARBON = ("nuclear", "hydro", "wind", "solar")


class MissingInput(Exception):
    """A table the analytic needs was not handed to the engine (the message says which)."""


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


# ---------------------------------------------------------------- the frames of the energy_markets tables

def flat(df: pl.DataFrame) -> pl.DataFrame:
    """A frame as the analytics read it: the loader's ``doc`` column (the JSON text of the row) decoded to its fields, or the frame itself when
    the kernel already handed the fields as columns."""
    if "doc" not in df.columns:
        return df
    if df.height == 0:
        return pl.DataFrame()
    return pl.read_ndjson(io.BytesIO("\n".join(df["doc"].to_list()).encode("utf-8")), infer_schema_length=None)


def window(df: pl.DataFrame, start: date | None, end: date | None) -> pl.DataFrame:
    """The rows whose ``business_date`` lies between start and end (both inclusive); a frame without that column is returned as it is."""
    if df.height == 0 or "business_date" not in df.columns or (start is None and end is None):
        return df
    col = pl.col("business_date")
    if df.schema["business_date"] == pl.String:
        col = col.str.to_date("%Y-%m-%d")
    elif df.schema["business_date"] != pl.Date:
        col = col.cast(pl.Date)
    if start is not None:
        df = df.filter(col >= start)
    if end is not None:
        df = df.filter(col <= end)
    return df


def dated(df: pl.DataFrame, *cols: str) -> pl.DataFrame:
    """Text dates to dates."""
    return df.with_columns([pl.col(c).str.to_date("%Y-%m-%d") for c in cols if c in df.columns and df.schema[c] == pl.String])


@dataclass
class Context:
    """One run: the frames handed in (table kind to frame), the day and the parameters, with each table prepared once."""
    frames: dict
    as_of: date
    p: Params = field(default_factory=Params)
    _cache: dict = field(default_factory=dict)

    def _read(self, kind: str, start: date | None, end: date | None) -> pl.DataFrame:
        if kind not in self.frames:
            raise MissingInput(f"{IN_DOMAIN}.{kind}: the request has no input '{kind}' (load the energy_markets data first)")
        return window(flat(self.frames[kind]), start, end)

    def table(self, kind: str, days_back: int | None = None) -> pl.DataFrame:
        """A table up to as_of; days_back limits it to that many calendar days before (None: all history)."""
        key = (kind, days_back)
        if key not in self._cache:
            start = None if days_back is None else self.as_of - timedelta(days=days_back)
            df = self._read(kind, start, self.as_of)
            self._cache[key] = dated(df, "DELIVERY_DATE", "REPORT_DATE") if df.height else df
        return self._cache[key]

    def hubs(self, required: bool = False) -> pl.DataFrame:
        """The energy-hub snapshot in force on the day: the latest one on or before it; when the hubs were first loaded after the day, the earliest
        snapshot there is (a hub reference is not a series; INPUTS shows the snapshot date used). A missing table is an empty frame (the unit or the
        hub list is then left out and INPUTS says so), or MissingInput when the analytic cannot run without it (required)."""
        if "hubs" not in self._cache:
            try:
                df = dated(self._read("energy-hub", None, None), "business_date")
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
