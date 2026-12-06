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

> **Status: planned (documents only).** Version `0.1.0` is the target of the first build.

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
- **Required:** none by the code. **Optional:** `geography` (country, admin-1, city keys for nodes and suppliers; maps need it; the module starts without it and the map says what is missing).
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
| Maven project, `module.yaml`, pack, contracts, generator, sample JSONL | planned (code step of batch 2) |
| BI, lens, home, console parts | planned (code step of batch 2) |
| Live tables | planned later |

## Landing page (planned; framework support comes in i9f)

`landing: home:supply-chain-overview   # OTIF and the network map`. `module supply-chain` and the UI switcher open it, respecting activation and entitlements.
