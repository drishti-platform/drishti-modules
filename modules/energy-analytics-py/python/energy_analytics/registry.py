# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The seven outputs: kind, command word, id and key, in one place the command line, the loader and the tests read."""
from __future__ import annotations

from . import correlation, duration, loadfit, mix, price_profile, storage, volatility

ANALYTICS = {m.KIND: m for m in (price_profile, volatility, correlation, duration, mix, loadfit, storage)}
WORDS = {"price-profile": "PPROF", "price-volatility": "PVOL", "hub-correlation": "HCORR", "price-duration": "PDUR", "mix-share": "MIXSH",
         "load-price-fit": "LPFIT", "storage-band": "SBAND"}
# the energy-markets tables each output reads (also what `check` and `explain` print)
READS = {k: m.TABLES for k, m in ANALYTICS.items()}

# the columns promoted in the module's lake form (lakes/energy-analytics-py.yaml is generated from this and a test compares them)
IDS = {"price-profile": "PROFILE_ID", "price-volatility": "VOL_ID", "hub-correlation": "CORR_ID", "price-duration": "DUR_ID", "mix-share": "MIX_ID",
       "load-price-fit": "FIT_ID", "storage-band": "BAND_ID"}
PROMOTE = {
    "price-profile": ["HUB_ID", "DELIVERY_DATE", "PRICE_TYPE", "AVG_PRICE", "PEAK_PRICE", "OFFPEAK_PRICE", "HOURS_ABOVE"],
    "price-volatility": ["HUB_ID", "PRICE_TYPE", "OBSERVATIONS", "VOLATILITY"],
    "hub-correlation": ["HUB_A", "HUB_B", "PRICE_TYPE", "OBSERVATIONS", "CORRELATION"],
    "price-duration": ["HUB_ID", "MONTH", "PRICE_TYPE", "PERCENTILE", "PRICE"],
    "mix-share": ["AREA_ID", "DELIVERY_DATE", "FUEL", "SHARE_PCT", "AREA_LOW_CARBON_SHARE_PCT"],
    "load-price-fit": ["HUB_ID", "MONTH", "PRICE_TYPE", "SLOPE", "R_SQUARED"],
    "storage-band": ["REGION", "REPORT_DATE", "WORKING_GAS_BCF", "POSITION"],
}
