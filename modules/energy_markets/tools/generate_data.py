# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the energy_markets module's synthetic test data (JSONL.gz only; no network, no key).

The hubs, areas and units are look-alikes of real market zones with invented figures: prices, loads, mixes, storage and outages
are made by a fixed-seed model (a daily shape, a weekday effect and noise), never taken from a market. Every table stays under
10,000 rows per kind. Writes ``<out>/energy/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz``, one file per business date.

    python generate_data.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]

``--out`` or ``$DRISHTI_ENERGY_OUT`` or ``<module>/data/testdata``.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import random
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DOMAIN = "energy"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))

# id, name, kind, market, area, country, admin1, tz, lat, lon, currency, unit, base price, base load MW, solar-heavy
HUBS = [
    ("ERCOT-HB-NORTH", "ERCOT North Hub (look-alike)", "power-hub", "ERCOT", "ERCOT", "US", "US-TX", "America/Chicago", 32.8, -97.0, "USD", "$/MWh", 38.0, 52000, True),
    ("PJM-WEST", "PJM Western Hub (look-alike)", "power-hub", "PJM", "PJM", "US", "US-PA", "America/New_York", 40.2, -77.0, "USD", "$/MWh", 44.0, 95000, False),
    ("CAISO-NP15", "CAISO NP15 (look-alike)", "power-hub", "CAISO", "CAISO", "US", "US-CA", "America/Los_Angeles", 38.5, -121.5, "USD", "$/MWh", 41.0, 28000, True),
    ("NYISO-ZONE-J", "NYISO Zone J New York City (look-alike)", "power-zone", "NYISO", "NYISO", "US", "US-NY", "America/New_York", 40.7, -74.0, "USD", "$/MWh", 52.0, 18000, False),
    ("AESO-POOL", "Alberta pool (look-alike)", "balancing-area", "AESO", "AESO", "CA", "CA-AB", "America/Edmonton", 53.5, -113.5, "CAD", "$/MWh", 48.0, 10500, False),
    ("IESO-ONTARIO", "Ontario zone (look-alike)", "balancing-area", "IESO", "IESO", "CA", "CA-ON", "America/Toronto", 43.7, -79.4, "CAD", "$/MWh", 36.0, 16000, False),
    ("ENTSOE-DE-LU", "Germany and Luxembourg bidding zone (look-alike)", "power-zone", "ENTSO-E", "DE-LU", "DE", None, "Europe/Berlin", 51.0, 10.0, "EUR", "EUR/MWh", 92.0, 58000, True),
    ("EIA-HENRY-HUB", "Henry Hub (look-alike)", "gas-hub", "EIA", "HENRY", "US", "US-LA", "America/Chicago", 30.0, -92.0, "USD", "$/MMBtu", 3.1, 0, False),
    ("ENTSOE-TTF", "TTF virtual trading point (look-alike)", "gas-hub", "ENTSO-E", "TTF", "NL", None, "Europe/Amsterdam", 52.4, 4.9, "EUR", "EUR/MWh", 34.0, 0, False),
]
POWER = [h for h in HUBS if h[2] != "gas-hub"]
MIX_AREAS = {"ERCOT": {"gas": 0.42, "wind": 0.24, "solar": 0.10, "coal": 0.12, "nuclear": 0.10, "other": 0.02},
             "CAISO": {"gas": 0.38, "solar": 0.20, "hydro": 0.12, "nuclear": 0.08, "wind": 0.07, "other": 0.15},
             "IESO": {"nuclear": 0.58, "hydro": 0.24, "gas": 0.09, "wind": 0.08, "solar": 0.01},
             "DE-LU": {"wind": 0.30, "coal": 0.22, "gas": 0.14, "solar": 0.10, "nuclear": 0.00, "biomass": 0.08, "hydro": 0.04, "other": 0.12}}
SOURCE_FUEL = {"gas": "Natural Gas", "coal": "Coal", "nuclear": "Nuclear", "hydro": "Hydro", "wind": "Wind", "solar": "Solar", "oil": "Petroleum",
               "biomass": "Biomass", "storage": "Battery storage", "other": "Other"}
REGIONS = {"Lower48": 3300, "East": 880, "Midwest": 1050, "Mountain": 260, "Pacific": 290, "SouthCentral": 1100}
SYS = {"source": "synthetic"}


def shape(h: int) -> float:
    """A daily load shape: a trough at night, a morning shoulder and an evening peak (hour ending 1 to 24)."""
    return 0.78 + 0.14 * math.sin((h - 9) / 24 * 2 * math.pi) + 0.08 * math.exp(-((h - 19) ** 2) / 8)


def write(root: Path, kind: str, day: str, rows: list[dict]) -> None:
    d = root / DOMAIN / kind
    d.mkdir(parents=True, exist_ok=True)
    with gzip.open(d / f"{kind}.{day}.jsonl.gz", "wt", encoding="utf-8", compresslevel=9) as f:
        for r in rows:
            r.update(business_date=day, **SYS)
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")


def ts_utc(day: date, he: int, tz: str) -> str:
    local = datetime(day.year, day.month, day.day, tzinfo=ZoneInfo(tz)) + timedelta(hours=he - 1)
    return local.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_ENERGY_OUT"))
    ap.add_argument("--end", default="2026-12-04"); ap.add_argument("--days", type=int, default=14); ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    root = Path(a.out) if a.out else MODULE / "data" / "testdata"
    rnd = random.Random(a.seed)
    end = date.fromisoformat(a.end)
    days = [end - timedelta(days=i) for i in range(a.days - 1, -1, -1)]

    hubs = [{"HUB_ID": f"EHUB-{h[0]}", "NAME": h[1], "KIND": h[2], "MARKET": h[3], "AREA_ID": h[4], "COUNTRY_ISO2": h[5], "ADMIN1_ISO": h[6],
             "TZ_NAME": h[7], "LAT": h[8], "LON": h[9], "CURRENCY": h[10], "PRICE_UNIT": h[11],
             "COMMODITY_REF": "CMD-HENRY-HUB-NATURAL-GAS" if h[0] == "EIA-HENRY-HUB" else None} for h in HUBS]
    hub_day = end - timedelta(days=max(0, end.weekday() - 4))   # the last business day on or before --end: the server rolls a date back to one
    write(root, "energy-hub", hub_day.isoformat(), hubs)

    for day in days:
        ds = day.isoformat()
        weekend = day.weekday() >= 5
        wk = 0.9 if weekend else 1.0
        price, load, mix, outage = [], [], [], []
        daily_shift = {h[0]: rnd.gauss(0, 0.06) for h in POWER}
        for h in POWER:
            hid, area, tz = f"EHUB-{h[0]}", h[4], h[7]
            for he in range(1, 25):
                s = shape(he)
                base = h[12] * (1 + daily_shift[h[0]]) * (0.6 + 0.7 * s) * (0.95 if weekend else 1.0)
                da = base + rnd.gauss(0, base * 0.03)
                if h[14] and 10 <= he <= 15:               # a solar belly: low and sometimes negative midday prices
                    da -= base * rnd.uniform(0.5, 1.15)
                rt = da + rnd.gauss(0, max(2.0, abs(da) * 0.12))
                ts = ts_utc(day, he, tz)
                for typ, val in (("DAY_AHEAD", da), ("REAL_TIME", rt)):
                    key = f"{h[0]}-{ds.replace('-', '')}-{he:02d}-{'DA' if typ == 'DAY_AHEAD' else 'RT'}"
                    price.append({"PRICE_ID": f"PWR-{key}", "HUB_ID": hid, "DELIVERY_DATE": ds, "HOUR_ENDING": he, "TS_UTC": ts, "PRICE_TYPE": typ,
                                  "PRICE": round(val, 2), "IS_REVISED": False})
                fc = h[13] * s * wk * (1 + daily_shift[h[0]] / 3)
                act = fc * (1 + rnd.gauss(0, 0.02))
                load.append({"LOAD_ID": f"LOAD-{area}-{ds.replace('-', '')}-{he:02d}", "AREA_ID": area, "HUB_ID": hid, "DELIVERY_DATE": ds, "HOUR_ENDING": he,
                             "TS_UTC": ts, "LOAD_MW": round(act, 1), "FORECAST_MW": round(fc, 1), "FORECAST_AS_OF": ts_utc(day - timedelta(days=1), 12, tz)})
                if area in MIX_AREAS:
                    for fuel, share in MIX_AREAS[area].items():
                        if share <= 0:
                            continue
                        v = act * share
                        if fuel == "solar":
                            v *= max(0.0, math.sin((he - 6) / 12 * math.pi)) * 2.2
                        elif fuel in ("wind",):
                            v *= max(0.2, 1 + rnd.gauss(0, 0.35))
                        else:
                            v *= 1 + rnd.gauss(0, 0.03)
                        mix.append({"GEN_ID": f"GEN-{area}-{ds.replace('-', '')}-{he:02d}-{fuel}", "AREA_ID": area, "DELIVERY_DATE": ds, "HOUR_ENDING": he,
                                    "TS_UTC": ts, "FUEL": fuel, "SOURCE_FUEL": SOURCE_FUEL[fuel], "GENERATION_MW": round(max(v, 0), 1)})
        for n in range(rnd.randint(18, 28)):
            h = rnd.choice(POWER)
            fuel = rnd.choice(["gas", "coal", "nuclear", "hydro", "wind", "gas", "gas"])
            cap = rnd.choice([150, 300, 450, 600, 900, 1200])
            start = datetime(day.year, day.month, day.day, rnd.randint(0, 23), tzinfo=timezone.utc)
            ended = rnd.random() < 0.4
            outage.append({"OUTAGE_ID": f"OUT-{h[4]}-{ds.replace('-', '')}-{n:03d}", "AREA_ID": h[4], "UNIT_ID": f"U{rnd.randint(1, 9)}",
                           "UNIT_NAME": f"Synthetic {SOURCE_FUEL[fuel]} unit {rnd.randint(1, 40)}", "FUEL": fuel, "CAPACITY_MW": cap,
                           "OUTAGE_MW": round(cap * rnd.choice([1.0, 1.0, 0.5, 0.25]), 1), "OUTAGE_TYPE": rnd.choice(["PLANNED", "FORCED", "PLANNED", "UNKNOWN"]),
                           "STATE": "ENDED" if ended else rnd.choice(["ACTIVE", "SCHEDULED"]), "START_TS_UTC": start.strftime("%Y-%m-%dT%H:%M:%SZ"),
                           "END_TS_UTC": (start + timedelta(hours=rnd.randint(6, 120))).strftime("%Y-%m-%dT%H:%M:%SZ") if ended else None,
                           "VERSION": rnd.choice([1, 1, 2])})
        write(root, "power-price", ds, price)
        write(root, "power-load", ds, load)
        if mix:
            write(root, "generation-mix", ds, mix)
        write(root, "outage", ds, outage)
        if not weekend:
            gas = []
            for h in HUBS:
                if h[2] == "gas-hub":
                    gas.append({"GASP_ID": f"GAS-{h[0]}-{ds.replace('-', '')}", "HUB_ID": f"EHUB-{h[0]}", "DELIVERY_DATE": ds,
                                "PRICE": round(h[12] * (1 + rnd.gauss(0, 0.05)), 3), "PRICE_TYPE": "SPOT"})
            write(root, "gas-price", ds, gas)

    # weekly storage, 26 reports ending on the last Thursday on or before the end date
    thu = end - timedelta(days=(end.weekday() - 3) % 7)
    level = {r: v * 0.6 for r, v in REGIONS.items()}
    for w in range(26):
        rep = thu - timedelta(weeks=25 - w)
        season = math.sin((rep.timetuple().tm_yday - 100) / 365 * 2 * math.pi)
        rows = []
        for r, cap in REGIONS.items():
            new = cap * (0.55 + 0.30 * season) + rnd.gauss(0, cap * 0.01)
            avg = cap * (0.55 + 0.28 * season)
            rows.append({"GST_ID": f"GST-{r}-{rep.strftime('%Y%m%d')}", "REGION": r, "REPORT_DATE": rep.isoformat(), "WORKING_GAS_BCF": round(new),
                         "NET_CHANGE_BCF": round(new - level[r]), "FIVE_YEAR_AVG_BCF": round(avg), "FIVE_YEAR_MIN_BCF": round(avg * 0.85),
                         "FIVE_YEAR_MAX_BCF": round(avg * 1.12)})
            level[r] = new
        write(root, "gas-storage", rep.isoformat(), rows)
    print(f"energy sample written under {root / DOMAIN}")


if __name__ == "__main__":
    main()
