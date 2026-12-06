<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography

Countries, admin-1 regions, cities, postal areas and time zones: the **join keys of every map** and of every module that places
something somewhere. Add-on for any domain; has no screen of its own beyond a reference browser.

> **Status: planned (documents only).** Version `0.1.0` is the target of the first build. Nothing here is built.

## What it is

One small, public, slow-changing reference dataset and the map bindings that let Drishti Elements maps (world, US, Canada, all
admin-1) colour a region from any kind that carries a country or admin-1 key. Retail stores, energy hubs, insurance locations and
emissions all refer to it instead of carrying their own place names.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `geography`, domain `geography`: `country`, `admin1`, `city`, `postal-area`, `time-zone`, `boundary` |
| Mnemonics | `GEOC` country, `GEOA` admin-1, `GEOT` city, `GEOP` postal area, `GEOZ` time zone (planned, to be confirmed against the pack-code rules) |
| Map bindings | maps for Elements: which kind and column supply the region key for world, US, Canada and admin-1 maps; simplified boundaries |
| Lenses and homes | none of its own; a reference browser page only (a table plus a map) |
| BI models and reports | none; a small model "places by country" for tests and demos |
| Engines | none |
| Console parts | the reference browser (a grid and a map, built only from Drishti Elements) |
| Pivot presets | places by country and region; cities by population band |
| Knowledge | glossary (ISO 3166, admin-1, IANA time zone, centroid, bounding box); README per kind |

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements` ranges as in the framework's other modules); the delta
  connector; Elements maps (vendored, no CDN).
- **Other modules:** none required. `geography` is required by `retail-sales` and is optional for `energy-markets`,
  `it-operations`, and later `cat-exposure`, `supply-chain`, `climate-and-emissions`.

## Data sources

| Source | Gives | Licence (to be re-checked in the public-data audit) |
|---|---|---|
| Natural Earth | country and admin-1 boundaries, centroids | public domain |
| GeoNames | cities, postal codes, admin-1 names and codes | Creative Commons Attribution 4.0: attribution required in docs and in the module's `about` |
| IANA tz database | time zone names, offsets, rules | public domain |
| ISO 3166 code lists | the codes themselves (alpha-2, alpha-3, numeric, 3166-2) | codes are taken from the open sources above; the ISO standard text is not copied |

All public; none internal-only. No customer data. Synthetic data is not needed (the real reference set is small enough to commit).
Details, columns and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Into an application or the Shell: administrators install `geography-<version>.dmod` from a catalogue release; users activate it. See
[docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Pack, contracts, test data, refresh scripts | not started |
| Build order | first of the four (it unlocks nine other catalogue rows) |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares a `landing:` entry: the Sutra, route or Home that opens first for this module. Here: `landing: home:geography-reference   # the Reference browser`.
`module geography` (command line or the console's command box) and the UI module switcher open it. Both respect per-user activation and
entitlements: a user who has not activated the module, or is not entitled to it, is told so and nothing opens.
