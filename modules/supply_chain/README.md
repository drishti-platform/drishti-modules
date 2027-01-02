---
module: supply_chain
title: Supply chain
domain: supply_chain
version: 0.1.3
summary: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply_chain

Orders, shipments, inventory, suppliers and lead times, with **on-time-in-full (OTIF)** and stock cover worked out as plain
aggregations of what the customer supplies, on maps and in one lens. Shell module.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

A customer's order lines, shipments and stock positions, and their supplier and location lists, become one dataset. Drishti **adds up and compares**:
OTIF is the share of order lines delivered complete and on or before the promised date; stock cover is stock divided by supplied daily demand.
It does not plan, forecast demand or optimise: no replenishment advice, no lead-time prediction. Where a promised date or a quantity was not
supplied, the line is reported as "not measurable" with the missing attribute named.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `supply_chain`, domain `supply_chain`: `supplier`, `item`, `node`, `order-line`, `shipment`, `stock` |
| Mnemonics | `SCSU`, `SCIT`, `SCND`, `SCOL`, `SCSH`, `SCST` |
| Lens and home | lens `Supply chain`; home `supply_chain` (landing): OTIF trend, late lines, stock below cover, map of nodes and lanes |
| BI | model `supply_chain` in `tables/supply_chain/`: OTIF by supplier, item group and lane; lead time (supplied dates, aggregated); stock by node |
| Map boards | nodes by country and admin-1, shipment lanes (origin to destination) |
| Live tables | open shipments and late order lines (planned, on the framework's live result-set engine) |
| Console parts | menu, landing, knowledge pages and glossary (OTIF, lead time, stock cover, incoterm, lane) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps, grid and charts.
- **Required:** `geography` (country, admin-1 and city keys of nodes and suppliers; every map). **Optional:** `reference_data` (a supplier's party).
- **Use:** **Shell** (alone). It can also feed a trade-finance or risk view later; not an add-on today.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Customer ERP / WMS / TMS exports | orders, shipments, stock, suppliers | customer data: never committed |
| Seeded generator | synthetic supply network for demos and tests | synthetic |
| UN/LOCODE (optional, later) | place codes for ports and terminals | open (re-check); not needed for the first build |

No internal-only public data. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `supply_chain-<version>.dmod`; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built** (packs into a .dmod) |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built** |
| Live tables | planned later |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `SCSU`, `SCIT`, `SCND`, `SCOL`, `SCSH`, `SCST` |
| CLI group | `python tools/drishti.py supply_chain <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page

`landing: home:supply_chain   # OTIF and the network map`. `module supply_chain` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` and checks it (conformance C17). The conformance harness also stages it without the hard dependency on `geography` (it loads one module at a time), which is why C11, C13 and C14 are run on that copy.

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.1 | The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
