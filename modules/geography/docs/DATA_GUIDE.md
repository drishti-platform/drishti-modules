<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography: data guide

> **Built in 0.1.0** (contracts, test data, refresh scripts, lake form, connector). The tables and columns below are the shipped contracts
> (`packs/geography/contracts/`), generated from these tables. General rules (JSONL then Delta then connector, `business_date` partition,
> as-of history, contract field attributes) are in [../../../docs/DATA_CONVENTIONS.md](../../../docs/DATA_CONVENTIONS.md) and are not repeated here.

**Domain folder:** `geography`. **Lake tables:** `geography.country`, `geography.admin1`, `geography.city`, `geography.postal-area`,
`geography.time-zone`, `geography.boundary`. All are **reference snapshots** (full set per refresh date), partitioned by `business_date`.
Cadence: **quarterly** for country, admin-1, boundary and time zone (IANA changes a few times a year, so the refresh also runs on a
new tz release); **monthly** for city and postal area (GeoNames updates continuously).

Presence: R required, O optional. Common columns on every table: `business_date`, `source`, `loaded_at` (see the conventions).

## country (key COUNTRY_ISO2; id `GEO-C-<ISO2>`)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| COUNTRY_ID | id | R | `GEO-C-` + ISO2 (pattern `^GEO-C-[A-Z]{2}$`) |
| COUNTRY_ISO2 | code | R | ISO 3166-1 alpha-2 (`^[A-Z]{2}$`); the join key of the whole platform |
| COUNTRY_ISO3 | code | R | alpha-3 (`^[A-Z]{3}$`) |
| ISO_NUMERIC | code | R | three-digit numeric, text with leading zeros |
| NAME | text | R | common English name |
| OFFICIAL_NAME | text | O | formal name |
| REGION | text | R | UN-style region (Africa, Americas, Asia, Europe, Oceania) |
| SUBREGION | text | O | for example Northern America |
| CAPITAL | text | O | capital city name |
| CAPITAL_CITY_ID | id | O | link to `city` |
| CURRENCY_CODE | code | O | ISO 4217 main currency (text only; no rates here) |
| PHONE_CODE | text | O | international dialling prefix |
| TZ_PRIMARY | text | O | link to `time-zone` (IANA name) |
| CENTROID_LAT, CENTROID_LON | amount (degrees) | R | label point for maps |
| BBOX | record | R | `{west, south, east, north}` in degrees |
| AREA_KM2 | amount | O | land plus water area as published |
| POPULATION | integer | O | as published by Natural Earth, for map scaling only |
| BOUNDARY_ID | geometry-ref | O | link to `boundary`; null for the small states Natural Earth does not draw at 110m |
| VALID_FROM, VALID_TO | date | O, O | validity of the code (a country that dissolves keeps its history); null when the source does not say, never invented |

## admin1 (key ADMIN1_ISO; id `GEO-A-<ISO 3166-2>`)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ADMIN1_ID | id | R | `GEO-A-` + code (`^GEO-A-[A-Z]{2}-[A-Z0-9]{1,3}$`) |
| ADMIN1_ISO | code | R | ISO 3166-2 (`US-NY`, `CA-ON`) |
| COUNTRY_ISO2 | code | R | link to `country` |
| NAME | text | R | name |
| TYPE | text | O | state, province, territory, region, county ... as published |
| CENTROID_LAT, CENTROID_LON | amount | R | label point |
| BBOX | record | R | as in country |
| BOUNDARY_ID | geometry-ref | R | link to `boundary` |
| VALID_FROM, VALID_TO | date | O, O | validity; null when the source does not say |

## city (key CITY_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CITY_ID | id | R | `GEO-T-<geonameid>` |
| GEONAME_ID | integer | R | the GeoNames id |
| NAME | text | R | name |
| ASCII_NAME | text | R | name without diacritics (for search) |
| COUNTRY_ISO2 | code | R | link to `country` |
| ADMIN1_ISO | code | O | link to `admin1` (GeoNames admin1 mapped to ISO 3166-2 where a mapping exists; null otherwise) |
| LAT, LON | amount | R | degrees, WGS 84 |
| POPULATION | integer | O | as published |
| FEATURE_CODE | code | R | GeoNames feature (PPLC capital, PPLA admin seat, PPL place) |
| TIME_ZONE | text | R | IANA name (link to `time-zone`) |
| ELEVATION_M | integer | O | metres |

## postal-area (key COUNTRY_ISO2 + POSTAL_CODE + PLACE_NAME)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| POSTAL_ID | id | R | `GEO-P-` + COUNTRY_ISO2 + `-` + code (+ `-` sequence when a code has several places) |
| COUNTRY_ISO2 | code | R | link |
| POSTAL_CODE | text | R | as written locally (pattern per country, kept in the contract `pattern` per country) |
| PLACE_NAME | text | R | |
| ADMIN1_ISO | code | O | link |
| LAT, LON | amount | O | representative point, degrees |
| ACCURACY | integer | O | GeoNames accuracy class 1 to 6 |

Large: only the countries named in the setting `postal-countries` are loaded.

## time-zone (key TZ_NAME)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TZ_NAME | text | R | IANA name (`America/Toronto`) |
| COUNTRY_ISO2_LIST | record list | R | countries that use it |
| STD_OFFSET_MIN | integer | R | standard offset from UTC in minutes |
| DST_OFFSET_MIN | integer | O | daylight offset when a rule exists |
| DST_RULE | text | O | summary of the current rule, for display |
| TZDB_VERSION | text | R | the tz database release the row came from |

## boundary (key BOUNDARY_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BOUNDARY_ID | id | R | `GEO-B-C-<ISO2>` or `GEO-B-A-<ISO 3166-2>` |
| LEVEL | code | R | `country` or `admin1` |
| REF_ID | id | R | the country or admin-1 id it draws |
| DETAIL | code | R | `110m`, `50m` or `10m` |
| GEOJSON | record | R | simplified geometry as a GeoJSON object (one row per region, so the table is kept small enough for the map layer) |
| POINT_COUNT | integer | R | vertices after simplification, for size checks |

## Keys, history and contracts

- **Business keys:** country `COUNTRY_ISO2`; admin1 `ADMIN1_ISO`; city `CITY_ID`; postal-area `POSTAL_ID`; time-zone `TZ_NAME`;
  boundary `BOUNDARY_ID`. A key is unique within one `business_date` snapshot.
- **History:** a snapshot per refresh date; a code that changes (a country rename, a region merger) keeps its old row with
  `VALID_TO` set and gets a new row; as-of queries pick the snapshot on or before the date asked.
- **Contracts** (planned `contracts/<kind>.contract.yaml`, class `fundamental`, `cadence.frequency` quarterly or monthly as above):
  presence and pattern as in the tables; latitude between -90 and 90, longitude between -180 and 180; every `COUNTRY_ISO2` of
  admin1, city and postal-area must exist in `country` (a relationship check, reported, not silently dropped).

## Joins to other modules' kinds

| Kind in another module | Column | Joins to |
|---|---|---|
| retail-sales `store` | COUNTRY_ISO2, ADMIN1_ISO, CITY_ID | country, admin1, city |
| energy-markets `energy-hub`, `power-load` | COUNTRY_ISO2, ADMIN1_ISO, TZ_NAME | country, admin1, time-zone |
| it-operations `host` | REGION (cloud region name) maps to a country through a small mapping table in the module (not here) | country |
| later: cat-exposure, supply-chain, climate-and-emissions | COUNTRY_ISO2, ADMIN1_ISO, POSTAL_ID | country, admin1, postal-area |

## Sources and refresh

| Source script (built, `tools/`) | Output kinds | Cadence | Terms |
|---|---|---|---|
| `refresh_natural_earth.py` | country (names, codes, capitals, phone codes, currencies, areas from GeoNames `countryInfo`; label points and boxes from Natural Earth), admin1, boundary | quarterly | Natural Earth public domain; GeoNames CC BY 4.0, attribute |
| `refresh_geonames.py` | city, postal-area | monthly | CC BY 4.0, attribute |
| `refresh_tzdb.py` | time-zone (from the machine's tz database: `zone.tab`, `tzdata.zi`, Python `zoneinfo`) | quarterly and on a new tz release | public domain |

Settings of the scripts: `--cache` or `DRISHTI_GEO_CACHE` (downloads), `--out` or `DRISHTI_GEO_OUT` (test-data folder), `--date`; geonames
`--min-population` (default 15000), `--postal CA,GB`, `--postal-max`; Natural Earth `--detail-admin1`; base addresses
`DRISHTI_GEO_NE_BASE`, `DRISHTI_GEO_GN_BASE`, `DRISHTI_GEO_GN_ZIP_BASE`.

## Loading

1. Each script writes `<test-data folder>/geography/<kind>/<YYYY-MM-DD>.jsonl.gz` (one dated file per refresh); the module ships them in
   `${module.dir}/data/testdata/geography/<kind>/`.
2. `python tools/drishti.py geography build --lake <lake name> --lake-root <folder>` loads them into Delta tables `geography.<kind>`
   (it runs the framework's `lake build` per kind and date; `geography verify` checks keys and system columns first).
3. The pack's delta connector `geography-store` (declared in `pack.yaml`, enabled by the lake switch) serves the tables; tests run with the
   demo connector off.

Example line (`country`, from the shipped file):

```json
{"COUNTRY_ID":"GEO-C-CA","COUNTRY_ISO2":"CA","COUNTRY_ISO3":"CAN","ISO_NUMERIC":"124","NAME":"Canada","CAPITAL":"Ottawa","CURRENCY_CODE":"CAD","PHONE_CODE":"1","TZ_PRIMARY":"America/St_Johns","AREA_KM2":9984670.0,"POPULATION":41651653,"VALID_FROM":null,"VALID_TO":null,"CAPITAL_CITY_ID":"GEO-T-6094817","OFFICIAL_NAME":"Canada","REGION":"Americas","SUBREGION":"Northern America","CENTROID_LAT":60.324287,"CENTROID_LON":-101.9107,"BBOX":{"west":-140.99778,"south":41.675105,"east":-52.648099,"north":83.23324},"BOUNDARY_ID":"GEO-B-C-CA","business_date":"2026-12-06","source":"natural-earth+geonames"}
```

## Sample data and public versus internal

| Kind | Committed rows (0.1.0) | Notes |
|---|---|---|
| country | 245 | every GeoNames country that has a Natural Earth label point or a capital |
| admin1 | 293 | the countries of Natural Earth's 50m admin-1 file (RU, US, IN, ID, CN, BR, CA, ZA, AU); other countries come from the 10m set, fetched |
| city | 3,194 | population of 200,000 or more, plus every capital; the default `--min-population 15000` gives about 26,000 |
| postal-area | 4,157 | the first 2,500 rows each of CA and GB; fuller sets are fetched |
| time-zone | 418 | the zones of `zone.tab` |
| boundary | 468 | 177 country outlines at 110m, 291 admin-1 outlines at 50m, coordinates rounded to three decimals |

Every committed table is under 10,000 rows. All of it is **public**: nothing is internal-only and nothing is synthetic. The ISO 3166-2 code
of a city's region is filled only where Natural Earth names the GeoNames region (about 40 percent of the sample); otherwise it is null.
