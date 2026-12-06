---
module: climate-and-emissions
title: Climate and emissions
domain: climate
version: 0.1.0
summary: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
---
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

> **Status: built as code, not released.** Version `0.1.0`: documents and code are written, packaged and checked by conformance C1 to C15 (all pass); nothing is tested against a running server and the Home panels are unverified. Items marked planned below are still to do.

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
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Real public data, refresh scripts | not started |

<!-- commands:begin -->
## Commands

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `CLEC` | `emission-country` | Country emissions: Emissions of one country, sector, gas and year as published by an inventory. |
| `CLEA` | `emission-asset` | Facility emissions: Emissions of one facility, month and gas as estimated by the source; shown as supplied. |
| `CLHZ` | `hazard-zone` | Hazard zone: A hazard rating of a country or region for one peril, scenario and horizon, as published by an index. |
| `CLCO` | `corporate-emission` | Corporate emissions: Emissions a company reports for one year and scope, as supplied. |
| `CLFE` | `financed-emission` | Financed emissions: Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here. |
| `CLM` | pack | the pack overview |

Examples: `CLEC`, `CLEA where SECTOR = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py climate-and-emissions kinds
python tools/drishti.py climate-and-emissions lookup emission-country <id>
python tools/drishti.py climate-and-emissions verify
python tools/drishti.py climate-and-emissions build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join emission-country to climate.emission-asset on EC_ID` where a link exists.
- Pivot: the BI model `climate-and-emissions` (`bi/tables/climate/`) gives sums and counts such as `Country emissions · Emissions kt`, `Facility emissions · Facility emissions t`, `Hazard zone · Max rating`, `Corporate emissions · Reported tCO2e`, `Financed emissions · Financed tCO2e`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `climate-and-emissions`). Its data is read through the framework's `GET /api/v1/search?q=CLEC` and `GET /api/v1/views/emission-country/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:climate-overview   # emissions map and hazard map`. `module climate-and-emissions` and the UI module
switcher open it, respecting per-user activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it. The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.
