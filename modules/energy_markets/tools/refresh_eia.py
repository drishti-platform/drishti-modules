# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of the US Energy Information Administration Open Data (API v2; US government work, public domain): writes
``power-load``, ``generation-mix``, ``gas-price`` (Henry Hub spot) and ``gas-storage`` as JSONL.gz into the test-data layout. EIA publishes no
nodal power prices, so ``power-price`` is not written here. The key is read from ``$EIA_API_KEY`` and never written anywhere. Needs the network;
not run by the build or the tests; UNTESTED against the live API.

    python refresh_eia.py [--out <folder>] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--kinds power-load,generation-mix,gas-price,gas-storage]

Rows carry what EIA publishes: the five-year band of gas storage is not in this API's series, so it stays empty rather than being computed.
"""
from __future__ import annotations

import argparse
import sys as _sys
from datetime import timedelta
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/energy_common.py)
import energy_common as ec

API = "https://api.eia.gov/v2/"
SOURCE = "eia"
# EIA respondent -> (area id of the module's energy-hub rows, hub id, IANA time zone)
AREAS = {"ERCO": ("ERCOT", "EHUB-ERCOT-HB-NORTH", "America/Chicago"), "CISO": ("CAISO", "EHUB-CAISO-NP15", "America/Los_Angeles"),
         "PJM": ("PJM", "EHUB-PJM-WEST", "America/New_York"), "NYIS": ("NYISO", "EHUB-NYISO-ZONE-J", "America/New_York")}
# EIA fuel type -> (normalised fuel, the source's own label)
FUELS = {"NG": ("gas", "Natural Gas"), "COL": ("coal", "Coal"), "NUC": ("nuclear", "Nuclear"), "OIL": ("oil", "Petroleum"), "SUN": ("solar", "Solar"),
         "WAT": ("hydro", "Hydro"), "WND": ("wind", "Wind"), "BAT": ("storage", "Battery storage"), "PS": ("storage", "Pumped storage"),
         "GEO": ("other", "Geothermal"), "OTH": ("other", "Other")}
STORAGE = {"R48": "Lower48", "R31": "East", "R32": "Midwest", "R33": "SouthCentral", "R34": "Mountain", "R35": "Pacific"}


def pages(route: str, params: dict, key: str):
    """Every row of one EIA route (5,000 rows a page)."""
    offset = 0
    while True:
        body = ec.http_json(API + route + "/data/", {**params, "api_key": key, "offset": offset, "length": 5000})["response"]
        yield from body["data"]
        offset += 5000
        if offset >= int(body.get("total", 0)):
            return


def hourly(route: str, start, end, key: str, extra: dict):
    return pages(route, {"frequency": "hourly", "data[0]": "value", "start": f"{start}T00", "end": f"{end}T23",
                         "facets[respondent][]": list(AREAS), "sort[0][column]": "period", "sort[0][direction]": "asc", **extra}, key)


def power_load(start, end, key):
    by: dict[tuple, dict] = {}
    for r in hourly("electricity/rto/region-data", start, end, key, {"facets[type][]": ["D", "DF"]}):
        area, hub, tz = AREAS[r["respondent"]]
        t = ec.parse_utc(r["period"])
        day, he = ec.delivery(t, tz)
        row = by.setdefault((area, day, he), {"LOAD_ID": f"LOAD-{area}-{ec.key_date(day)}-{he:02d}", "AREA_ID": area, "HUB_ID": hub, "DELIVERY_DATE": day,
                                              "HOUR_ENDING": he, "TS_UTC": ec.utc(t), "LOAD_MW": None, "FORECAST_MW": None, "FORECAST_AS_OF": None})
        if r["value"] is not None:
            row["LOAD_MW" if r["type"] == "D" else "FORECAST_MW"] = float(r["value"])
    return list(by.values())


def generation_mix(start, end, key):
    rows = []
    for r in hourly("electricity/rto/fuel-type-data", start, end, key, {}):
        area, _, tz = AREAS[r["respondent"]]
        fuel, label = FUELS.get(r["fueltype"], ("other", r.get("type-name") or r["fueltype"]))
        t = ec.parse_utc(r["period"])
        day, he = ec.delivery(t, tz)
        if r["value"] is not None:
            rows.append({"GEN_ID": f"GEN-{area}-{ec.key_date(day)}-{he:02d}-{fuel}", "AREA_ID": area, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                         "TS_UTC": ec.utc(t), "FUEL": fuel, "SOURCE_FUEL": label, "GENERATION_MW": float(r["value"])})
    return rows


def gas_price(start, end, key):
    rows = []
    for r in pages("natural-gas/pri/spt", {"frequency": "daily", "data[0]": "value", "facets[series][]": "RNGWHHD", "start": str(start), "end": str(end),
                                           "sort[0][column]": "period", "sort[0][direction]": "asc"}, key):
        if r["value"] is not None:
            rows.append({"GASP_ID": f"GAS-EIA-HENRY-HUB-{ec.key_date(r['period'])}", "HUB_ID": "EHUB-EIA-HENRY-HUB", "DELIVERY_DATE": r["period"],
                         "PRICE": float(r["value"]), "PRICE_TYPE": "SPOT"})
    return rows


def gas_storage(start, end, key):
    series = [f"NW2_EPG0_SWO_{c}_BCF" for c in STORAGE]
    rows, prev = [], {}
    # one week earlier than the window so that the first week's change can be taken from the published levels
    for r in pages("natural-gas/stor/wkly", {"frequency": "weekly", "data[0]": "value", "facets[series][]": series, "start": str(start - timedelta(days=7)),
                                             "end": str(end), "sort[0][column]": "period", "sort[0][direction]": "asc"}, key):
        region = STORAGE[r["series"].split("_")[3]]
        level = None if r["value"] is None else float(r["value"])
        change = None if level is None or prev.get(region) is None else level - prev[region]
        prev[region] = level
        if level is not None and r["period"] >= str(start):
            rows.append({"GST_ID": f"GST-{region}-{ec.key_date(r['period'])}", "REGION": region, "REPORT_DATE": r["period"], "WORKING_GAS_BCF": level,
                         "NET_CHANGE_BCF": change, "FIVE_YEAR_AVG_BCF": None, "FIVE_YEAR_MIN_BCF": None, "FIVE_YEAR_MAX_BCF": None})
    return rows


KINDS = {"power-load": power_load, "generation-mix": generation_mix, "gas-price": gas_price, "gas-storage": gas_storage}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="the test-data folder (default $DRISHTI_ENERGY_OUT, then the module's data/testdata)")
    ap.add_argument("--start", help="first date, YYYY-MM-DD (default: three days before --end)")
    ap.add_argument("--end", help="last date, YYYY-MM-DD (default: today)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all four)")
    a = ap.parse_args()
    start, end = ec.window(a.start, a.end)
    key = ec.need_key("EIA_API_KEY")
    root = ec.out_root(a.out)
    for kind in a.kinds.split(","):
        ec.write_jsonl(root, kind, KINDS[kind](start, end, key), SOURCE)


if __name__ == "__main__":
    main()
