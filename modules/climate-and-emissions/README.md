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
| Mnemonics | `CLEC`, `CLEA`, `CLHZ`, `CLCO`, `CLFE` |
| Lens and home | lens `Climate`; home `climate-and-emissions` (the landing page): emissions map, top sectors, hazard map, financed-emissions table |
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
| README, GUIDE, DATA_GUIDE | written |
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Real public data, refresh scripts | not started |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CLEC`, `CLEA`, `CLHZ`, `CLCO`, `CLFE` |
| CLI group | `python tools/drishti.py climate-and-emissions <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:climate-and-emissions   # emissions map and hazard map`. `module climate-and-emissions` and the UI module
switcher open it, respecting per-user activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it. The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.
