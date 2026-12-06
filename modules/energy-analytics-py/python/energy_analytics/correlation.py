# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""hub-correlation: the pairwise Pearson correlation of the hubs' daily average prices over a window, as long-form rows (every ordered pair).
Polars makes the daily averages, pandas lays them side by side, numpy counts the common days."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import polars as pl

from .base import Context, Params, code, describe, finish
from .volatility import daily_average

KIND, ID_FIELD, KEY = "hub-correlation", "CORR_ID", ["HUB_A", "HUB_B", "PRICE_TYPE"]
TABLES = ["power-price"]


def method(p: Params) -> str:
    return (f"daily average of the hourly {p.price_type} prices per hub (polars); the days side by side, one column per hub (pandas); CORRELATION is the "
            f"Pearson coefficient of the daily averages (levels, not changes) over the days both hubs have in the last {p.corr_window} days; "
            f"OBSERVATIONS counts those days (numpy); no value below {p.corr_min_obs} common days")


def compute(prices: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    import pandas as pd
    lo = as_of - timedelta(days=p.corr_window - 1)
    win = prices.filter((pl.col("PRICE_TYPE") == p.price_type) & pl.col("DELIVERY_DATE").is_between(lo, as_of)) if prices.height else prices
    inputs = describe("energy.power-price", win, p.price_type)
    if win.height == 0:
        return []
    wide = daily_average(win, p.price_type).to_pandas().pivot(index="DELIVERY_DATE", columns="HUB_ID", values="AVG").sort_index()
    corr = wide.corr(method="pearson", min_periods=p.corr_min_obs)
    have = wide.notna().to_numpy(dtype=float)
    common = have.T @ have                          # common days of each pair
    hubs = list(wide.columns)
    rows = []
    for i, a in enumerate(hubs):
        for j, b in enumerate(hubs):
            c = corr.iloc[i, j]
            if np.isnan(c):
                continue
            rows.append({"CORR_ID": f"HCR-{code(a)}-{code(b)}-{as_of:%Y%m%d}", "HUB_A": a, "HUB_B": b, "PRICE_TYPE": p.price_type, "WINDOW_DAYS": p.corr_window,
                         "WINDOW_FROM": wide.index.min().date(), "WINDOW_TO": wide.index.max().date(), "OBSERVATIONS": int(common[i, j]), "CORRELATION": float(c)})
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("power-price", ctx.p.corr_window), ctx.as_of, ctx.p)
