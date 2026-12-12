<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. Locations come from your app's
> `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME`, and folders you name yourself.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (never installed into by this module), and a lake root
declared in your `.ini`:

```ini
[lake.geo]
root = ${site.dir}/lakes/geography
```

## 2. Install

**In the UI (Shell or app):** Admin, Modules, "Available" tab, pick the catalogue release, select `geography`, Install. Installed for the
whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module add geography-0.1.0.dmod --reason "add geography"
python tools/drishti.py module list
```

An application that always needs it lists `geography` in its distribution file and lock file instead.

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, geography, Roles). Each entitled user then switches it on in their module list.
It appears as the Geography Home and as the region source of maps in other modules.

## 4. Load the data

The module ships its test data (real public data, JSONL.gz). Load it into the named lake as Delta tables:

```
python tools/drishti.py geography verify                                     # keys present and unique, business_date and source set
python tools/drishti.py geography build --lake <lake folder>  # JSONL -> Delta, one table per kind
python tools/drishti.py geography build --lake geo --only country --dry-run   # print the lake build commands only
```

`build` runs the framework's `drishti.py lake build` once per kind and date (`--new-table --domain geography --as-of <file date> --mode overwrite-dates`).
The pack's delta connector `geography_store` then serves the tables; run with the demo connector off.

To refresh from the sources (build-time scripts in the module's `tools/` folder, run from a checkout of this repository):

```
export DRISHTI_GEO_CACHE=<download folder>        # where downloads are kept; no fixed folder
python tools/refresh_natural_earth.py --out <test-data folder>                       # country, admin1, boundary
python tools/refresh_geonames.py --out <test-data folder> --min-population 15000 --postal US,CA,GB,DE,FR,AU   # city, postal-area
python tools/refresh_tzdb.py --out <test-data folder>                                # time-zone
```

Each writes `<out>/geography/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`. The postal-area set is large: name only the countries you need.

## 5. Use it

**In the UI.** Open the Geography Home (module switcher, or `module geography` in the command box): table freshness, recent loads and anything that
needs you. A kind opens as a record page from its command word or from a link in another module. The grid-plus-map **Reference
browser** is **planned** (0.2.0).

**Command words** (COMMANDS section) open one record. **BI:** the models "Places by country" and "Cities by country" (`bi/tables/geography/`)
and the pivot presets `GEOPLACES` and `GEOCITIES`.

## 6. Configure

Version 0.1.0 has no settings of its own beyond the app's lake section and the refresh scripts' arguments (`--min-population`,
`--postal`, `--detail-admin1`). A `[module.geography]` section (postal countries, city threshold, boundary detail) is **planned** with
the framework's module settings schema.

## 7. Screens it adds

| Screen | State |
|---|---|
| Geography Home (`home:geography`) | built |
| Record page per kind (`GEOC`, `GEOA`, `GEOT`, `GEOP`, `GEOZ`, `GEOB`) | built |
| Reference browser (grid and map, as-of date picker) | planned |
| Map bindings (Admin, read only) | planned |

## 8. Troubleshooting

If a page says "geography.country not found for date ...", the lake is not bound or no snapshot exists on or before that date: run
`geography verify`, then check the data binding of the module in Admin. The module never invents places; a missing region is reported as
missing. A country without a boundary (a small state not drawn at 110m) shows its label point and no outline.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `GEOC <ISO2 or id>` | a country | `GEOC CA` or `GEOC GEO-C-CA` |
| `GEOA <ISO 3166-2 or id>` | an admin-1 region | `GEOA US-NY` |
| `GEOT <id>` | a city | `GEOT GEO-T-6167865` |
| `GEOP <id>` | a postal area | `GEOP GEO-P-CA-M5V` |
| `GEOZ <IANA name>` | a time zone | `GEOZ America/Toronto` |
| `GEOB <id>` | a boundary outline | `GEOB GEO-B-C-CA` |
| `GEOPLACES`, `GEOCITIES` | the pivot presets | `GEOPLACES BY REGION` |

From the command line the framework's generic reader lists a kind: `python tools/drishti.py cmd GEOC --filter "REGION=Europe"`,
`cmd GEOA --filter "COUNTRY_ISO2=CA"`, `cmd GEOT --filter "COUNTRY_ISO2=US,POPULATION>1000000"`.

**CLI group `geography`** (declared by `cli:` in `module.yaml`):

```
python tools/drishti.py geography kinds                                  # kinds, words and keys
python tools/drishti.py geography lookup country GEO-C-CA --json         # one record, as you (a running server)
python tools/drishti.py geography build --lake <folder>  # load the test data
python tools/drishti.py geography verify --only city                     # check the test data
```

**Rachana:** a join to a country by its ISO2 key: `join <your-kind> to geography.country on COUNTRY_ISO2`. The module defines no Rachana,
pivot or calc function of its own.

**API** (the console proxy rules in `console/plugin.yaml`; the module has no server part, so they reach the framework's generic record API):

```
GET /m/geography/api/country/{id}      ->  /api/v1/views/country/{id}
GET /m/geography/api/admin1/{id}       GET /m/geography/api/city/{id}       GET /m/geography/api/postal-area/{id}
GET /m/geography/api/time-zone/{id}    GET /m/geography/api/boundary/{id}
```

**GenUI and MCP tools:** none of its own. A tool pack that reads kinds generically (the Rachana tool pack) reads these kinds by
their names (`country`, `admin1`, `city`, `postal-area`, `time-zone`, `boundary`).

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page

`module.yaml` carries `landing: home:geography`. To open it:

- **UI:** pick `geography` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module geography`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module geography` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything. The framework reads `landing:` and checks it (conformance C17).
