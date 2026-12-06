---
module: geography
title: geography
domain: geography
version: 0.1.0
summary: Countries, admin-1 regions, cities, postal areas and time zones: the join keys of every map
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography

Countries, admin-1 regions, cities, postal areas and time zones: the **join keys of every map** and of every module that places
something somewhere. Add-on for any domain; no screen of its own beyond a reference Home.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** Below, **built** means the file exists in this
> folder, parses and the data loads; **planned** means designed in the documents and not yet built. Nothing here has run on a
> server yet: conformance C1 to C14 and the install on a running server belong to the testing phase.

## What it is

One small, public, slow-changing reference dataset and the bindings that let Drishti Elements maps (world, US, Canada, admin-1)
colour a region from any kind that carries a country or admin-1 key. Retail stores, energy hubs, insurance locations and emissions
refer to it instead of carrying their own place names. It shows what the sources publish; it values and forecasts nothing.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `geography`, domain `geography`: `country`, `admin1`, `city`, `postal-area`, `time-zone`, `boundary` (`packs/geography/`) | built |
| Contracts | one `contracts/<kind>.contract.yaml` per kind, class `fundamental`, with validation rules | built |
| Sutras | one record page per kind (`sutras/<kind>.v1.sutra.yaml`) | built |
| Mnemonics | `GEOC` country, `GEOA` admin-1, `GEOT` city, `GEOP` postal area, `GEOZ` time zone, `GEOB` boundary | built |
| Lake | the named lake form `lakes/geo.yaml` (tables only, no location); the delta connector `geography-store` | built |
| Test data | real public data as JSONL.gz in `data/testdata/geography/<kind>/` (below) | built |
| Refresh scripts | `tools/refresh_natural_earth.py`, `tools/refresh_geonames.py`, `tools/refresh_tzdb.py` (build-time, one per source) | built |
| BI | tables and models in `bi/tables/geography/`: "Places by country", "Cities by country" | built |
| Pivot presets | `GEOPLACES`, `GEOCITIES` in `console/pivot-presets.yaml` | built (pivot source names confirmed at install) |
| Lens and Home | lens `lenses/geography.yaml`; Home `geography-reference` (`homes/`): table freshness, loads, what needs you | built (platform panels only) |
| Console | routes, menu, Home cards in `console/plugin.yaml`; knowledge page and glossary in `docs/knowledge/` | built |
| CLI | command group `geography` (`cli/geography_cli.py`) | built |
| Reference browser (grid plus map), Elements map bindings, simplified-boundary layer | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `GEOC`, `GEOA`, `GEOT`, `GEOP`, `GEOZ`, `GEOB` | `GEOC CA`, `GEOA US-NY`, `GEOT GEO-T-6167865`, `GEOZ America/Toronto`, `GEOB GEO-B-C-CA` |
| Pivot words | `GEOPLACES`, `GEOCITIES` | `GEOPLACES BY REGION` |
| CLI group (`cli:` in `module.yaml`) | `geography kinds`, `lookup`, `build`, `verify` | `python tools/drishti.py geography lookup country GEO-C-CA` |
| Rachana | no function of its own; a kind joins by key | `join <your-kind> to geography.country on COUNTRY_ISO2` (grammar as the framework allows) |
| API (console proxy, `console/plugin.yaml`) | `GET /m/geography/api/<kind>/{id}` forwarded to the framework's `/api/v1/views/<kind>/{id}`; the module adds no server part | `/m/geography/api/country/GEO-C-CA` |
| GenUI / MCP tools | none of its own; the framework's generic record tools read these kinds | |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`; the module's parent is `drishti-module-parent`), the delta connector, Elements maps.
- **Other modules:** none required. Required by `retail-sales`; optional for `energy-markets`, `it-operations` and later modules.

## Data and licences

| Source | Gives | Licence (to be re-checked in the public-data audit) |
|---|---|---|
| Natural Earth | country shapes and label points, admin-1 regions at 50m | public domain |
| GeoNames | country attributes, cities, postal areas, admin-1 names | Creative Commons Attribution 4.0: **attribute GeoNames (geonames.org)** |
| IANA tz database | time zone names, offsets | public domain |

All public; none internal-only; no customer data; nothing synthetic. The committed sample is under 10,000 rows per table:
country 245, admin-1 293 (the countries of Natural Earth's 50m admin-1 file), city 3,194 (population of 200,000 or more, plus every
capital), postal-area 4,157 (the first 2,500 rows of CA and GB), time-zone 418, boundary 468 (110m countries, 50m admin-1). Fuller
sets are fetched by the refresh scripts. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators into an application or the Shell from a catalogue release and activated per user
([docs/GUIDE.md](docs/GUIDE.md)). Built from this folder with `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; the generated
content is rewritten by `python modules/geography/tools/build_content.py` (the specification is in that file, the field tables are the DATA_GUIDE's).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary | built |
| Test data (JSONL.gz) and refresh scripts | built; loadable to Delta with `geography build` |
| Conformance C1 to C14, install and run on a server, browser tests | not yet run (testing phase) |
| Reference browser, map bindings | planned |

## Landing page

`module.yaml` declares `landing: home:geography-reference` (the Reference Home). `module geography` (command line or command box) and the
UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module
is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it.
