# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of the IESO (Independent Electricity System Operator, Ontario) public reports (IESO open data licence, to be confirmed in
the public-data audit: real extracts are internal-only until then): writes ``power-price`` (HOEP, the hourly Ontario energy price),
``power-load`` (Ontario demand) and ``generation-mix`` (output by fuel) as JSONL.gz into the test-data layout. The reports need no key. Needs
the network; not run by the build or the tests; UNTESTED against the live reports (the report names follow the IESO public report site).

    python refresh_ieso.py [--out <folder>] [--start YYYY-MM-DD] [--end YYYY-MM-DD] [--kinds power-price,power-load,generation-mix]

IESO hours are hour ending in Eastern Standard Time all year, so the delivery date and hour are taken as published and TS_UTC is derived from EST.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys as _sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/energy_common.py)
import energy_common as ec

SITE = "https://reports-public.ieso.ca/public/"
SOURCE = "ieso"
AREA, HUB = "IESO", "EHUB-IESO-ONTARIO"
EST = timezone(timedelta(hours=-5))
# IESO fuel -> (normalised fuel, the source's own label)
FUELS = {"NUCLEAR": ("nuclear", "Nuclear"), "GAS": ("gas", "Gas"), "HYDRO": ("hydro", "Hydro"), "WIND": ("wind", "Wind"), "SOLAR": ("solar", "Solar"),
         "BIOFUEL": ("biomass", "Biofuel"), "OTHER": ("other", "Other")}


def stamp(day: str, hour: int) -> datetime:
    """The start (UTC) of hour ending ``hour`` of an EST day."""
    return (datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=EST) + timedelta(hours=hour - 1)).astimezone(timezone.utc)


def table(path: str) -> list[dict]:
    """A report CSV: some title lines, then a header row starting with Date."""
    lines = ec.http(SITE + path).decode("utf-8-sig").splitlines()
    head = next(i for i, ln in enumerate(lines) if ln.startswith("Date"))
    return list(csv.DictReader(io.StringIO("\n".join(lines[head:]))))


def inside(day: str, start, end) -> bool:
    return str(start) <= day <= str(end)


def power_price(start, end):
    rows = []
    for r in table("PriceHOEPPredispOR/PUB_PriceHOEPPredispOR.csv"):
        day, he = r["Date"], int(r["Hour"])
        if inside(day, start, end) and r.get("HOEP") not in (None, ""):
            rows.append({"PRICE_ID": f"PWR-IESO-ONTARIO-{ec.key_date(day)}-{he:02d}-RT", "HUB_ID": HUB, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                         "TS_UTC": ec.utc(stamp(day, he)), "PRICE_TYPE": "REAL_TIME", "PRICE": float(r["HOEP"]), "IS_REVISED": False})
    return rows


def power_load(start, end):
    rows = []
    for r in table("Demand/PUB_Demand.csv"):
        day, he = r["Date"], int(r["Hour"])
        if inside(day, start, end):
            rows.append({"LOAD_ID": f"LOAD-{AREA}-{ec.key_date(day)}-{he:02d}", "AREA_ID": AREA, "HUB_ID": HUB, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                         "TS_UTC": ec.utc(stamp(day, he)), "LOAD_MW": float(r["Ontario Demand"]) if r.get("Ontario Demand") else None,
                         "FORECAST_MW": None, "FORECAST_AS_OF": None})
    return rows


def generation_mix(start, end):
    root = ET.fromstring(ec.http(SITE + "GenOutputbyFuelHourly/PUB_GenOutputbyFuelHourly.xml"))
    name = lambda el: el.tag.rsplit("}", 1)[-1]   # noqa: E731
    rows = []
    for d in (e for e in root.iter() if name(e) == "DailyData"):
        day = next(c.text for c in d if name(c) == "Day")
        if not inside(day, start, end):
            continue
        for h in (e for e in d if name(e) == "HourlyData"):
            he = int(next(c.text for c in h if name(c) == "Hour"))
            for f in (e for e in h if name(e) == "FuelTotal"):
                label = next(c.text for c in f if name(c) == "Fuel")
                out = next((c for c in f.iter() if name(c) == "Output"), None)
                fuel = FUELS.get(label.upper(), ("other", label))[0]
                if out is not None and out.text:
                    rows.append({"GEN_ID": f"GEN-{AREA}-{ec.key_date(day)}-{he:02d}-{fuel}", "AREA_ID": AREA, "DELIVERY_DATE": day, "HOUR_ENDING": he,
                                 "TS_UTC": ec.utc(stamp(day, he)), "FUEL": fuel, "SOURCE_FUEL": label, "GENERATION_MW": float(out.text)})
    return rows


KINDS = {"power-price": power_price, "power-load": power_load, "generation-mix": generation_mix}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", help="the test-data folder (default $DRISHTI_ENERGY_OUT, then the module's data/testdata)")
    ap.add_argument("--start", help="first date, YYYY-MM-DD (default: three days before --end)")
    ap.add_argument("--end", help="last date, YYYY-MM-DD (default: today)")
    ap.add_argument("--kinds", default=",".join(KINDS), help="comma-separated kinds (default: all three)")
    a = ap.parse_args()
    start, end = ec.window(a.start, a.end)
    root = ec.out_root(a.out)
    for kind in a.kinds.split(","):
        ec.write_jsonl(root, kind, KINDS[kind](start, end), SOURCE)


if __name__ == "__main__":
    main()
