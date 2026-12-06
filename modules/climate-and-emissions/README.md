<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate-and-emissions

Emissions by country, sector and facility, hazard indicators by place, and the **scope 1, 2 and 3 and financed emissions a company or
bank supplies**: one climate dataset joined to the maps. Shell module (useful alone) and an add-on for banking and insurance.

> **Status: planned (documents only).** Version `0.1.0` is the target of the first build. Nothing here is built until the status table says so.

## What it is

Public inventories (country and sector totals, facility-level estimates) and public hazard indices sit beside the emissions a
customer reports. Drishti **adds up, compares and maps** these figures. **It never models or estimates emissions:** every tonne, every
attribution factor and every data-quality score is **shown as supplied**; a figure that was not supplied is shown as missing, with the
data and attributes that were not found.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `climate`, domain `climate`: `emission-country`, `emission-asset`, `hazard-zone`, `corporate-emission`, `financed-emission` |
| Mnemonics | `CLEC`, `CLEA`, `CLHZ`, `CLCO`, `CLFE` (planned, to be confirmed against the pack-code rules) |
| Lens and home | lens `Climate`; home `climate-overview` (the landing page): emissions map, top sectors, hazard map, financed-emissions table |
| BI | model `climate` (country and sector emissions, hazard by region, corporate and financed emissions by sector and portfolio) in `bi/tables/climate/` |
| Map boards | emissions by country and by admin-1, hazard rating by region, assets as points (maps from `geography` keys) |
| Console parts | menu `Climate`, landing page, knowledge pages and glossary (scope 1/2/3, CO2e, GWP as supplied, PCAF score, attribution factor) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps and charts (vendored).
- **Required modules:** `geography` (country, admin-1 and time-zone keys; every map).
- **Optional modules:** `reference-data` (parties: the `PARTY_ID` of corporate and financed emissions links to it); `economics` (GDP and population columns for intensity shown beside emissions).
- **Use:** **Shell** (alone, with `geography`) and **Add-on** to `banking` (financed emissions of a credit book) and to `insurance` / `cat-exposure` (hazard zones of insured locations).

## Data sources

| Source | Gives | Licence (owner's understanding; re-check in the public-data audit) |
|---|---|---|
| EDGAR (JRC / PBL) | country and sector emissions by gas and year | free for use with attribution (re-check) |
| Climate TRACE | facility and asset-level emissions estimates, by sector | CC BY 4.0 (re-check) |
| INFORM Risk, ND-GAIN | country-level hazard and vulnerability indices | open with attribution (re-check) |
| Customer files | corporate scope 1 to 3 and financed emissions | customer data: never committed |
| Seeded generator | synthetic corporate and financed emissions for demos | synthetic |

Public figures are shown with their source and year. Details, columns, cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `climate-and-emissions-<version>.dmod` from a catalogue release (`geography` comes with it); users activate it.
See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Maven project, `module.yaml`, pack, contracts, generator, sample JSONL | planned (code step of batch 2) |
| BI, lens, home, console parts | planned (code step of batch 2) |
| Real public data, refresh scripts | not started |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:climate-overview   # emissions map and hazard map`. `module climate-and-emissions` and the UI module
switcher open it, respecting per-user activation and entitlements.
