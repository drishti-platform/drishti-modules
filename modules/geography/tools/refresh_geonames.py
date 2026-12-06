# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of GeoNames (Creative Commons Attribution 4.0; attribute GeoNames): writes ``city`` and ``postal-area`` as JSONL.gz.

A city is kept when its population is at least ``--min-population`` or it is a capital (feature code PPLC), so a country's capital link
always resolves. ADMIN1_ISO is filled where the Natural Earth admin-1 file names the GeoNames id of the region (a mapping to ISO 3166-2);
otherwise it stays null. Postal areas are loaded only for the countries of ``--postal`` (a comma list) and cut to ``--postal-max`` rows
per country.

    python refresh_geonames.py --cache <folder> [--out <folder>] [--min-population 200000] [--postal CA,GB] [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import io
import json
import os
import zipfile

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/geo_common.py)
from geo_common import cache_dir, fetch, out_root, today, write_jsonl

GN = os.environ.get("DRISHTI_GEO_GN_BASE", "https://download.geonames.org/export/dump")
GZIP = os.environ.get("DRISHTI_GEO_GN_ZIP_BASE", "https://download.geonames.org/export/zip")
NE = os.environ.get("DRISHTI_GEO_NE_BASE", "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson")


def admin1_map(cache) -> dict:
    """(country, GeoNames admin-1 code) -> ISO 3166-2, via GeoNames admin1CodesASCII (code -> geonameid) and Natural Earth (gn_id -> iso)."""
    ne = json.load(open(fetch(f"{NE}/ne_50m_admin_1_states_provinces.geojson", cache), encoding="utf-8"))["features"]
    by_gn = {str(f["properties"].get("gn_id")): f["properties"].get("iso_3166_2") for f in ne}
    out = {}
    for line in open(fetch(f"{GN}/admin1CodesASCII.txt", cache), encoding="utf-8"):
        c = line.rstrip("\n").split("\t")
        iso = by_gn.get(c[3])
        if iso and "~" not in iso:
            out[tuple(c[0].split(".", 1))] = iso
    return out


def cities(cache, min_pop: int, date: str, amap: dict) -> list[dict]:
    rows = []
    with zipfile.ZipFile(fetch(f"{GN}/cities15000.zip", cache)) as z:
        for line in z.read("cities15000.txt").decode("utf-8").splitlines():
            c = line.split("\t")
            pop = int(c[14] or 0)
            if pop < min_pop and c[7] != "PPLC":
                continue
            rows.append({"CITY_ID": f"GEO-T-{c[0]}", "GEONAME_ID": int(c[0]), "NAME": c[1], "ASCII_NAME": c[2], "COUNTRY_ISO2": c[8],
                         "ADMIN1_ISO": amap.get((c[8], c[10])), "LAT": float(c[4]), "LON": float(c[5]), "POPULATION": pop or None,
                         "FEATURE_CODE": c[7], "TIME_ZONE": c[17], "ELEVATION_M": int(c[15]) if c[15] else None,
                         "business_date": date, "source": "geonames"})
    return rows


def postal(cache, country: str, date: str, cap: int, amap: dict) -> list[dict]:
    rows, seq = [], {}
    with zipfile.ZipFile(fetch(f"{GZIP}/{country}.zip", cache)) as z:
        for line in io.TextIOWrapper(z.open(f"{country}.txt"), encoding="utf-8"):
            c = line.rstrip("\n").split("\t")
            if len(c) < 12:
                continue
            k = (country, c[1])
            seq[k] = seq.get(k, 0) + 1
            pid = f"GEO-P-{country}-{c[1].replace(' ', '')}" + (f"-{seq[k]}" if seq[k] > 1 else "")
            rows.append({"POSTAL_ID": pid, "COUNTRY_ISO2": country, "POSTAL_CODE": c[1], "PLACE_NAME": c[2],
                         "ADMIN1_ISO": amap.get((country, c[4])), "LAT": float(c[9]) if c[9] else None,
                         "LON": float(c[10]) if c[10] else None, "ACCURACY": int(c[11]) if c[11] else None,
                         "business_date": date, "source": "geonames"})
            if len(rows) >= cap:
                break
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out"); ap.add_argument("--cache"); ap.add_argument("--date", default=today())
    ap.add_argument("--min-population", type=int, default=15000)
    ap.add_argument("--postal", default=""); ap.add_argument("--postal-max", type=int, default=100000)
    a = ap.parse_args()
    cache, root = cache_dir(a.cache), out_root(a.out)
    amap = admin1_map(cache)
    write_jsonl(root, "city", a.date, cities(cache, a.min_population, a.date, amap))
    if a.postal:
        rows = []
        for c in a.postal.split(","):
            rows += postal(cache, c.strip().upper(), a.date, a.postal_max, amap)
        write_jsonl(root, "postal-area", a.date, rows)


if __name__ == "__main__":
    main()
