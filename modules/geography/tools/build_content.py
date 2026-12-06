# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The geography module's specification and its content generator (tools/modgen.py of this repository). Field tables come from
docs/DATA_GUIDE.md; run ``python modules/geography/tools/build_content.py`` after changing either."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
import modgen  # noqa: E402

LAT = (-90, 90)
LON = (-180, 180)
SRC_NE = "public data: Natural Earth (public domain) and GeoNames (CC BY 4.0), pulled by tools/refresh_natural_earth.py"
SRC_GN = "public data: GeoNames (CC BY 4.0), pulled by tools/refresh_geonames.py"

S = {
    "id": "geography", "pack": "geography", "domain": "geography", "version": "0.1.0", "code": "GEO", "category": "Geography",
    "title": "Geography", "lake": "geo", "word": "GEO", "menu": "geography", "icon": "globe",
    "about": "Countries, admin-1 regions, cities, postal areas and time zones: the join keys of every map",
    "landing": "home:geography-reference", "home": "geography-reference", "home_about": "The reference data by table: freshness, loads and what needs you",
    "lens_title": "Drishti Geography", "lens_about": "Places, regions and time zones: the reference every map and every located kind joins to",
    "placeholder": "GEOC CA, GEOA US-NY, GEOT GEO-T-6167865, GEOZ America/Toronto  then <GO>", "stale_days": 100,
    "optional_kinds": {}, "cli": ["cli/geography_cli.py"],
    "refresh_scripts": ["refresh_natural_earth.py", "refresh_geonames.py", "refresh_tzdb.py"],
    "sources": [("Natural Earth (naturalearthdata.com)", "public domain", False, "country shapes and label points, admin-1 regions, boundary"),
                ("GeoNames (geonames.org)", "Creative Commons Attribution 4.0: attribute GeoNames", False, "country attributes, cities, postal areas"),
                ("IANA time zone database (iana.org/time-zones)", "public domain", False, "time-zone")],
    "licences": "All public; none internal-only; no customer data. Natural Earth and the IANA tz database are public domain. GeoNames data is "
                "Creative Commons Attribution 4.0: this module's about and docs attribute GeoNames (geonames.org). Licences are the owner's "
                "understanding and are re-checked in the public-data audit before any release.",
    "presets": [{"id": "places-by-country", "title": "Places by country and region", "word": "GEOPLACES", "source": "geography.country",
                 "detail": "Countries by region and subregion, with population", "rows": ["REGION", "SUBREGION"], "values": ["Population (m)", "Countries"]},
                {"id": "cities-by-population", "title": "Cities by population band", "word": "GEOCITIES", "source": "geography.city",
                 "detail": "Cities by country, with population", "rows": ["COUNTRY_ISO2"], "values": ["City population (m)", "Cities"]}],
    "glossary": [("ISO 3166", "The international standard of country and region codes: alpha-2 (CA), alpha-3 (CAN), numeric (124) and, for regions, ISO 3166-2 (CA-ON).", ["country code"], "GEOC CA"),
                 ("Admin-1", "The first level below a country: a state, province, territory or region, keyed by its ISO 3166-2 code.", ["state", "province"], "GEOA US-NY"),
                 ("IANA time zone", "A time zone named by the IANA database, for example America/Toronto; it carries the standard and daylight offsets.", ["tz", "tzdb"], "GEOZ America/Toronto"),
                 ("Centroid", "The label point of a place on a map; for a country, Natural Earth's label point rather than a geometric centre.", [], None),
                 ("Bounding box", "The west, south, east and north limits of a place in degrees, used to fit a map to it.", ["bbox"], None),
                 ("Boundary", "A simplified GeoJSON outline of a country or admin-1 region at 110m, 50m or 10m detail, kept in its own table so the map layer reads only what it draws.", [], "GEOB GEO-B-C-CA")],
    "kinds": {
        "country": {
            "mnemonic": "GEOC", "label": "Country", "id_field": "COUNTRY_ID", "key": ["COUNTRY_ISO2"], "id_pattern": ["^GEO-C-"], "name_field": "NAME",
            "description": "A country with its ISO 3166-1 codes, region, capital, currency, label point and bounding box.",
            "grain": "One row per country per business date (a dated snapshot), keyed by COUNTRY_ISO2.", "source": SRC_NE, "dated_by": "business_date",
            "frequency": "static", "due": "quarterly refresh; a snapshot per refresh date, as-of by business date", "example_id": "CA",
            "example_text": "Canada · codes, region, capital, currency, label point and boundary",
            "strip": [("Country", "NAME", None), ("ISO2", "COUNTRY_ISO2", None), ("ISO3", "COUNTRY_ISO3", None), ("Region", "REGION", None), ("Capital", "CAPITAL", None), ("Currency", "CURRENCY_CODE", None)],
            "promote": ["COUNTRY_ISO2", "COUNTRY_ISO3", "NAME", "REGION", "SUBREGION", "CAPITAL", "CURRENCY_CODE", "POPULATION"],
            "form": [("COUNTRY_ISO2", "ISO2", "id", "Identity"), ("NAME", "Name", "text", "Identity"), ("REGION", "Region", "enum", "Place"), ("CURRENCY_CODE", "Currency", "text", "Place")],
            "badge": "$.COUNTRY_ISO3 + ' · ' + $.REGION", "see_also": ["admin1", "city", "boundary"],
            "patterns": {"COUNTRY_ID": "^GEO-C-[A-Z]{2}$", "COUNTRY_ISO2": "^[A-Z]{2}$", "COUNTRY_ISO3": "^[A-Z]{3}$"},
            "enums": {"REGION": ["Africa", "Americas", "Antarctica", "Asia", "Europe", "Oceania"]},
            "links": {"CAPITAL_CITY_ID": "city", "TZ_PRIMARY": "time-zone", "BOUNDARY_ID": "boundary"},
            "ranges": {"CENTROID_LAT": LAT, "CENTROID_LON": LON, "AREA_KM2": (0, None), "POPULATION": (0, None)},
            "examples": {"COUNTRY_ID": "GEO-C-CA", "COUNTRY_ISO2": "CA", "COUNTRY_ISO3": "CAN", "ISO_NUMERIC": "124", "NAME": "Canada", "REGION": "Americas", "CENTROID_LAT": 61.4},
            "nested": {"BBOX": [{"name": n, "type": "amount", "presence": "required", "unit": "degrees", "description": f"The {n} limit of the box"} for n in ("west", "south", "east", "north")]},
            "extra_fields": [], "review": ["BOUNDARY_ID is null for the small states Natural Earth does not draw at 110m; their label point is the capital and their box a point"],
        },
        "admin1": {
            "mnemonic": "GEOA", "label": "Admin-1 region", "id_field": "ADMIN1_ID", "key": ["ADMIN1_ISO"], "id_pattern": ["^GEO-A-"], "name_field": "NAME",
            "description": "A first-level region of a country (state, province, territory) with its ISO 3166-2 code, label point and bounding box.",
            "grain": "One row per admin-1 region per business date (a dated snapshot), keyed by ADMIN1_ISO.", "source": SRC_NE, "dated_by": "business_date",
            "frequency": "static", "due": "quarterly refresh; a snapshot per refresh date", "example_id": "US-NY",
            "example_text": "New York · its country, type, label point and boundary",
            "strip": [("Region", "NAME", None), ("ISO 3166-2", "ADMIN1_ISO", None), ("Country", "COUNTRY_ISO2", None), ("Type", "TYPE", None)],
            "promote": ["ADMIN1_ISO", "COUNTRY_ISO2", "NAME", "TYPE"],
            "form": [("ADMIN1_ISO", "ISO 3166-2", "id", "Identity"), ("COUNTRY_ISO2", "Country", "id", "Identity"), ("NAME", "Name", "text", "Identity")],
            "badge": "$.ADMIN1_ISO", "see_also": ["country", "city"],
            "patterns": {"ADMIN1_ID": "^GEO-A-[A-Z]{2}-[A-Z0-9]{1,3}$"}, "enums": {}, "links": {"COUNTRY_ISO2": "country", "BOUNDARY_ID": "boundary"},
            "ranges": {"CENTROID_LAT": LAT, "CENTROID_LON": LON}, "examples": {"ADMIN1_ID": "GEO-A-US-NY", "ADMIN1_ISO": "US-NY", "NAME": "New York"},
            "nested": {"BBOX": [{"name": n, "type": "amount", "presence": "required", "unit": "degrees", "description": f"The {n} limit of the box"} for n in ("west", "south", "east", "north")]},
            "review": ["the committed sample covers the countries of Natural Earth's 50m admin-1 file (nine countries); a fuller 10m set is fetched, not committed"],
        },
        "city": {
            "mnemonic": "GEOT", "label": "City", "id_field": "CITY_ID", "key": ["CITY_ID"], "id_pattern": ["^GEO-T-"], "name_field": "NAME",
            "description": "A city from GeoNames with its country, admin-1 region, position, population and time zone.",
            "grain": "One row per city per business date (a dated snapshot), keyed by CITY_ID.", "source": SRC_GN, "dated_by": "business_date",
            "frequency": "static", "due": "monthly refresh; a snapshot per refresh date", "example_id": "GEO-T-6167865",
            "example_text": "Toronto · country, region, position, population and time zone",
            "strip": [("City", "NAME", None), ("Country", "COUNTRY_ISO2", None), ("Region", "ADMIN1_ISO", None), ("Population", "POPULATION", "amount0"), ("Time zone", "TIME_ZONE", None)],
            "promote": ["NAME", "ASCII_NAME", "COUNTRY_ISO2", "ADMIN1_ISO", "POPULATION", "FEATURE_CODE", "TIME_ZONE"],
            "form": [("CITY_ID", "City id", "id", "Identity"), ("NAME", "Name", "text", "Identity"), ("COUNTRY_ISO2", "Country", "id", "Place"), ("POPULATION", "Population", "number", "Place")],
            "badge": "$.COUNTRY_ISO2 + ' · ' + fmt($.POPULATION, 'amount0')", "see_also": ["country", "admin1", "time-zone"],
            "patterns": {"CITY_ID": "^GEO-T-[0-9]+$"}, "enums": {}, "links": {"COUNTRY_ISO2": "country", "ADMIN1_ISO": "admin1", "TIME_ZONE": "time-zone"},
            "ranges": {"LAT": LAT, "LON": LON, "POPULATION": (0, None)}, "examples": {"CITY_ID": "GEO-T-6167865", "NAME": "Toronto", "FEATURE_CODE": "PPLA"},
            "review": ["the committed sample keeps cities of at least 200,000 people and every capital; the setting city-min-population (default 15000) loads the full GeoNames set"],
        },
        "postal-area": {
            "mnemonic": "GEOP", "label": "Postal area", "id_field": "POSTAL_ID", "key": ["COUNTRY_ISO2", "POSTAL_CODE", "PLACE_NAME"], "id_pattern": ["^GEO-P-"], "name_field": "PLACE_NAME",
            "description": "A postal code of a country with its place, region and representative point (GeoNames).",
            "grain": "One row per postal code and place per business date (a dated snapshot).", "source": SRC_GN, "dated_by": "business_date",
            "frequency": "static", "due": "monthly refresh; only the countries of the postal-countries setting", "example_id": "GEO-P-CA-M5V", "example_text": "A Canadian forward sortation area and its place",
            "strip": [("Code", "POSTAL_CODE", None), ("Place", "PLACE_NAME", None), ("Country", "COUNTRY_ISO2", None), ("Region", "ADMIN1_ISO", None)],
            "promote": ["COUNTRY_ISO2", "POSTAL_CODE", "PLACE_NAME", "ADMIN1_ISO"],
            "form": [("POSTAL_CODE", "Postal code", "text", "Identity"), ("COUNTRY_ISO2", "Country", "id", "Identity"), ("PLACE_NAME", "Place", "text", "Identity")],
            "badge": "$.COUNTRY_ISO2 + ' ' + $.POSTAL_CODE", "see_also": ["country", "admin1"],
            "patterns": {"POSTAL_ID": "^GEO-P-[A-Z]{2}-"}, "enums": {}, "links": {"COUNTRY_ISO2": "country", "ADMIN1_ISO": "admin1"},
            "ranges": {"LAT": LAT, "LON": LON}, "examples": {"POSTAL_ID": "GEO-P-CA-M5V", "POSTAL_CODE": "M5V", "PLACE_NAME": "Downtown Toronto"},
            "review": ["the committed sample holds the first 2,500 rows each of CA and GB; the full sets are fetched"],
        },
        "time-zone": {
            "mnemonic": "GEOZ", "label": "Time zone", "id_field": "TZ_NAME", "key": ["TZ_NAME"], "id_pattern": ["^[A-Z][A-Za-z_]+/"], "name_field": "TZ_NAME",
            "description": "An IANA time zone with the countries that use it, its standard and daylight offsets and the tz database release.",
            "grain": "One row per IANA zone per business date (a dated snapshot), keyed by TZ_NAME.", "source": "public data: IANA time zone database (public domain), tools/refresh_tzdb.py",
            "dated_by": "business_date", "frequency": "static", "due": "quarterly refresh and on a new tz database release", "example_id": "America/Toronto",
            "example_text": "America/Toronto · countries, standard and daylight offsets",
            "strip": [("Zone", "TZ_NAME", None), ("Standard offset, min", "STD_OFFSET_MIN", "signed0"), ("Daylight offset, min", "DST_OFFSET_MIN", "signed0"), ("tz release", "TZDB_VERSION", None)],
            "promote": ["TZ_NAME", "STD_OFFSET_MIN", "DST_OFFSET_MIN", "TZDB_VERSION"],
            "form": [("TZ_NAME", "Zone", "id", "Identity"), ("STD_OFFSET_MIN", "Standard offset, min", "number", "Offsets")],
            "badge": "$.TZ_NAME", "see_also": ["country", "city"], "patterns": {}, "enums": {}, "links": {},
            "ranges": {"STD_OFFSET_MIN": (-720, 840)}, "examples": {"TZ_NAME": "America/Toronto", "STD_OFFSET_MIN": -300},
            "review": [],
        },
        "boundary": {
            "mnemonic": "GEOB", "label": "Boundary", "id_field": "BOUNDARY_ID", "key": ["BOUNDARY_ID"], "id_pattern": ["^GEO-B-"], "name_field": "REF_ID",
            "description": "A simplified outline of a country or admin-1 region, as a GeoJSON object, for the Elements maps.",
            "grain": "One row per region outline per business date (a dated snapshot), keyed by BOUNDARY_ID.", "source": SRC_NE, "dated_by": "business_date",
            "frequency": "static", "due": "quarterly refresh", "example_id": "GEO-B-C-CA", "example_text": "Canada's 110m outline",
            "strip": [("Boundary", "BOUNDARY_ID", None), ("Level", "LEVEL", None), ("Detail", "DETAIL", None), ("Points", "POINT_COUNT", "amount0")],
            "promote": ["BOUNDARY_ID", "LEVEL", "REF_ID", "DETAIL", "POINT_COUNT"],
            "form": [("BOUNDARY_ID", "Boundary id", "id", "Identity"), ("LEVEL", "Level", "enum", "Identity")],
            "badge": "$.LEVEL + ' ' + $.DETAIL", "see_also": ["country", "admin1"], "patterns": {"BOUNDARY_ID": "^GEO-B-(C|A)-"},
            "enums": {"LEVEL": ["country", "admin1"], "DETAIL": ["110m", "50m", "10m"]}, "links": {}, "ranges": {"POINT_COUNT": (1, None)},
            "examples": {"BOUNDARY_ID": "GEO-B-C-CA", "LEVEL": "country", "DETAIL": "110m"}, "review": [],
        },
    },
    "bi": {"tables": [
        {"name": "geography_countries", "title": "Geography: countries", "description": "Countries with region, population and area.", "kind": "country",
         "columns": [("NAME", "string", None), ("COUNTRY_ISO2", "string", None), ("COUNTRY_ISO3", "string", None), ("REGION", "string", None), ("SUBREGION", "string", None),
                     ("CAPITAL", "string", None), ("CURRENCY_CODE", "string", None), ("POPULATION", "decimal", "amount0"), ("AREA_KM2", "decimal", "amount0")]},
        {"name": "geography_cities", "title": "Geography: cities", "description": "Cities with country, region and population.", "kind": "city",
         "columns": [("NAME", "string", None), ("COUNTRY_ISO2", "string", None), ("ADMIN1_ISO", "string", None), ("FEATURE_CODE", "string", None),
                     ("TIME_ZONE", "string", None), ("POPULATION", "decimal", "amount0")]}],
        "models": [
            {"name": "geography-countries", "title": "Places by country", "description": "Countries by region: count, population and area, as published.",
             "tables": [("countries", "geography_countries", "fact")],
             "measures": [("Countries", "count(countries)", None, "How many countries."),
                          ("Population (m)", "sum(countries.POPULATION) / 1000000", "price2", "Population in millions, as published by GeoNames."),
                          ("Area (km2)", "sum(countries.AREA_KM2)", "amount0", "Area in square kilometres, as published.")]},
            {"name": "geography-cities", "title": "Cities by country", "description": "Cities by country and region: count and population.",
             "tables": [("cities", "geography_cities", "fact")],
             "measures": [("Cities", "count(cities)", None, "How many cities."),
                          ("City population (m)", "sum(cities.POPULATION) / 1000000", "price2", "Population of the listed cities, millions.")]}]},
}

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    print("geography: content written")
