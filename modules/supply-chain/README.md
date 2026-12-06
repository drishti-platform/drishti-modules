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
| Mnemonics | `SCSU`, `SCIT`, `SCND`, `SCOL`, `SCSH`, `SCST` |
| Lens and home | lens `Supply chain`; home `supply-chain` (landing): OTIF trend, late lines, stock below cover, map of nodes and lanes |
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
| README, GUIDE, DATA_GUIDE | written |
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Live tables | planned later |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `SCSU`, `SCIT`, `SCND`, `SCOL`, `SCSH`, `SCST` |
| CLI group | `python tools/drishti.py supply-chain <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page (planned; framework support comes in i9f)

`landing: home:supply-chain   # OTIF and the network map`. `module supply-chain` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it. The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.
