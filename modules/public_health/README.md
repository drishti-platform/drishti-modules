---
module: public_health
title: Public health
domain: phealth
version: 0.1.2
summary: Public indicators (WHO and CDC style open data), disease surveillance counts and vaccination coverage, joined to geography
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public_health

Public indicators (who and cdc style open data), disease surveillance counts and vaccination coverage, joined to geography. Add-on: needs another module (see Dependencies).

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

Open public health data in one shape: indicator definitions and values by country and year, weekly disease counts by region, and vaccination coverage. Everything is aggregate and public; it adds health context to maps and to the operational modules.

**Shell versus add-on:** **Add-on** (`use: add-on`). It is only useful with `geography` installed; activating it activates what it requires.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `public_health`, domain `phealth`: `indicator`, `indicator-value`, `surveillance-count`, `vaccination` |
| Mnemonics | `PHIN` indicator, `PHIV` indicator value, `PHSC` surveillance count, `PHVC` vaccination coverage |
| Lenses and homes | lens `Health`; home `phealth-overview` (indicator map, disease trend, coverage by region) |
| BI models and reports | model `phealth-overview`; reports "Indicator by country", "Weekly cases by region" |
| Map bindings | indicator values and surveillance counts colour the geography maps by `COUNTRY_ISO2` and `ADMIN1_ISO` |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `PHIN`, `PHIV`, `PHSC`, `PHVC` |
| Pivot words | `PHCASE`, `PHCOV` |
| CLI group | `python tools/drishti.py public_health <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/public_health/api/<kind>/{id}` |
| Calc functions | `rate_per_100k`, `change_pct` |
| GenUI / MCP tools | `phealth_indicator`, `phealth_cases` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `rate_per_100k` | `cases, population` | cases per 100,000 people: cases / population * 100000; the population comes from the caller or an indicator; null when it is zero or either is missing | `rate_per_100k(CASES, population)` | `rate_per_100k(50, 200000) = 25` |
| `change_pct` | `value, previous` | relative change between two supplied values, in percent: (value - previous) / previous * 100; null when previous is zero or either is missing | `change_pct(VALUE, previous)` | `change_pct(110, 100) = 10` |

| Tool | What | Kinds |
|---|---|---|
| `phealth_indicator` | an indicator by country and period |  |
| `phealth_cases` | weekly counts of a disease by region |  |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: `geography`; optional: none. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (check the source's current terms) |
|---|---|---|
| WHO Global Health Observatory OData API | indicator definitions and values by country and year | CC BY-NC-SA 3.0 IGO: attribution, non-commercial, share-alike. **Internal demos only** until the terms are cleared for external or client use |
| CDC open data (data.cdc.gov) | US surveillance counts, vaccination coverage | US government data, generally public domain; each dataset's licence field must be read in the audit |
| Our World in Data vaccination series, optional | vaccination coverage | CC BY 4.0 for most series; attribution; re-check |
| Synthetic generator (seeded) | a small stand-in so demos run offline and WHO data stays out of shipped bundles | generated |

## Sensitive data

Aggregate public data only; no individual-level data of any kind. Small counts (below 5) in a source are kept as published and flagged in `SUPPRESSED`; the module never tries to reconstruct a suppressed figure. The WHO licence is the only access concern (non-commercial): WHO-sourced rows carry `source=who-gho` so a bundle can exclude them.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `public_health-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | built |

## Landing page

`module.yaml` declares `landing: home:public_health`. `module public_health` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
