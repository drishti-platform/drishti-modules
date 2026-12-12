<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply_chain: guide

> **Status.** The command words, the CLI group and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables.

## 1. Prepare your environment

A Drishti install, a running server and a lake section (the `geography` module is required and is installed with this one):

```ini
[lake.supply]
root = ${site.dir}/lakes/supply
```

## 2. Install

**UI:** Admin, Modules, Available, `supply_chain`, Install. **CLI:**

```
python tools/drishti.py module add supply_chain-0.1.0.dmod --reason "add supply_chain"
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, supply_chain, Roles); users activate it. Row rules can limit a user to the suppliers or nodes of one region.
Supplier names and prices are commercially sensitive: give the price columns to a narrower role.

## 4. Configure through the app's `.ini`

```ini
[module.supply_chain]
enabled           = true
lake              = lake.supply
otif-tolerance-days = 0        # days late still counted on time (0 = promised date)
otif-qty-tolerance  = 0.0      # shortfall fraction still counted in full
stock-cover-days-min = 7       # the "below cover" threshold shown on the home
```

The tolerances are display rules over supplied dates and quantities; they do not forecast.

## 5. Load the data

```
python tools/drishti.py supply_chain verify                                  # keys present and unique, business_date and source set, against the contracts
python tools/drishti.py supply_chain build --lake <name or folder>           # the module's test data -> Delta tables supply_chain.<kind>
python tools/drishti.py supply_chain build --lake <name or folder> --as-of 2026-12-01   # the date when a file name carries none
```

The test data is JSONL under `data/testdata/supply_chain/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, written by `tools/generate_data.py` (seeded; the same seed gives the same files).
`build` writes the Delta tables partitioned by `business_date`. Your own data goes in the same layout (one JSONL file per kind and date). The lake is the
one you name (declared in your `.ini`, or a folder); the module names no folder.

## 6. Use it

**UI.** Open the Supply chain home: the OTIF trend by week, the suppliers with the lowest OTIF, the lines late today, nodes below the stock-cover
threshold, and the map of nodes with shipment lanes. Click a supplier to see its lines. A line with no promised date appears under "not measurable".

**CLI:**

```
python tools/drishti.py cmd SCOL --filter "SUPPLIER_ID=SUP-0007,STATUS=late"
python tools/drishti.py cmd SCST --filter "NODE_ID=ND-DC-EAST" --date 2026-12-05
```

**Rachana (planned):** `join order-line to supplier on SUPPLIER_ID`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Supply chain home (landing) | OTIF, late lines, stock below cover, network map |
| OTIF explorer | pivot by supplier, item group, lane, node and week |
| Network map | nodes by country and admin-1 with shipment lanes |

## 8. Troubleshooting

"Not measurable" names the missing attribute (for example `PROMISED_DATE` for order line `PO-1001-3`). If the map is empty, check that `geography` is
installed and that `COUNTRY_ISO2` is present on nodes. Nothing is estimated or filled.

## COMMANDS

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
python tools/drishti.py supply_chain kinds
python tools/drishti.py supply_chain lookup supplier <id>
python tools/drishti.py supply_chain verify
python tools/drishti.py supply_chain build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join supplier to supply_chain.item on SUPPLIER_ID` where a link exists.
- Pivot: the BI model `supply_chain` (`bi/tables/supply_chain/`) gives sums and counts such as `Supplier · Suppliers`, `Item · Items`, `Network node · Nodes`, `Order line · Ordered qty`, `Shipment · Shipped qty`, `Stock position · On hand`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `supply_chain`). Its data is read through the framework's `GET /api/v1/search?q=SCSU` and `GET /api/v1/views/supplier/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:supply_chain`. UI: module switcher. CLI: `module supply_chain`. If not installed, not entitled or not activated, the reason is given.
