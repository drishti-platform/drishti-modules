# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""price-volatility: per hub, the rolling volatility of daily log changes of the daily average price, annualised. Polars makes the daily
average, pandas lays the days on a calendar, numpy does the maths."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import polars as pl

from .base import Context, Params, code, describe, finish

KIND, ID_FIELD, KEY = "price-volatility", "VOL_ID", ["HUB_ID", "PRICE_TYPE"]
TABLES = ["power-price"]


def method(p: Params) -> str:
    return (f"daily average of the hourly {p.price_type} prices (polars); on a calendar of days (pandas) the log change ln(P[t]/P[t-1]) between "
            f"consecutive calendar days, only where both averages are above zero; VOLATILITY is the sample standard deviation (ddof 1) of the changes in the "
            f"last {p.vol_window} days, times sqrt({p.annualisation}) (numpy); no row below {p.vol_min_obs} changes")


def daily_average(prices: pl.DataFrame, price_type: str) -> pl.DataFrame:
    return (prices.filter(pl.col("PRICE_TYPE") == price_type).group_by(["HUB_ID", "DELIVERY_DATE"]).agg(pl.col("PRICE").mean().alias("AVG"))
            .sort(["HUB_ID", "DELIVERY_DATE"]))


def log_changes(days: list[date], avg: list[float]) -> np.ndarray:
    """Log changes between consecutive calendar days, from positive averages only. The calendar is a pandas daily index; gaps stay NaN."""
    s = pd.Series(avg, index=pd.DatetimeIndex(days)).asfreq("D")
    v = s.to_numpy(dtype=float)
    a, b = v[:-1], v[1:]
    ok = (a > 0) & (b > 0)                      # NaN compares false
    return np.log(b[ok] / a[ok])


def compute(prices: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    lo = as_of - timedelta(days=p.vol_window - 1)
    win = prices.filter((pl.col("PRICE_TYPE") == p.price_type) & pl.col("DELIVERY_DATE").is_between(lo, as_of)) if prices.height else prices
    inputs = describe("energy.power-price", win, p.price_type)
    if win.height == 0:
        return []
    rows = []
    for hub, d in daily_average(win, p.price_type).group_by("HUB_ID", maintain_order=True):
        ch = log_changes(d["DELIVERY_DATE"].to_list(), d["AVG"].to_list())
        if ch.size < p.vol_min_obs:
            continue
        sd = float(np.std(ch, ddof=1))
        rows.append({"VOL_ID": f"PVL-{code(hub[0])}-{as_of:%Y%m%d}-{p.price_type}", "HUB_ID": hub[0], "PRICE_TYPE": p.price_type,
                     "WINDOW_DAYS": p.vol_window, "WINDOW_FROM": d["DELIVERY_DATE"].min(), "WINDOW_TO": d["DELIVERY_DATE"].max(), "OBSERVATIONS": int(ch.size),
                     "DAILY_VOLATILITY": sd, "VOLATILITY": sd * float(np.sqrt(p.annualisation)), "ANNUALISATION_DAYS": p.annualisation,
                     "MEAN_LOG_CHANGE": float(np.mean(ch))})
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("power-price", ctx.p.vol_window), ctx.as_of, ctx.p)
