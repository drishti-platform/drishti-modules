# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of the AESO (Alberta Electric System Operator) public API (to be confirmed in the public-data audit: real extracts are
internal-only until then): writes ``power-price`` (pool price), ``power-load`` (Alberta internal load) and ``generation-mix`` (the current
supply and demand snapshot by fuel) as JSONL.gz into the test-data layout. The key is read from ``$AESO_API_KEY`` and never written anywhere.
Needs the network; not run by the build or the tests; UNTESTED against the live API (the endpoint paths follow the AESO API portal and are to be
confirmed against it).

    python refresh_aeso.py [--out <folder>] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--kinds power-price,power-load,generation-mix]

The pool price is settled hourly; ``generation-mix`` is a snapshot of the current hour only (the API has no history of it).
"""
from __future__ import annotations

import argparse
import sys as _sys
from datetime import datetime, timezone
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/energy_common.py)
import energy_common as ec

API = "https://api.aeso.ca/report/"
SOURCE = "aeso"
AREA, HUB, TZ = "AESO", "EHUB-AESO-POOL", "America/Edmonton"
# AESO fuel type -> (normalised fuel, the source's own label)
FUELS = {"GAS": ("gas", "Gas"), "COAL": ("coal", "Coal"), "HYDRO": ("hydro", "Hydro"), "WIND": ("wind", "Wind"), "SOLAR": ("solar", "Solar"),
         "ENERGY STORAGE": ("storage", "Energy Storage"), "BIOMASS AND OTHER": ("biomass", "Biomass and Other"), "OTHER": ("other", "Other")}


def get(path: str, key: str, params: dict) -> dict:
    return ec.http_json(API + path, params, {"X-API-Key": key, "accept": "application/json"})


def interval(row: dict, field: str):
    t = ec.parse_utc(row[field])
    day, he = ec.delivery(t, TZ)
    return t, day, he


def power_price(start, end, key):
    body = get("v1.1/price/poolPrice", key, {"startDate": str(start), "endDate": str(end)})
    rows = []
    for r in body["return"]["Pool Price Report"]:
        if r.get("pool_price") in (None, ""):
            continue
        t, day, he = interval(r, "begin_datetime_utc")
        rows.append({"PRICE_ID": f"PWR-AESO-POOL-{ec.key_date(day)}-{he:02d}-RT", "HUB_ID": HUB, "DELIVERY_DATE": day, "HOUR_ENDING": he, "TS_UTC": ec.utc(t),
                     "PRICE_TYPE": "REAL_TIME", "PRICE": float(r["pool_price"]), "IS_REVISED": False})
    return rows


def power_load(start, end, key):
    body = get("v1/load/albertaInternalLoad", key, {"startDate": str(start), "endDate": str(end)})
    rows = []
    for r in body["return"]["Actual Forecast Report"]:
        t, day, he = interval(r, "begin_datetime_utc")
        rows.append({"LOAD_ID": f"LOAD-{AREA}-{ec.key_date(day)}-{he:02d}", "AREA_ID": AREA, "HUB_ID": HUB, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                     "TS_UTC": ec.utc(t), "LOAD_MW": float(r["alberta_internal_load"]) if r.get("alberta_internal_load") not in (None, "") else None,
                     "FORECAST_MW": float(r["forecast_alberta_internal_load"]) if r.get("forecast_alberta_internal_load") not in (None, "") else None,
                     "FORECAST_AS_OF": None})
    return rows


def generation_mix(start, end, key):
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    day, he = ec.delivery(now, TZ)
    body = get("v1/csd/generation/assets/current", key, {})
    totals: dict[str, list] = {}
    for a in body["return"]["asset_list"]:
        fuel, label = FUELS.get(str(a.get("fuel_type", "")).upper(), ("other", a.get("fuel_type")))
        t = totals.setdefault(fuel, [label, 0.0])
        t[1] += float(a.get("net_generation") or 0)
    return [{"GEN_ID": f"GEN-{AREA}-{ec.key_date(day)}-{he:02d}-{fuel}", "AREA_ID": AREA, "DELIVERY_DATE": day, "HOUR_ENDING": he, "TS_UTC": ec.utc(now),
             "FUEL": fuel, "SOURCE_FUEL": label, "GENERATION_MW": mw} for fuel, (label, mw) in sorted(totals.items())]


KINDS = {"power-price": power_price, "power-load": power_load, "generation-mix": generation_mix}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="the test-data folder (default $DRISHTI_ENERGY_OUT, then the module's data/testdata)")
    ap.add_argument("--start", help="first date, YYYY-MM-DD (default: three days before --end)")
    ap.add_argument("--end", help="last date, YYYY-MM-DD (default: today)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all three)")
    a = ap.parse_args()
    start, end = ec.window(a.start, a.end)
    key = ec.need_key("AESO_API_KEY")
    root = ec.out_root(a.out)
    for kind in a.kinds.split(","):
        ec.write_jsonl(root, kind, KINDS[kind](start, end, key), SOURCE)


if __name__ == "__main__":
    main()
