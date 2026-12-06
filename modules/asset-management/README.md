---
module: asset-management
title: Asset management
domain: assets
version: 0.1.0
summary: Funds, benchmarks, holdings, exposure breakdowns, look-through, NAV and performance as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset-management

Funds and benchmarks, their holdings and constituents, exposure breakdowns by sector, country and asset class, look-through from funds that hold funds, NAV and performance. **The module does not price, calculate performance or compute NAV.** Market values, NAVs and returns are as fund accounting, the index provider and the performance system supplied them.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of eight kinds with a lens, a Home and BI models. A reader moves from a fund to its holdings, its exposure breakdowns, its benchmark and constituents, its parent or underlying funds (look-through) and its NAV and performance history. `am_active_weight` and `am_active_return` (calc) are plain arithmetic for a comparison. Fund holdings from public filings can arrive through `listed-companies` later.

## Safety rules

- **Everything is as supplied.** The module does not price, compute NAV or calculate performance.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `asset-management`, domain `assets`: `am-benchmark`, `am-fund`, `am-holding`, `am-benchmark-constituent`, `am-exposure`, `am-lookthrough`, `am-nav`, `am-performance` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/asset-management/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `AMGBM`, `AMGFD`, `AMGHD`, `AMGBC`, `AMGEX`, `AMGLT`, `AMGNV`, `AMGPF` | built |
| Lake | the named lake form `lakes/assets.yaml`; the delta connector `asset-management-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/assets/<kind>/<kind>.<date>.jsonl.gz`), 862 rows, seeded generator `tools/gen_asset_management_sample.py` | built |
| Lens and Home | lens `lenses/asset-management.yaml`; Home `assets` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/assets/`; models "Holdings review", "Exposure review", "NAV and performance" | built |
| Pivot presets | `AMGHDP` holdings by fund and sector, `AMGEXP` exposure by dimension, `AMGPFP` performance by fund and period | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `asset-management` (`cli/asset_management_cli.py`) | built |
| Calc functions | `am_active_weight`, `am_active_return`, `am_weight` (Java `FunctionProvider` in `java/asset-management/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `AMGBM`, `AMGFD`, `AMGHD`, `AMGBC`, `AMGEX`, `AMGLT`, `AMGNV`, `AMGPF` | `AMGBM ABM-001` |
| Pivot words | `AMGHDP`, `AMGEXP`, `AMGPFP` | `AMGHDP BY FUND_ID` |
| CLI group (`cli:` in `module.yaml`) | `asset-management kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py asset-management verify` |
| Calc functions | `am_active_weight`, `am_active_return`, `am_weight` | `am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)` |
| API (console proxy) | `GET /m/asset-management/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/asset-management/api/am-benchmark/ABM-001` |
| GenUI / MCP tools | `am_fund_view`, `am_holdings`, `am_lookthrough` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `am_active_weight` | `fund_weight, benchmark_weight` | fund weight minus benchmark weight, in percentage points; null when either is missing | `am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)` | `am_active_weight(5.5, 4) = 1.5` |
| `am_active_return` | `fund_return, benchmark_return` | fund return minus benchmark return, in the units supplied; null when either is missing | `am_active_return(FUND_RETURN_PCT, BENCHMARK_RETURN_PCT)` | `am_active_return(7.2, 6.5) = 0.7` |
| `am_weight` | `value, total` | a value as a share of a total, in percent; null when the total is zero or either is missing | `am_weight(MARKET_VALUE, FUND_TOTAL)` | `am_weight(25, 200) = 12.5` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `listed-companies` (public fund holdings and issuers), `market-data` (FX), `geography` (country joins), `reference-data` (issuer parties); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_asset_management_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| Fund accounting, the performance system, the index provider's files and the portfolio system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): am-benchmark 8; am-fund 12; am-holding 300; am-benchmark-constituent 240; am-exposure 190; am-lookthrough 4; am-nav 60; am-performance 48. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/asset-management/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:assets` (the Asset management Home). `module asset-management` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
