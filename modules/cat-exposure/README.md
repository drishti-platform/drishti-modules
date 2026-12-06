---
module: cat-exposure
title: Catastrophe exposure
domain: cat
version: 0.1.0
summary: Insured locations by peril zone on maps, accumulation against capacity, and model losses shown as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat-exposure

Insured locations placed in the peril zones a hazard-data provider supplies, the accumulation of insured values by zone against capacity, the events, and the losses a catastrophe model produced elsewhere. **The module does not model catastrophes.** Hazard classes, zone assignments and model losses are as the providers and the model supplied them; the module shows, explains and routes.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models, an add-on of `insurance` and `geography`. Locations carry coordinates and country and region codes that join to geography; zones carry a reference to a geography boundary; the accumulation is a plain sum of supplied insured values by zone, shown beside capacity. Map boards are planned (Elements maps); until they are built the kinds and BI work as tables and pivots. `cat_utilisation` and `cat_tiv_share` (calc) are plain arithmetic.

## Safety rules

- **Hazard classes and model losses are as supplied.** The module does not model hazards or losses.
- **The accumulation is a plain sum** of supplied insured values by zone.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `cat-exposure`, domain `cat`: `cat-location`, `cat-peril-zone`, `cat-location-zone`, `cat-accumulation`, `cat-model-loss`, `cat-event` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/cat-exposure/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `CATLC`, `CATZN`, `CATLZ`, `CATAC`, `CATML`, `CATEV` | built |
| Lake | the named lake form `lakes/cat.yaml`; the delta connector `cat-exposure-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/cat/<kind>/<kind>.<date>.jsonl.gz`), 1,174 rows, seeded generator `tools/gen_cat_exposure_sample.py` | built |
| Lens and Home | lens `lenses/cat-exposure.yaml`; Home `cat` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/cat/`; models "Location schedule", "Zone accumulation", "Model loss review" | built |
| Pivot presets | `CATACP` accumulation by peril, `CATLCP` locations by region and occupancy, `CATMLP` model loss by peril and return period | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `cat-exposure` (`cli/cat_exposure_cli.py`) | built |
| Calc functions | `cat_utilisation`, `cat_tiv_share`, `cat_headroom` (Java `FunctionProvider` in `java/cat-exposure/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `CATLC`, `CATZN`, `CATLZ`, `CATAC`, `CATML`, `CATEV` | `CATLC CLC-00001` |
| Pivot words | `CATACP`, `CATLCP`, `CATMLP` | `CATACP BY PERIL` |
| CLI group (`cli:` in `module.yaml`) | `cat-exposure kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py cat-exposure verify` |
| Calc functions | `cat_utilisation`, `cat_tiv_share`, `cat_headroom` | `cat_utilisation(TIV_USD, CAPACITY_USD)` |
| API (console proxy) | `GET /m/cat-exposure/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/cat-exposure/api/cat-location/CLC-00001` |
| GenUI / MCP tools | `cat_location_view`, `cat_accumulation`, `cat_model_losses` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `cat_utilisation` | `accumulation, capacity` | accumulation over capacity, in percent; null when capacity is zero or either is missing | `cat_utilisation(TIV_USD, CAPACITY_USD)` | `cat_utilisation(750, 1000) = 75` |
| `cat_tiv_share` | `zone_tiv, total_tiv` | a zone's share of the total insured value, in percent; null when the total is zero or either is missing | `cat_tiv_share(TIV_USD, TOTAL_TIV_USD)` | `cat_tiv_share(250, 1000) = 25` |
| `cat_headroom` | `capacity, accumulation` | capacity minus accumulation (negative when over); null when either is missing | `cat_headroom(CAPACITY_USD, TIV_USD)` | `cat_headroom(1000, 750) = 250` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** `insurance` (policies and exposures a location belongs to) and `geography` (countries, regions and the boundaries zones refer to).
- **Optional modules:** `climate-and-emissions` (hazard zones from public climate data can be added as zones); without it nothing is lost.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_cat_exposure_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The policy and exposure system, the hazard-data provider's zones and the catastrophe model's result files (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): cat-location 320; cat-peril-zone 114; cat-location-zone 600; cat-accumulation 114; cat-model-loss 20; cat-event 6. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/cat-exposure/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`, with the `insurance` and `geography` packages beside it); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:cat` (the Catastrophe exposure Home). `module cat-exposure` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
