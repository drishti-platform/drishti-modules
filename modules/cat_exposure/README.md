---
module: cat_exposure
title: Catastrophe exposure
domain: cat
version: 0.1.2
summary: Insured locations by peril zone on maps, accumulation against capacity, and model losses shown as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat_exposure

Insured locations placed in the peril zones a hazard-data provider supplies, the accumulation of insured values by zone against capacity, the events, and the losses a catastrophe model produced elsewhere. **The module does not model catastrophes.** Hazard classes, zone assignments and model losses are as the providers and the model supplied them; the module shows, explains and routes.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models, an add-on of `insurance` and `geography`. Locations carry coordinates and country and region codes that join to geography; zones carry a reference to a geography boundary; the accumulation is a plain sum of supplied insured values by zone, shown beside capacity. Map boards are planned (Elements maps); until they are built the kinds and BI work as tables and pivots. `cat_utilisation` and `cat_tiv_share` (calc) are plain arithmetic.

## Safety rules

- **Hazard classes and model losses are as supplied.** The module does not model hazards or losses.
- **The accumulation is a plain sum** of supplied insured values by zone.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `cat_exposure`, domain `cat`: `cat-location`, `cat-peril-zone`, `cat-location-zone`, `cat-accumulation`, `cat-model-loss`, `cat-event` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/cat_exposure/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `CATLC`, `CATZN`, `CATLZ`, `CATAC`, `CATML`, `CATEV` | built |
| Lake | the named lake form `lakes/cat.yaml`; the delta connector `cat_exposure_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/cat/<kind>/<kind>.<date>.jsonl.gz`), 1,174 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/cat_exposure.yaml`; Home `cat_exposure` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/cat/`; models "Location schedule", "Zone accumulation", "Model loss review" | built |
| Pivot presets | `CATACP` accumulation by peril, `CATLCP` locations by region and occupancy, `CATMLP` model loss by peril and return period | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `cat_exposure` (`cli/cat_exposure_cli.py`) | built |
| Calc functions | `cat_utilisation`, `cat_tiv_share`, `cat_headroom` (Java `FunctionProvider` in `java/cat_exposure/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CATLC`, `CATZN`, `CATLZ`, `CATAC`, `CATML`, `CATEV` |
| Pivot words | `CATACP`, `CATLCP`, `CATMLP` |
| CLI group | `python tools/drishti.py cat_exposure <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/cat_exposure/api/<kind>/{id}` |
| Calc functions | `cat_utilisation`, `cat_tiv_share`, `cat_headroom` |
| GenUI / MCP tools | `cat_location_view`, `cat_accumulation`, `cat_model_losses` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `cat_utilisation` | `accumulation, capacity` | accumulation over capacity, in percent; null when capacity is zero or either is missing | `cat_utilisation(TIV_USD, CAPACITY_USD)` | `cat_utilisation(750, 1000) = 75` |
| `cat_tiv_share` | `zone_tiv, total_tiv` | a zone's share of the total insured value, in percent; null when the total is zero or either is missing | `cat_tiv_share(TIV_USD, TOTAL_TIV_USD)` | `cat_tiv_share(250, 1000) = 25` |
| `cat_headroom` | `capacity, accumulation` | capacity minus accumulation (negative when over); null when either is missing | `cat_headroom(CAPACITY_USD, TIV_USD)` | `cat_headroom(1000, 750) = 250` |

| Tool | What | Kinds |
|---|---|---|
| `cat_location_view` | a location with its zone assignments | `cat-location`, `cat-location-zone`, `cat-peril-zone` |
| `cat_accumulation` | accumulation against capacity by zone | `cat-accumulation`, `cat-peril-zone` |
| `cat_model_losses` | model losses as supplied | `cat-model-loss`, `cat-event` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** `insurance` (policies and exposures a location belongs to) and `geography` (countries, regions and the boundaries zones refer to).
- **Optional modules:** `climate_and_emissions` (hazard zones from public climate data can be added as zones); without it nothing is lost.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The policy and exposure system, the hazard-data provider's zones and the catastrophe model's result files (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): cat-location 320; cat-peril-zone 114; cat-location-zone 600; cat-accumulation 114; cat-model-loss 20; cat-event 6. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/cat_exposure/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:cat_exposure` (the Catastrophe exposure Home). `module cat_exposure` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
