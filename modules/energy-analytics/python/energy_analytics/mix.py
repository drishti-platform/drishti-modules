# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""mix-share: per operator area and day, each fuel's share of the generation and the low-carbon share of the area. Polars does it all."""
from __future__ import annotations

from datetime import date

import polars as pl

from .base import Context, Params, describe, finish

KIND, ID_FIELD, KEY = "mix-share", "MIX_ID", ["AREA_ID", "DELIVERY_DATE", "FUEL"]
TABLES = ["generation-mix", "energy-hub"]


def method(p: Params) -> str:
    return (f"polars: GENERATION_MWH is the sum of the hourly MW of the fuel over the day (one hour per row); SHARE_PCT = 100 x fuel / all fuels of the area "
            f"(net generation: a negative storage charge lowers the total); AREA_LOW_CARBON_SHARE_PCT is the same share for the fuels {', '.join(p.low_carbon)} "
            f"(IS_LOW_CARBON marks them; biomass, storage and other are not counted); HUB_IDS lists the energy-hub rows of the area")


def compute(mix: pl.DataFrame, hubs: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    day = mix.filter(pl.col("DELIVERY_DATE") == as_of) if mix.height else mix
    inputs = "; ".join([describe("energy.generation-mix", day), describe("energy.energy-hub", hubs, "", "business_date") if hubs.height else "energy.energy-hub (not found: HUB_IDS empty)"])
    if day.height == 0:
        return []
    g = day.group_by(["AREA_ID", "DELIVERY_DATE", "FUEL"]).agg(pl.col("GENERATION_MW").sum().alias("GENERATION_MWH"), pl.col("HOUR_ENDING").n_unique().alias("HOURS"))
    g = g.with_columns(pl.col("FUEL").is_in(list(p.low_carbon)).alias("IS_LOW_CARBON"))
    g = g.with_columns((pl.col("GENERATION_MWH").sum().over("AREA_ID")).alias("_total"),
                       (pl.col("GENERATION_MWH") * pl.col("IS_LOW_CARBON")).sum().over("AREA_ID").alias("_low"))
    g = g.with_columns((100 * pl.col("GENERATION_MWH") / pl.col("_total")).alias("SHARE_PCT"), (100 * pl.col("_low") / pl.col("_total")).alias("AREA_LOW_CARBON_SHARE_PCT"),
                       pl.col("_total").alias("AREA_TOTAL_MWH")).drop("_total", "_low")
    ids = {}
    if hubs.height and "AREA_ID" in hubs.columns:
        for area, d in hubs.group_by("AREA_ID"):
            ids[area[0]] = ",".join(sorted(d["HUB_ID"].to_list()))
    rows = []
    for r in g.iter_rows(named=True):
        r["MIX_ID"] = f"MXS-{r['AREA_ID']}-{r['DELIVERY_DATE']:%Y%m%d}-{r['FUEL']}"
        r["HUB_IDS"] = ids.get(r["AREA_ID"], "")
        rows.append(r)
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, KEY)


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("generation-mix", 0), ctx.hubs(), ctx.as_of, ctx.p)
