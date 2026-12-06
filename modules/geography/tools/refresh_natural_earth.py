# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of Natural Earth (public domain): writes the geography kinds ``country``, ``admin1`` and ``boundary`` as JSONL.gz.

Country names, codes, capitals, phone codes, currencies and areas come from the GeoNames ``countryInfo.txt`` (CC BY 4.0, attribution in
the module's about); country shapes, label points and admin-1 regions from Natural Earth. Writes
``<out>/geography/<kind>/<kind>.<business-date>.jsonl.gz``. Locations: ``--out`` / ``$DRISHTI_GEO_OUT``, ``--cache`` / ``$DRISHTI_GEO_CACHE``;
base addresses of the files from ``$DRISHTI_GEO_NE_BASE`` and ``$DRISHTI_GEO_GN_BASE``.

    python refresh_natural_earth.py --cache <folder> [--out <folder>] [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import json
import os
import zipfile

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/geo_common.py)
from geo_common import bbox_of, cache_dir, fetch, out_root, point_count, round_geometry, today, write_jsonl

NE = os.environ.get("DRISHTI_GEO_NE_BASE", "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson")
GN = os.environ.get("DRISHTI_GEO_GN_BASE", "https://download.geonames.org/export/dump")
REGION = {"AF": "Africa", "AS": "Asia", "EU": "Europe", "NA": "Americas", "SA": "Americas", "OC": "Oceania", "AN": "Antarctica"}
NE_REGION = {"Africa": "Africa", "Asia": "Asia", "Europe": "Europe", "North America": "Americas", "South America": "Americas",
             "Oceania": "Oceania", "Antarctica": "Antarctica"}


def country_info(path) -> list[dict]:
    rows = []
    for line in open(path, encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        c = line.rstrip("\n").split("\t")
        rows.append({"iso2": c[0], "iso3": c[1], "num": c[2], "name": c[4], "capital": c[5], "area": c[6], "pop": c[7], "cont": c[8],
                     "currency": c[10], "phone": c[12], "geonameid": c[16]})
    return rows


def capitals(cities_zip) -> dict:
    """country -> (geonameid, lat, lon) of its capital (feature code PPLC) in the GeoNames cities file."""
    out = {}
    with zipfile.ZipFile(cities_zip) as z:
        for line in z.read("cities15000.txt").decode("utf-8").splitlines():
            c = line.split("\t")
            if c[7] == "PPLC":
                out[c[8]] = (c[0], float(c[4]), float(c[5]))
    return out


def tz_primary() -> dict:
    out = {}
    zone_tab = os.path.join(os.environ.get("DRISHTI_ZONEINFO", "/usr/share/zoneinfo"), "zone.tab")
    if os.path.exists(zone_tab):
        for line in open(zone_tab, encoding="utf-8"):
            if not line.startswith("#"):
                c = line.rstrip("\n").split("\t")
                out.setdefault(c[0], c[2])
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out"); ap.add_argument("--cache"); ap.add_argument("--date", default=today())
    ap.add_argument("--detail-admin1", default="50m")
    a = ap.parse_args()
    cache, root = cache_dir(a.cache), out_root(a.out)
    shapes = json.load(open(fetch(f"{NE}/ne_110m_admin_0_countries.geojson", cache), encoding="utf-8"))["features"]
    admin = json.load(open(fetch(f"{NE}/ne_{a.detail_admin1}_admin_1_states_provinces.geojson", cache), encoding="utf-8"))["features"]
    info = country_info(fetch(f"{GN}/countryInfo.txt", cache))
    caps = capitals(fetch(f"{GN}/cities15000.zip", cache))
    tzp = tz_primary()
    by_iso = {}
    for f in shapes:
        iso = f["properties"].get("ISO_A2_EH")
        if iso and iso != "-99":
            by_iso[iso] = f
    countries, boundaries = [], []
    for i in info:
        iso = i["iso2"]
        f = by_iso.get(iso)
        cap = caps.get(iso)
        row = {"COUNTRY_ID": f"GEO-C-{iso}", "COUNTRY_ISO2": iso, "COUNTRY_ISO3": i["iso3"], "ISO_NUMERIC": i["num"], "NAME": i["name"],
               "CAPITAL": i["capital"] or None, "CURRENCY_CODE": i["currency"] or None, "PHONE_CODE": i["phone"] or None,
               "TZ_PRIMARY": tzp.get(iso), "AREA_KM2": float(i["area"]) if i["area"] else None,
               "POPULATION": int(i["pop"]) if i["pop"] else None, "VALID_FROM": None, "VALID_TO": None}
        if cap:
            row["CAPITAL_CITY_ID"] = f"GEO-T-{cap[0]}"
        if f:
            p = f["properties"]
            row.update(OFFICIAL_NAME=p.get("FORMAL_EN"), REGION=NE_REGION.get(p.get("CONTINENT"), REGION.get(i["cont"])),
                       SUBREGION=p.get("SUBREGION"), CENTROID_LAT=p["LABEL_Y"], CENTROID_LON=p["LABEL_X"],
                       BBOX=bbox_of(f["geometry"]), BOUNDARY_ID=f"GEO-B-C-{iso}")
            g = round_geometry(f["geometry"])
            boundaries.append({"BOUNDARY_ID": f"GEO-B-C-{iso}", "LEVEL": "country", "REF_ID": f"GEO-C-{iso}", "DETAIL": "110m",
                               "GEOJSON": g, "POINT_COUNT": point_count(g)})
        elif cap:                                            # no shape at 110m (small states): the capital is the label point, no boundary
            row.update(REGION=REGION.get(i["cont"]), CENTROID_LAT=cap[1], CENTROID_LON=cap[2],
                       BBOX={"west": cap[2], "south": cap[1], "east": cap[2], "north": cap[1]}, BOUNDARY_ID=None)
        else:
            continue                                         # nothing to place it by: left out, never invented
        row.update(business_date=a.date, source="natural-earth+geonames")
        countries.append(row)
    known = {c["COUNTRY_ISO2"] for c in countries}
    regions, seen, skipped = [], set(), 0
    for f in admin:
        p = f["properties"]
        iso, c2 = p.get("iso_3166_2"), p.get("iso_a2")
        if not iso or "~" in iso or iso in seen or c2 not in known:
            skipped += 1
            continue
        seen.add(iso)
        g = round_geometry(f["geometry"])
        regions.append({"ADMIN1_ID": f"GEO-A-{iso}", "ADMIN1_ISO": iso, "COUNTRY_ISO2": c2, "NAME": p["name"], "TYPE": p.get("type_en") or p.get("type"),
                        "CENTROID_LAT": p["latitude"], "CENTROID_LON": p["longitude"], "BBOX": bbox_of(g), "BOUNDARY_ID": f"GEO-B-A-{iso}",
                        "VALID_FROM": None, "VALID_TO": None, "business_date": a.date, "source": "natural-earth"})
        boundaries.append({"BOUNDARY_ID": f"GEO-B-A-{iso}", "LEVEL": "admin1", "REF_ID": f"GEO-A-{iso}", "DETAIL": a.detail_admin1,
                           "GEOJSON": g, "POINT_COUNT": point_count(g)})
    for b in boundaries:
        b["business_date"] = a.date
        b["source"] = "natural-earth"
    print(f"admin-1 features skipped (no usable ISO 3166-2 code): {skipped}")
    write_jsonl(root, "country", a.date, countries)
    write_jsonl(root, "admin1", a.date, regions)
    write_jsonl(root, "boundary", a.date, boundaries)


if __name__ == "__main__":
    main()
