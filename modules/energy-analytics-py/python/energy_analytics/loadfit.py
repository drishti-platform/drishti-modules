# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""load-price-fit: per hub and month, the straight-line fit of the hourly price on the hourly load of the hub's area. Polars joins, scipy fits."""
from __future__ import annotations

from datetime import date

import polars as pl
from scipy import stats

from .base import Context, Params, code, describe, finish

KIND, ID_FIELD, KEY = "load-price-fit", "FIT_ID", ["HUB_ID", "MONTH", "PRICE_TYPE"]
TABLES = ["power-price", "power-load", "energy-hub"]


def method(p: Params) -> str:
    return (f"polars join of the hourly {p.price_type} price of a hub to the actual LOAD_MW of the hub's area (the energy-hub AREA_ID) on delivery date and hour "
            f"ending, for the month up to the day; scipy.stats.linregress of price on load: SLOPE is the price change per MW, R_SQUARED the squared "
            f"correlation, P_VALUE of the slope; hours without a load are left out; no row below {p.fit_min_obs} hours. A fit is a description, not a cause")


def compute(prices: pl.DataFrame, loads: pl.DataFrame, hubs: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    first = as_of.replace(day=1)
    if prices.height == 0 or loads.height == 0 or hubs.height == 0:
        miss = [n for n, d in (("energy.power-price", prices), ("energy.power-load", loads), ("energy.energy-hub", hubs)) if d.height == 0]
        return finish([], KIND, ID_FIELD, as_of, method(p), f"no rows in {', '.join(miss)}", KEY)
    pr = prices.filter((pl.col("PRICE_TYPE") == p.price_type) & pl.col("DELIVERY_DATE").is_between(first, as_of))
    ld = loads.filter(pl.col("DELIVERY_DATE").is_between(first, as_of) & pl.col("LOAD_MW").is_not_null()).select("AREA_ID", "DELIVERY_DATE", "HOUR_ENDING", "LOAD_MW")
    j = (pr.join(hubs.select("HUB_ID", "AREA_ID"), on="HUB_ID", how="inner").join(ld, on=["AREA_ID", "DELIVERY_DATE", "HOUR_ENDING"], how="inner"))
    inputs = "; ".join([describe("energy.power-price", pr, p.price_type), describe("energy.power-load", ld), "energy.energy-hub (area of each hub)",
                        f"{j.height} joined hours"])
    month = as_of.strftime("%Y-%m")
    rows = []
    for hub, d in j.group_by("HUB_ID", maintain_order=True):
        if d.height < p.fit_min_obs or d["LOAD_MW"].n_unique() < 2:
            continue
        r = stats.linregress(d["LOAD_MW"].to_numpy(), d["PRICE"].to_numpy())
        rows.append({"FIT_ID": f"LPF-{code(hub[0])}-{month.replace('-', '')}-{p.price_type}", "HUB_ID": hub[0], "AREA_ID": d["AREA_ID"][0], "MONTH": month,
                     "PRICE_TYPE": p.price_type, "OBSERVATIONS": d.height, "SLOPE": float(r.slope), "INTERCEPT": float(r.intercept), "R_SQUARED": float(r.rvalue ** 2),
                     "P_VALUE": float(r.pvalue), "SLOPE_STDERR": float(r.stderr)})
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    d = ctx.as_of.day
    return compute(ctx.table("power-price", d), ctx.table("power-load", d), ctx.hubs(required=True), ctx.as_of, ctx.p)
