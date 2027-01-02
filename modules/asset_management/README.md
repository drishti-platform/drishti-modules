---
module: asset_management
title: Asset management
domain: assets
version: 0.1.3
summary: Funds, benchmarks, holdings, exposure breakdowns, look-through, NAV and performance as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset_management

Funds and benchmarks, their holdings and constituents, exposure breakdowns by sector, country and asset class, look-through from funds that hold funds, NAV and performance. **The module does not price, calculate performance or compute NAV.** Market values, NAVs and returns are as fund accounting, the index provider and the performance system supplied them.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of eight kinds with a lens, a Home and BI models. A reader moves from a fund to its holdings, its exposure breakdowns, its benchmark and constituents, its parent or underlying funds (look-through) and its NAV and performance history. `am_active_weight` and `am_active_return` (calc) are plain arithmetic for a comparison. Fund holdings from public filings can arrive through `listed_companies` later.

## Safety rules

- **Everything is as supplied.** The module does not price, compute NAV or calculate performance.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `asset_management`, domain `assets`: `am-benchmark`, `am-fund`, `am-holding`, `am-benchmark-constituent`, `am-exposure`, `am-lookthrough`, `am-nav`, `am-performance` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/asset_management/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `AMGBM`, `AMGFD`, `AMGHD`, `AMGBC`, `AMGEX`, `AMGLT`, `AMGNV`, `AMGPF` | built |
| Lake | the named lake form `lakes/assets.yaml`; the delta connector `asset_management_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/assets/<kind>/<kind>.<date>.jsonl.gz`), 862 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/asset_management.yaml`; Home `asset_management` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/assets/`; models "Holdings review", "Exposure review", "NAV and performance" | built |
| Pivot presets | `AMGHDP` holdings by fund and sector, `AMGEXP` exposure by dimension, `AMGPFP` performance by fund and period | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `asset_management` (`cli/asset_management_cli.py`) | built |
| Calc functions | `am_active_weight`, `am_active_return`, `am_weight` (Java `FunctionProvider` in `java/asset_management/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `AMGBM`, `AMGFD`, `AMGHD`, `AMGBC`, `AMGEX`, `AMGLT`, `AMGNV`, `AMGPF` |
| Pivot words | `AMGHDP`, `AMGEXP`, `AMGPFP` |
| CLI group | `python tools/drishti.py asset_management <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/asset_management/api/<kind>/{id}` |
| Calc functions | `am_active_weight`, `am_active_return`, `am_weight` |
| GenUI / MCP tools | `am_fund_view`, `am_holdings`, `am_lookthrough` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `am_active_weight` | `fund_weight, benchmark_weight` | fund weight minus benchmark weight, in percentage points; null when either is missing | `am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)` | `am_active_weight(5.5, 4) = 1.5` |
| `am_active_return` | `fund_return, benchmark_return` | fund return minus benchmark return, in the units supplied; null when either is missing | `am_active_return(FUND_RETURN_PCT, BENCHMARK_RETURN_PCT)` | `am_active_return(7.2, 6.5) = 0.7` |
| `am_weight` | `value, total` | a value as a share of a total, in percent; null when the total is zero or either is missing | `am_weight(MARKET_VALUE, FUND_TOTAL)` | `am_weight(25, 200) = 12.5` |

| Tool | What | Kinds |
|---|---|---|
| `am_fund_view` | a fund with its benchmark, NAV and latest performance | `am-fund`, `am-benchmark`, `am-nav`, `am-performance` |
| `am_holdings` | a fund's holdings and exposure breakdowns | `am-holding`, `am-exposure` |
| `am_lookthrough` | funds held by funds | `am-lookthrough` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `listed_companies` (public fund holdings and issuers), `market_data` (FX), `geography` (country joins), `reference_data` (issuer parties); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| Fund accounting, the performance system, the index provider's files and the portfolio system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): am-benchmark 8; am-fund 12; am-holding 300; am-benchmark-constituent 240; am-exposure 190; am-lookthrough 4; am-nav 60; am-performance 48. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/asset_management/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:asset_management` (the Asset management Home). `module asset_management` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
