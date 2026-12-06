# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""price-duration: per hub and month, the price duration curve: the price at percentiles 0 to 100 in steps of 5, and the share of hours
the price is at or above that level. Polars selects, numpy does the percentiles."""
from __future__ import annotations

from datetime import date

import numpy as np
import polars as pl

from .base import Context, Params, code, describe, finish

KIND, ID_FIELD, KEY = "price-duration", "DUR_ID", ["HUB_ID", "MONTH", "PRICE_TYPE", "PERCENTILE"]
TABLES = ["power-price"]


def method(p: Params) -> str:
    return (f"the hourly {p.price_type} prices of the month up to the day (polars); PRICE is numpy.percentile (linear interpolation) at PERCENTILE "
            f"0 to 100 in steps of {p.duration_step}; EXCEEDED_PCT = 100 - PERCENTILE, the share of hours with a price at or above that level")


def compute(prices: pl.DataFrame, as_of: date, p: Params) -> list[dict]:
    first = as_of.replace(day=1)
    win = prices.filter((pl.col("PRICE_TYPE") == p.price_type) & pl.col("DELIVERY_DATE").is_between(first, as_of)) if prices.height else prices
    inputs = describe("energy.power-price", win, p.price_type)
    if win.height == 0:
        return []
    month = as_of.strftime("%Y-%m")
    qs = np.arange(0, 101, p.duration_step)
    rows = []
    for hub, d in win.group_by("HUB_ID", maintain_order=True):
        vals = np.percentile(d["PRICE"].to_numpy(), qs)
        for q, v in zip(qs, vals):
            rows.append({"DUR_ID": f"PDC-{code(hub[0])}-{month.replace('-', '')}-{int(q):03d}", "HUB_ID": hub[0], "MONTH": month, "PRICE_TYPE": p.price_type,
                         "PERCENTILE": int(q), "EXCEEDED_PCT": float(100 - q), "PRICE": float(v), "HOURS": d.height})
    rows.sort(key=lambda r: (r["HUB_ID"], r["PERCENTILE"]))
    return finish(rows, KIND, ID_FIELD, as_of, method(p), inputs, ["HUB_ID", "MONTH", "PRICE_TYPE", "DUR_ID"])


def build(ctx: Context) -> list[dict]:
    return compute(ctx.table("power-price", ctx.as_of.day), ctx.as_of, ctx.p)
