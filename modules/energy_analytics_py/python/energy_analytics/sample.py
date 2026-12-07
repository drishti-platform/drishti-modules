# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The energy_markets sample as frames, for the tests and tools/generate_data.py (build time): ``<testdata>/<kind>/<YYYY-MM-DD>.jsonl.gz`` files
read straight into polars frames (JSONL is the data standard). No lake is built and no loader is used."""
from __future__ import annotations

import re
from pathlib import Path

import polars as pl

KINDS = ("energy-hub", "power-price", "power-load", "generation-mix", "gas-price", "gas-storage", "outage")


def load_frames(testdata: str | Path, kinds=None) -> dict:
    """{kind: frame} of every file of <testdata>/<kind>/, each row with the ``business_date`` its file name carries (as the lake partition has it)."""
    out = {}
    for kind in KINDS:
        if kinds and kind not in kinds:
            continue
        parts = []
        for f in sorted((Path(testdata) / kind).glob("*.jsonl*")):
            day = re.search(r"(\d{4}-\d\d-\d\d)", f.name).group(1)
            df = pl.read_ndjson(f, infer_schema_length=None)
            if df.height:
                parts.append(df.with_columns(pl.lit(day).alias("business_date")))
        if parts:
            out[kind] = pl.concat(parts, how="diagonal_relaxed")
    return out
