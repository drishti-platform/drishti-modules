---
module: climate_and_emissions
title: Climate and emissions
domain: climate
version: 0.1.3
summary: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate_and_emissions

Emissions by country, sector and facility, hazard indicators by place, and the **scope 1, 2 and 3 and financed emissions a company or
bank supplies**: one climate dataset joined to the maps. Shell module (useful alone) and an add-on for banking and insurance.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

Public inventories (country and sector totals, facility-level estimates) and public hazard indices sit beside the emissions a
customer reports. Drishti **adds up, compares and maps** these figures. **It never models or estimates emissions:** every tonne, every
attribution factor and every data-quality score is **shown as supplied**; a figure that was not supplied is shown as missing, with the
data and attributes that were not found.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `climate`, domain `climate`: `emission-country`, `emission-asset`, `hazard-zone`, `corporate-emission`, `financed-emission` |
| Mnemonics | `CLEC`, `CLEA`, `CLHZ`, `CLCO`, `CLFE` |
| Lens and home | lens `Climate`; home `climate_and_emissions` (the landing page): emissions map, top sectors, hazard map, financed-emissions table |
| BI | model `climate` (country and sector emissions, hazard by region, corporate and financed emissions by sector and portfolio) in `tables/climate/` |
| Map boards | emissions by country and by admin-1, hazard rating by region, assets as points (maps from `geography` keys) |
| Console parts | menu `Climate`, landing page, knowledge pages and glossary (scope 1/2/3, CO2e, GWP as supplied, PCAF score, attribution factor) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps and charts (vendored).
- **Required modules:** `geography` (country, admin-1 and time-zone keys; every map).
- **Optional modules:** `reference_data` (parties: the `PARTY_ID` of corporate and financed emissions links to it); `economics` (GDP and population columns for intensity shown beside emissions).
- **Use:** **Shell** (alone, with `geography`) and **Add-on** to `banking` (financed emissions of a credit book) and to `insurance` / `cat_exposure` (hazard zones of insured locations).

## Data sources

| Source | Gives | Licence (check the source's current terms) |
|---|---|---|
| EDGAR (JRC / PBL) | country and sector emissions by gas and year | free for use with attribution (re-check) |
| Climate TRACE | facility and asset-level emissions estimates, by sector | CC BY 4.0 (re-check) |
| INFORM Risk, ND-GAIN | country-level hazard and vulnerability indices | open with attribution (re-check) |
| Customer files | corporate scope 1 to 3 and financed emissions | customer data: never committed |
| Seeded generator | synthetic corporate and financed emissions for demos | synthetic |

Public figures are shown with their source and year. Details, columns, cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `climate_and_emissions-<version>.dmod` from a catalogue release (`geography` comes with it); users activate it.
See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built** (packs into a .dmod) |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built** |
| Real public data, refresh scripts | not started |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CLEC`, `CLEA`, `CLHZ`, `CLCO`, `CLFE` |
| CLI group | `python tools/drishti.py climate_and_emissions <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page

`module.yaml` declares `landing: home:climate_and_emissions   # emissions map and hazard map`. `module climate_and_emissions` and the UI module
switcher open it, respecting per-user activation and entitlements.

The framework reads `landing:` and checks it (conformance C17). The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
