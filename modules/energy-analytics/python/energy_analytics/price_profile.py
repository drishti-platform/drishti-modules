# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""price-profile: per hub, day and price type, the average, peak, off-peak, minimum and maximum price and the hours above a threshold.
Polars does the group-by."""
from __future__ import annotations

from datetime import date

import polars as pl

from .base import Context, Params, code, describe, finish

KIND, ID_FIELD, KEY = "price-profile", "PROFILE_ID", ["HUB_ID", "DELIVERY_DATE", "PRICE_TYPE"]
TABLES = ["power-price", "energy-hub"]


def method(p: Params) -> str:
    return (f"polars group-by of the day's hourly prices per hub and price type: AVG_PRICE the mean of all hours; PEAK_PRICE the mean of hours ending "
            f"{p.peak_from} to {p.peak_to} on Monday to Friday (no holiday calendar); OFFPEAK_PRICE the mean of the other hours; MIN_PRICE, MAX_PRICE; "
            f"HOURS_ABOVE counts hours with price above THRESHOLD ({p.threshold:g}, in the hub's own price unit)")


def compute(prices: pl.DataFrame, hubs: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    day = prices.filter(pl.col("DELIVERY_DATE") == as_of) if prices.height else prices
    inputs = "; ".join([describe("energy.power-price", day, "all price types"), describe("energy.energy-hub", hubs, "", "business_date") if hubs.height else "energy.energy-hub (not found: no price unit)"])
    if day.height == 0:
        return []
    peak = (pl.col("HOUR_ENDING").is_between(p.peak_from, p.peak_to)) & (pl.col("DELIVERY_DATE").dt.weekday() <= 5)
    g = (day.group_by(["HUB_ID", "DELIVERY_DATE", "PRICE_TYPE"])
         .agg(pl.len().alias("HOURS"), pl.col("PRICE").mean().alias("AVG_PRICE"), pl.col("PRICE").filter(peak).mean().alias("PEAK_PRICE"),
              pl.col("PRICE").filter(~peak).mean().alias("OFFPEAK_PRICE"), pl.col("PRICE").min().alias("MIN_PRICE"), pl.col("PRICE").max().alias("MAX_PRICE"),
              (pl.col("PRICE") > p.threshold).sum().alias("HOURS_ABOVE")))
    if hubs.height and "PRICE_UNIT" in hubs.columns:
        g = g.join(hubs.select("HUB_ID", "PRICE_UNIT"), on="HUB_ID", how="left")
    rows = []
    for r in g.iter_rows(named=True):
        r["PROFILE_ID"] = f"PPF-{code(r['HUB_ID'])}-{r['DELIVERY_DATE']:%Y%m%d}-{r['PRICE_TYPE']}"
        r["THRESHOLD"] = p.threshold
        r.setdefault("PRICE_UNIT", None)
        rows.append(r)
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("power-price", 0), ctx.hubs(), ctx.as_of, ctx.p)
