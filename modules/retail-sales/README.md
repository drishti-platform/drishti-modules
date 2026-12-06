<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail-sales

Sales, baskets, stores, products, promotions and stock, with like-for-like. The showcase everyone understands, and the proof that
"BI-like on any domain" works: a full model, map boards, a lens and a home, from synthetic data.

> **Status: planned (documents only).** Target first version `0.1.0`. Nothing here is built.

## What it is

A complete retail data set and the analysis over it: sales by store, product and day, baskets, promotions and their effect as
**measured on the supplied sales** (not modelled), stock position, and like-for-like growth across comparable stores. It is the
module that exercises the framework's BI, pivot and maps most fully. No forecasting and no pricing.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `retail-sales`, domain `retail`: `store`, `product`, `customer`, `sales-line`, `promotion`, `stock-position`, `retail-calendar` |
| Mnemonics (planned) | `RSTO`, `RPRD`, `RCUS`, `RSAL`, `RPRM`, `RSTK`, `RCAL` |
| Lenses and homes | the Retail lens; a Retail home: today against last year, top and bottom stores, category mix, promotions running, stock-outs |
| BI models and reports | the full model "retail sales" (facts: sales line, stock; dimensions: store, product, customer, calendar, promotion; measures: sales, units, baskets, average basket, discount, like-for-like); reports: weekly trading, promotion review, stock-out list |
| Console parts | store map (needs `geography`), basket explorer, like-for-like waterfall (built only from Drishti Elements) |
| Pivot presets | sales by region and category; promotion uplift view; stock cover by store |
| Engines | none |
| Knowledge | glossary (basket, units per transaction, like-for-like, comparable store, markdown, cover) |

## Dependencies

- **Framework:** pinned SDK; delta connector; BI and pivot; Elements maps and charts; live tables optional for a live till feed.
- **Required module:** `geography` (store location keys and the store map).
- **Optional:** none.

## Data sources

All data is **synthetic**, from a seeded generator; real customer sales data is customer data and never committed. Calendar
facts (week numbers, fiscal periods) are generated; public holidays used in the calendar are computed from simple published rules
or entered by hand, not copied from a licensed dataset. No public source, nothing internal-only except any customer export a site
loads. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install it (it pulls in `geography`); users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Pack, contracts, generator, model | not started; fourth in build order |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares a `landing:` entry: the Sutra, route or Home that opens first for this module. Here: `landing: home:retail   # the Retail home`.
`module retail-sales` (command line or the console's command box) and the UI module switcher open it. Both respect per-user activation and
entitlements: a user who has not activated the module, or is not entitled to it, is told so and nothing opens.
