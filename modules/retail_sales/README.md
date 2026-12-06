---
module: retail_sales
title: retail_sales
domain: retail
version: 0.1.0
summary: Sales, baskets, stores, products, promotions and stock, with like-for-like; synthetic data and a full BI model
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail_sales

Sales, baskets, stores, products, promotions and stock, with like-for-like. The showcase everyone understands, and the proof that
"BI-like on any domain" works: a full model, map boards, a lens and a home, from synthetic data.

> **Status: version 0.1.0, built (first build; conformance C1 to C15 pass).** The module's content, commands and synthetic data are written and its static checks
> pass; the Java part compiles against the pinned SDK's kernel API, the package builds and the packaged conformance checks pass (see Status). Full testing on a running
> server comes later, so items marked *planned* below are not built.

## What it is

A complete retail data set and the analysis over it: sales by store, product and day, baskets, promotions and their effect as
**measured on the supplied sales** (not modelled), stock position, and like-for-like growth across comparable stores. It is the
module that exercises the framework's BI, pivot and maps most fully. No forecasting and no pricing.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `retail_sales`, domain `retail`: `store`, `product`, `customer`, `sales-line`, `promotion`, `stock-position`, `retail-calendar`; a contract and a Sutra page for each | built |
| Mnemonics | `RSTO`, `RPRD`, `RCUS`, `RSAL`, `RPRM`, `RSTK`, `RCAL` | built |
| Lens and Home | the Retail lens (`lenses/retail_sales.yaml`); the Retail Home (`homes/`): stores, promotions running, stock-outs, what loaded and what needs attention | built; KPI tiles with today-against-last-year need a measure source (an engine), *planned* |
| BI model and tables | model `retail_sales` (facts: sales line, stock; dimensions: store, product, customer, calendar, promotion), 7 tables in `bi/tables/retail/`, 21 measures, 4 hierarchies | built |
| BI reports | weekly trading, promotion review, stock-out list (`bi/reports/`) | built |
| Console parts | pages for every kind, menu entries, Home card, pivot presets (`console/`), Knowledge page and glossary (`docs/knowledge/`) | built |
| Console parts, richer | store map page, basket explorer and like-for-like waterfall as module pages | *planned* (the maps and charts are in the reports today) |
| Server part | `RetailSalesController` (`/api/v1/retail_sales/about`, `/surface`) and three Rachana functions; no engine | built |
| Data | seeded generator, loader wrapper, verifier, committed sample (`data/testdata/retail/`, 236 KB) | built |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `RSTO`, `RPRD`, `RCUS`, `RSAL`, `RPRM`, `RSTK`, `RCAL` |
| Pivot words | `RSAL`, `RPRM`, `RSTK` |
| CLI group | `python tools/drishti.py retail_sales <command>`: `about`, `show`, `build`, `verify` |
| Calc functions | `retail_growth`, `retail_lfl_flag`, `retail_basket_value` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `retail_growth` | `current, prior` | growth of current over prior as a fraction ((current - prior) / prior); null when prior is zero or missing | `retail_growth(NET_AMOUNT, prior)` | `retail_growth(1100, 1000) = 0.1` |
| `retail_lfl_flag` | `saleDate, comparableFrom` | true when a sale date falls on or after the store's comparable-from date (ISO dates) | `retail_lfl_flag(SALE_DATE, COMPARABLE_FROM)` | `retail_lfl_flag('2026-11-28', '2025-05-01') = true` |
| `retail_basket_value` | `netAmount, baskets` | average basket value: net amount over the number of baskets; null when no baskets | `retail_basket_value(NET_AMOUNT, BASKETS)` | `retail_basket_value(7180, 410) = 17.51219512195122` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** pinned SDK (`drishti-module-parent`); delta connector; BI and pivot; Elements maps and charts; live tables optional for a live till feed.
- **Required module:** `geography` (store location keys: country and admin-1; the store map shades `ADMIN1_ISO`).
- **Optional:** none.
- **One way:** the module refers to the framework's published SDK only; the framework never refers to the module.

## Data sources

All data is **synthetic**, from a seeded generator (`tools/generate_data.py`); real customer sales data is customer data and never committed.
Calendar facts (week numbers, fiscal periods) are generated; the few holidays are entered by hand, not copied from a licensed dataset. No public
source, nothing internal-only except any customer export a site loads. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install it (it pulls in `geography`); users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Layout

```
module.yaml  pom.xml  java/retail_sales/        manifest; Maven project (entry class, functions, API)
packs/retail_sales/    pack.yaml, contracts/, sutras/, samples/, config/
lakes/retail.yaml      lake tables (no location: the site's [lake.retail])
bi/tables/retail/      7 BI tables and the model; bi/reports/  3 reports
lenses/  homes/  console/  cli/  docs/knowledge/  data/needs.yaml  tests/
data/testdata/retail/  committed sample (JSONL, gzip)       tools/  generator, loader wrapper, verifier
```

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written, kept in step with the code |
| Pack, contracts (7), Sutras (7), lake file, needs | built; contracts pass the Lake contract checker |
| Generator, loader wrapper, verifier, sample data | built; sample loads into Delta with the Lake Python loader; checks pass |
| BI model, 7 tables, 3 reports | built; `drishti.py tables check` and a preview of the sales table pass |
| Lens, Home, console plugin, pivot presets, glossary | built; not yet run on a server |
| CLI group, functions, API | built; not yet run on a server |
| Like-for-like prior period | the measure `Sales last year` shifts one calendar year (`same_period_last_year`); the weekday-aligned 364-day comparator (`SAME_DAY_LAST_YEAR`) is in the data and *planned* for the measure |
| Module pages (store map, basket explorer, waterfall), KPI tiles, MCP tools | *planned* |
| Compile, package, conformance | the Java part compiled with `javac --release 21` against the pinned SDK's kernel API; `module pack` (with `landing:` staged out, see Landing page) and `module verify --conformance`: all 15 checks pass (with the `geography` package beside it). The Maven build through `drishti-module-parent` was not run |
| Full testing on a server, acceptance run, row rules | later |

## Landing page ((read from i9f)

`module.yaml` declares `landing: home:retail_sales`, the Home that opens first for this module. `module retail_sales` (command line or the console's
command box) and the UI module switcher open it. Both respect per-user activation and entitlements: a user who has not activated the module, or
is not entitled to it, is told so and nothing opens.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it.
