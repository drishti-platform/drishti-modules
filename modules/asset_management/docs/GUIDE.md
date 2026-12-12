<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset_management: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.assets]
root = ${site.dir}/lakes/assets
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `asset_management`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add asset_management-0.1.0.dmod --reason "add asset_management"
python tools/drishti.py module list
```

`listed_companies`, `market_data`, `geography`, `reference_data` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, asset_management, Roles); each entitled user switches the module on. The Drishti Funds lens and Home then appear.

## 4. Load the data

The module ships synthetic data (am-benchmark 8; am-fund 12; am-holding 300; am-benchmark-constituent 240; am-exposure 190; am-lookthrough 4; am-nav 60; am-performance 48). Load it into the lake as Delta:

```
python tools/drishti.py asset_management verify
python tools/drishti.py asset_management build --lake <lake folder>
python tools/drishti.py asset_management build --lake assets --only am-benchmark --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/asset_management/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Funds lens or type `module asset_management`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Holdings review", "Exposure review", "NAV and performance" (`bi/tables/assets/`); pivot presets `AMGHDP`, `AMGEXP`, `AMGPFP`.

**From fund to holdings.** `AMGFD <id>` shows a fund with its strategy, benchmark and manager; `AMGHD <id>` a holding with its value and weight as supplied; `AMGEX <id>` an exposure bucket; `AMGLT <id>` a fund-in-fund link; `AMGNV <id>` the NAV of a day; `AMGPF <id>` a period's return beside the benchmark's. Exposures and weights are shown as the reporting system supplied them.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|

No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default.

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    # no redact entries: no personal field
    roles:
      assets-viewer:
        kinds: [am-benchmark, am-fund, am-holding, am-benchmark-constituent, am-exposure, am-lookthrough, am-nav, am-performance]
      assets-manager:
        kinds: [am-benchmark, am-fund, am-holding, am-benchmark-constituent, am-exposure, am-lookthrough, am-nav, am-performance]
        rows:
          am-fund: "MANAGER_ID = $user.name"
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Asset management Home (`home:asset_management`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"assets.am-benchmark not found for date ...": the lake is not bound or has no snapshot on or before that date: run `asset_management verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `AMGBM <id>` | benchmark | `AMGBM ABM-001` |
| `AMGFD <id>` | fund | `AMGFD AFD-0001` |
| `AMGHD <id>` | holding | `AMGHD AHD-000001` |
| `AMGBC <id>` | benchmark constituent | `AMGBC ABC-000001` |
| `AMGEX <id>` | exposure breakdown | `AMGEX AEX-000001` |
| `AMGLT <id>` | look-through link | `AMGLT ALT-00001` |
| `AMGNV <id>` | net asset value | `AMGNV ANV-0001-20261123` |
| `AMGPF <id>` | performance | `AMGPF APF-000001` |
| `AMGHDP` | pivot preset: holdings by fund and sector | `AMGHDP BY FUND_ID` |
| `AMGEXP` | pivot preset: exposure by dimension | `AMGEXP BY DIMENSION, BUCKET` |
| `AMGPFP` | pivot preset: performance by fund and period | `AMGPFP BY FUND_ID` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd AMGBM --filter "BENCHMARK_ID=ABM-001"`; `python tools/drishti.py cmd AMGFD --filter "FUND_ID=AFD-0001"`; `python tools/drishti.py cmd AMGHD --filter "HOLDING_ID=AHD-000001"`.

**CLI group `asset_management`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py asset_management kinds
python tools/drishti.py asset_management lookup am-benchmark ABM-001 --json
python tools/drishti.py asset_management build --lake <folder>
python tools/drishti.py asset_management verify --only am-benchmark
python tools/drishti.py asset_management tally am-holding --by SECTOR --sum MARKET_VALUE
```

**Calc functions** (the module's Java `FunctionProvider`, `java/asset_management/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `am_active_weight` | `fund_weight, benchmark_weight` | fund weight minus benchmark weight, in percentage points; null when either is missing | `am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)` | `am_active_weight(5.5, 4) = 1.5` |
| `am_active_return` | `fund_return, benchmark_return` | fund return minus benchmark return, in the units supplied; null when either is missing | `am_active_return(FUND_RETURN_PCT, BENCHMARK_RETURN_PCT)` | `am_active_return(7.2, 6.5) = 0.7` |
| `am_weight` | `value, total` | a value as a share of a total, in percent; null when the total is zero or either is missing | `am_weight(MARKET_VALUE, FUND_TOTAL)` | `am_weight(25, 200) = 12.5` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; holdings join to funds: `join am-holding to am-fund on FUND_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/asset_management/api/am-benchmark/{id}      ->  /api/v1/views/am-benchmark/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `am_fund_view` | a fund with its benchmark, NAV and latest performance | `am-fund`, `am-benchmark`, `am-nav`, `am-performance` |
| `am_holdings` | a fund's holdings and exposure breakdowns | `am-holding`, `am-exposure` |
| `am_lookthrough` | funds held by funds | `am-lookthrough` |

## Landing page

`module.yaml` carries `landing: home:asset_management`. UI: pick `asset_management` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module asset_management`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module asset_management` says why. The framework reads `landing:` and checks it (conformance C17).
