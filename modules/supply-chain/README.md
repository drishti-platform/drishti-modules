---
module: supply-chain
title: Supply chain
domain: supply-chain
version: 0.1.0
summary: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply-chain

Orders, shipments, inventory, suppliers and lead times, with **on-time-in-full (OTIF)** and stock cover worked out as plain
aggregations of what the customer supplies, on maps and in one lens. Shell module.

> **Status: built as code, not released.** Version `0.1.0`: documents and code are written, packaged and checked by conformance C1 to C15 (all pass); nothing is tested against a running server and the Home panels are unverified. Items marked planned below are still to do.

## What it is

A customer's order lines, shipments and stock positions, and their supplier and location lists, become one dataset. Drishti **adds up and compares**:
OTIF is the share of order lines delivered complete and on or before the promised date; stock cover is stock divided by supplied daily demand.
It does not plan, forecast demand or optimise: no replenishment advice, no lead-time prediction. Where a promised date or a quantity was not
supplied, the line is reported as "not measurable" with the missing attribute named.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `supply-chain`, domain `supply-chain`: `supplier`, `item`, `node`, `order-line`, `shipment`, `stock` |
| Mnemonics | `SCSU`, `SCIT`, `SCND`, `SCOL`, `SCSH`, `SCST` (planned) |
| Lens and home | lens `Supply chain`; home `supply-chain-overview` (landing): OTIF trend, late lines, stock below cover, map of nodes and lanes |
| BI | model `supply-chain` in `bi/tables/supply-chain/`: OTIF by supplier, item group and lane; lead time (supplied dates, aggregated); stock by node |
| Map boards | nodes by country and admin-1, shipment lanes (origin to destination) |
| Live tables | open shipments and late order lines (planned, on the framework's live result-set engine) |
| Console parts | menu, landing, knowledge pages and glossary (OTIF, lead time, stock cover, incoterm, lane) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps, grid and charts.
- **Required:** `geography` (country, admin-1 and city keys of nodes and suppliers; every map). **Optional:** `reference-data` (a supplier's party).
- **Use:** **Shell** (alone). It can also feed a trade-finance or risk view later; not an add-on today.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Customer ERP / WMS / TMS exports | orders, shipments, stock, suppliers | customer data: never committed |
| Seeded generator | synthetic supply network for demos and tests | synthetic |
| UN/LOCODE (optional, later) | place codes for ports and terminals | open (re-check); not needed for the first build |

No internal-only public data. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `supply-chain-<version>.dmod`; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Live tables | planned later |

<!-- commands:begin -->
## Commands

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `SCSU` | `supplier` | Supplier: A supplier of the customer. |
| `SCIT` | `item` | Item: A stock item. |
| `SCND` | `node` | Network node: A plant, warehouse, store, port or site of the network. |
| `SCOL` | `order-line` | Order line: One line of an order with its promised and delivered dates and quantities. |
| `SCSH` | `shipment` | Shipment: One shipment (or the part of it for one order line). |
| `SCST` | `stock` | Stock position: Stock of one item at one node on one day. |
| `SCH` | pack | the pack overview |

Examples: `SCSU`, `SCIT where ITEM_GROUP = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py supply-chain kinds
python tools/drishti.py supply-chain lookup supplier <id>
python tools/drishti.py supply-chain verify
python tools/drishti.py supply-chain build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join supplier to supply-chain.item on SUPPLIER_ID` where a link exists.
- Pivot: the BI model `supply-chain` (`bi/tables/supply-chain/`) gives sums and counts such as `Supplier · Suppliers`, `Item · Items`, `Network node · Nodes`, `Order line · Ordered qty`, `Shipment · Shipped qty`, `Stock position · On hand`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `supply-chain`). Its data is read through the framework's `GET /api/v1/search?q=SCSU` and `GET /api/v1/views/supplier/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:supply-chain-overview   # OTIF and the network map`. `module supply-chain` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it. The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.
