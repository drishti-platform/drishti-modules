# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of the ENTSO-E Transparency Platform (RESTful API, XML; free reuse with attribution under the platform's terms, to be
confirmed in the public-data audit: real extracts are internal-only until then): writes ``power-load``, ``generation-mix``, ``power-price``
(day-ahead) and ``outage`` for a bidding zone as JSONL.gz into the test-data layout. The token is read from ``$ENTSOE_TOKEN`` and never written
anywhere. Needs the network; not run by the build or the tests; UNTESTED against the live API.

    python refresh_entsoe.py [--out <folder>] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--zone DE-LU] [--kinds power-load,generation-mix,power-price,outage]
"""
from __future__ import annotations

import argparse
import sys as _sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/energy_common.py)
import energy_common as ec

API = "https://web-api.tp.entsoe.eu/api"
SOURCE = "entsoe"
# bidding zone -> (EIC code, area id, hub id of the module's energy-hub rows, IANA time zone)
ZONES = {"DE-LU": ("10Y1001A1001A82H", "DE-LU", "EHUB-ENTSOE-DE-LU", "Europe/Berlin")}
# ENTSO-E production type -> (normalised fuel, the source's own label)
PSR = {"B01": ("biomass", "Biomass"), "B02": ("coal", "Fossil Brown coal/Lignite"), "B03": ("gas", "Fossil Coal-derived gas"), "B04": ("gas", "Fossil Gas"),
       "B05": ("coal", "Fossil Hard coal"), "B06": ("oil", "Fossil Oil"), "B09": ("other", "Geothermal"), "B10": ("storage", "Hydro Pumped Storage"),
       "B11": ("hydro", "Hydro Run-of-river and poundage"), "B12": ("hydro", "Hydro Water Reservoir"), "B14": ("nuclear", "Nuclear"),
       "B16": ("solar", "Solar"), "B18": ("wind", "Wind Offshore"), "B19": ("wind", "Wind Onshore"), "B20": ("other", "Other")}
RES = {"PT15M": timedelta(minutes=15), "PT30M": timedelta(minutes=30), "PT60M": timedelta(hours=1)}


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def kids(el, name: str):
    return [c for c in el if local(c.tag) == name]


def first(el, name: str):
    k = kids(el, name)
    return k[0] if k else None


def text(el, *path: str) -> str | None:
    for p in path:
        el = first(el, p) if el is not None else None
    return None if el is None else (el.text or "").strip()


def fetch(token: str, params: dict, start, end) -> ET.Element:
    fmt = lambda d: d.strftime("%Y%m%d0000")   # noqa: E731
    return ET.fromstring(ec.http(API, {"securityToken": token, **params, "periodStart": fmt(start), "periodEnd": fmt(end + timedelta(days=1))}))


def points(series: ET.Element):
    """(interval start in UTC, quantity or price) of every point of every period of one TimeSeries; 15 minute data is averaged to the hour."""
    hourly: dict[datetime, list[float]] = {}
    for per in kids(series, "Period"):
        t0 = ec.parse_utc(text(per, "timeInterval", "start"))
        step = RES[text(per, "resolution")]
        for pt in kids(per, "Point"):
            t = t0 + step * (int(text(pt, "position")) - 1)
            v = text(pt, "quantity") or text(pt, "price.amount")
            hourly.setdefault(t.replace(minute=0), []).append(float(v))
    for t, vs in sorted(hourly.items()):
        yield t, sum(vs) / len(vs)


def series_of(root: ET.Element):
    return kids(root, "TimeSeries")


def power_load(token, zone, start, end):
    eic, area, hub, tz = ZONES[zone]
    root = fetch(token, {"documentType": "A65", "processType": "A16", "outBiddingZone_Domain": eic}, start, end)
    rows = []
    for s in series_of(root):
        for t, v in points(s):
            day, he = ec.delivery(t, tz)
            rows.append({"LOAD_ID": f"LOAD-{area}-{ec.key_date(day)}-{he:02d}", "AREA_ID": area, "HUB_ID": hub, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                         "TS_UTC": ec.utc(t), "LOAD_MW": v, "FORECAST_MW": None, "FORECAST_AS_OF": None})
    return rows


def generation_mix(token, zone, start, end):
    eic, area, _, tz = ZONES[zone]
    root = fetch(token, {"documentType": "A75", "processType": "A16", "in_Domain": eic}, start, end)
    by: dict[tuple, dict] = {}
    for s in series_of(root):
        code = text(s, "MktPSRType", "psrType")
        fuel, label = PSR.get(code, ("other", code))
        for t, v in points(s):
            day, he = ec.delivery(t, tz)
            row = by.setdefault((day, he, fuel), {"GEN_ID": f"GEN-{area}-{ec.key_date(day)}-{he:02d}-{fuel}", "AREA_ID": area, "DELIVERY_DATE": day,
                                                  "HOUR_ENDING": he, "TS_UTC": ec.utc(t), "FUEL": fuel, "SOURCE_FUEL": label, "GENERATION_MW": 0.0})
            row["GENERATION_MW"] += v                       # several source types (for example wind onshore and offshore) fold into one fuel
            if row["SOURCE_FUEL"] != label:
                row["SOURCE_FUEL"] = fuel.capitalize()
    return list(by.values())


def power_price(token, zone, start, end):
    eic, _, hub, tz = ZONES[zone]
    root = fetch(token, {"documentType": "A44", "in_Domain": eic, "out_Domain": eic}, start, end)
    rows = []
    for s in series_of(root):
        for t, v in points(s):
            day, he = ec.delivery(t, tz)
            rows.append({"PRICE_ID": f"PWR-{hub[5:]}-{ec.key_date(day)}-{he:02d}-DA", "HUB_ID": hub, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                         "TS_UTC": ec.utc(t), "PRICE_TYPE": "DAY_AHEAD", "PRICE": v, "IS_REVISED": False})
    return rows


def outage(token, zone, start, end):
    eic, area, _, _ = ZONES[zone]
    root = fetch(token, {"documentType": "A80", "biddingZone_Domain": eic}, start, end)
    rows = []
    state = {"A09": "CANCELLED", "A05": "ACTIVE", "A13": "ENDED"}
    for s in series_of(root):
        rid = text(s, "mRID")
        code = text(s, "production_RegisteredResource", "pSRType", "psrType")
        fuel = PSR.get(code, ("other", code))[0]
        period = first(s, "Unavailable_Period") or first(s, "Available_Period")
        start_ts = text(period, "timeInterval", "start") if period is not None else None
        end_ts = text(period, "timeInterval", "end") if period is not None else None
        avail = first(period, "Point") if period is not None else None
        cap = text(s, "production_RegisteredResource", "pSRType", "powerSystemResources", "nominalP")
        capacity = float(cap) if cap else None
        free = float(text(avail, "quantity")) if avail is not None and text(avail, "quantity") else None
        day = (start_ts or "")[:10]
        rows.append({"OUTAGE_ID": f"OUT-{rid}", "AREA_ID": area, "UNIT_ID": text(s, "production_RegisteredResource", "mRID"),
                     "UNIT_NAME": text(s, "production_RegisteredResource", "name"), "FUEL": fuel, "CAPACITY_MW": capacity,
                     "OUTAGE_MW": None if capacity is None or free is None else capacity - free,
                     "OUTAGE_TYPE": {"A53": "PLANNED", "A54": "FORCED"}.get(text(s, "businessType"), "UNKNOWN"),
                     "STATE": state.get(text(s, "docStatus", "value"), "ACTIVE"), "START_TS_UTC": start_ts, "END_TS_UTC": end_ts,
                     "VERSION": int(text(s, "revisionNumber") or 1), "business_date": day})
    return rows


KINDS = {"power-load": power_load, "generation-mix": generation_mix, "power-price": power_price, "outage": outage}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="the test-data folder (default $DRISHTI_ENERGY_OUT, then the module's data/testdata)")
    ap.add_argument("--start", help="first date, YYYY-MM-DD (default: three days before --end)")
    ap.add_argument("--end", help="last date, YYYY-MM-DD (default: today)")
    ap.add_argument("--zone", default="DE-LU", choices=sorted(ZONES), help="bidding zone (default DE-LU)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all four)")
    a = ap.parse_args()
    start, end = ec.window(a.start, a.end)
    token = ec.need_key("ENTSOE_TOKEN")
    root = ec.out_root(a.out)
    for kind in a.kinds.split(","):
        ec.write_jsonl(root, kind, KINDS[kind](token, a.zone, start, end), SOURCE)


if __name__ == "__main__":
    main()
