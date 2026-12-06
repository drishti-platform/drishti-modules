# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""storage-band: the latest weekly gas storage of each region against the min/max/average of earlier years for the same week. Pandas aligns
the weeks; the agency's own five-year band is shown beside it, never recomputed into it."""
from __future__ import annotations

from datetime import date, timedelta

import polars as pl

from .base import Context, Params, describe, finish

KIND, ID_FIELD, KEY = "storage-band", "BAND_ID", ["REGION", "REPORT_DATE"]
TABLES = ["gas-storage"]


def method(p: Params) -> str:
    return (f"the latest weekly report of each region within 7 days up to the day (polars); pandas puts every report on its ISO week of the year; BAND_MIN, "
            f"BAND_MAX and BAND_AVG are the minimum, maximum and mean of WORKING_GAS_BCF in the same ISO week of up to {p.band_years} earlier years held in the "
            f"lake (BAND_YEARS says how many were there; NO_BAND when none); POSITION is ABOVE, WITHIN or BELOW that band; the AGENCY_ columns are the agency's own "
            f"five-year figures as published, with AGENCY_POSITION against them")


def position(v: float, lo, hi) -> str:
    if lo is None or hi is None:
        return "NO_BAND"
    return "ABOVE" if v > hi else "BELOW" if v < lo else "WITHIN"


def compute(storage: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    import pandas as pd
    if storage.height == 0:
        return finish([], KIND, ID_FIELD, as_of, method(p), "energy.gas-storage (no rows)", KEY)
    hist = storage.to_pandas()
    hist["REPORT_DATE"] = pd.to_datetime(hist["REPORT_DATE"])
    iso = hist["REPORT_DATE"].dt.isocalendar()
    hist["WEEK"], hist["YEAR"] = iso["week"].astype(int), iso["year"].astype(int)
    cur = hist[hist["REPORT_DATE"] >= pd.Timestamp(as_of - timedelta(days=6))].sort_values("REPORT_DATE").groupby("REGION").tail(1)
    inputs = describe("energy.gas-storage", storage, "history up to the day", "REPORT_DATE")
    rows = []
    for _, c in cur.iterrows():
        prev = hist[(hist["REGION"] == c["REGION"]) & (hist["WEEK"] == c["WEEK"]) & (hist["YEAR"] < c["YEAR"]) & (hist["YEAR"] >= c["YEAR"] - p.band_years)]
        n = int(prev["YEAR"].nunique())
        lo, hi, avg = (float(prev["WORKING_GAS_BCF"].min()), float(prev["WORKING_GAS_BCF"].max()), float(prev["WORKING_GAS_BCF"].mean())) if n else (None, None, None)
        v = float(c["WORKING_GAS_BCF"])
        a_lo = None if pd.isna(c.get("FIVE_YEAR_MIN_BCF")) else float(c["FIVE_YEAR_MIN_BCF"])
        a_hi = None if pd.isna(c.get("FIVE_YEAR_MAX_BCF")) else float(c["FIVE_YEAR_MAX_BCF"])
        a_avg = None if pd.isna(c.get("FIVE_YEAR_AVG_BCF")) else float(c["FIVE_YEAR_AVG_BCF"])
        d = c["REPORT_DATE"].date()
        rows.append({"BAND_ID": f"SBD-{c['REGION']}-{d:%Y%m%d}", "REGION": c["REGION"], "REPORT_DATE": d, "ISO_WEEK": int(c["WEEK"]), "WORKING_GAS_BCF": v,
                     "BAND_YEARS": n, "BAND_MIN_BCF": lo, "BAND_MAX_BCF": hi, "BAND_AVG_BCF": avg, "VS_BAND_AVG_BCF": None if avg is None else v - avg,
                     "VS_BAND_AVG_PCT": None if not avg else 100 * (v - avg) / avg, "POSITION": position(v, lo, hi),
                     "AGENCY_MIN_BCF": a_lo, "AGENCY_MAX_BCF": a_hi, "AGENCY_AVG_BCF": a_avg, "AGENCY_POSITION": position(v, a_lo, a_hi)})
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("gas-storage"), ctx.as_of, ctx.p)
