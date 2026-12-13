<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply_chain: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/supply_chain/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `supply_chain`. **Lake tables:** `supply_chain.supplier`, `item`, `node`, `order-line`, `shipment`, `stock`.
Reference kinds (supplier, item, node) are dated snapshots; order-line and shipment are series per business day; stock is a daily snapshot.
Presence: R required, O optional. Common columns: `business_date`, `source`, `loaded_at`. Derived measures (OTIF, lateness) are computed
in the BI model from the supplied columns and are not stored.

## supplier (key SUPPLIER_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SUPPLIER_ID | id | R | `SUP-` + customer code (`^SUP-[A-Z0-9-]+$`) |
| NAME | text | R | supplier name (synthetic in samples) |
| COUNTRY_ISO2 | code | O | link to `geography.country` |
| ADMIN1_ISO | code | O | link to admin-1 |
| CITY_ID | id | O | link to `geography.city` |
| TIER | integer | O | 1 direct, 2 sub-supplier |
| CATEGORY | code | O | what it supplies |
| PARTY_ID | id | O | optional link to a `reference_data` party |
| ACTIVE_FLAG | flag | R | in use |

## item (key ITEM_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ITEM_ID | id | R | `ITM-` + customer code |
| DESCRIPTION | text | R | |
| ITEM_GROUP | code | R | grouping for BI |
| UOM | code | R | unit of measure |
| UNIT_COST, COST_CCY | amount, code | O | supplied standard cost (never revalued here) |
| SHELF_LIFE_DAYS | integer | O | supplied |

## node (key NODE_ID) - warehouse, plant, store, port, customer site

| Column | Type | Presence | Meaning |
|---|---|---|---|
| NODE_ID | id | R | `ND-` + code |
| NAME | text | R | |
| NODE_TYPE | code | R | plant, dc, store, port, supplier-site, customer |
| COUNTRY_ISO2 | code | R | link to country |
| ADMIN1_ISO | code | O | link to admin-1 |
| CITY_ID | id | O | link to city |
| LAT, LON | amount | O | degrees |
| TZ_NAME | text | O | IANA time zone (link to geography) |
| UNLOCODE | code | O | UN/LOCODE for ports (optional) |

## order-line (key ORDER_ID + LINE_NO; one row per line version per business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ORDER_LINE_ID | id | R | `OL-<ORDER_ID>-<LINE_NO>` |
| ORDER_ID | text | R | the customer's order number |
| LINE_NO | integer | R | |
| ORDER_TYPE | code | R | purchase, sales, transfer |
| SUPPLIER_ID | id | O | link (purchase and transfer) |
| ITEM_ID | id | R | link |
| SHIP_FROM_NODE_ID, SHIP_TO_NODE_ID | id | R | links to node |
| ORDER_DATE | date | R | |
| PROMISED_DATE | date | O | the date committed; without it the line is not measurable for OTIF |
| ORDERED_QTY | amount | R | in the item's UOM |
| DELIVERED_QTY | amount | O | cumulative received, as supplied |
| DELIVERED_DATE | date | O | date the full or last receipt happened |
| STATUS | code | R | open, partial, delivered, cancelled |
| UNIT_PRICE, PRICE_CCY | amount, code | O | supplied |
| INCOTERM | code | O | |

## shipment (key SHIPMENT_ID + business_date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SHIPMENT_ID | id | R | `SH-` + code |
| ORDER_LINE_ID | id | O | link to order-line (a shipment can span lines: one row per line shipped) |
| CARRIER | text | O | |
| MODE | code | R | road, rail, sea, air |
| ORIGIN_NODE_ID, DEST_NODE_ID | id | R | links to node |
| DEPARTED_AT, ETA_AT, ARRIVED_AT | timestamp | O | supplied times (ETA is the carrier's, not computed here) |
| SHIPPED_QTY | amount | O | |
| STATUS | code | R | planned, in-transit, arrived, exception |
| EXCEPTION_NOTE | text | O | |

## stock (key NODE_ID + ITEM_ID + business_date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| STOCK_ID | id | R | `ST-<NODE_ID>-<ITEM_ID>` |
| NODE_ID, ITEM_ID | id | R | links |
| ON_HAND_QTY | amount | R | |
| ON_ORDER_QTY | amount | O | |
| RESERVED_QTY | amount | O | |
| DAILY_DEMAND_QTY | amount | O | **supplied** average daily demand; stock cover = on hand / this, a ratio shown only when supplied |

## Keys, history and contracts

- **Keys** as above; within one `business_date` a key is unique. A changed order line is a new row on its date; as-of picks the latest row per key on or before the date asked.
- **Contracts** (class `transactional` for order-line, shipment and stock, `fundamental` for the reference kinds; cadence daily or on change):
  patterns and enums as above; quantities not negative; `DELIVERED_DATE` not before `ORDER_DATE`; relationship checks, reported not dropped: each
  `ITEM_ID`, `SUPPLIER_ID`, node id and `COUNTRY_ISO2` exists in its kind.
- **OTIF** (BI model, not stored): in full = `DELIVERED_QTY >= ORDERED_QTY * (1 - otif-qty-tolerance)`; on time = `DELIVERED_DATE <= PROMISED_DATE + otif-tolerance-days`;
  a line is measurable only when status is delivered, `PROMISED_DATE` and `DELIVERED_DATE` are present.

## Joins to other modules

| Other kind | Column here | Joins to |
|---|---|---|
| geography country, admin1, city, time-zone | COUNTRY_ISO2, ADMIN1_ISO, CITY_ID, TZ_NAME on supplier and node | maps and regional grouping |
| reference_data party (optional) | supplier PARTY_ID | the supplier as a legal entity |
| climate_and_emissions (optional, later) | node COUNTRY_ISO2, ADMIN1_ISO | hazard rating of a node's region |
| it_operations / retail_sales (optional, later) | node id to a retail store | stock and sales on one network |

## Sources and refresh

| Script | Output | Cadence |
|---|---|---|
| `tools/generate_data.py` (seeded) | all six kinds | on demand |
| customer export loader (`module data ... load`) | order-line, shipment, stock, reference kinds | daily |

No public-data refresh script in version 0.1.0.

## Loading

JSONL at `${module.dir}/data/testdata/supply_chain/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, then `module data supply_chain build` into Delta
`supply_chain.<kind>`, then the pack's delta connector (layout `business_date` plus key); tests run with the demo connector off.

Example line (`order-line`):

```json
{"ORDER_LINE_ID":"OL-PO1001-3","ORDER_ID":"PO1001","LINE_NO":3,"ORDER_TYPE":"purchase","SUPPLIER_ID":"SUP-0007","ITEM_ID":"ITM-0420","SHIP_FROM_NODE_ID":"ND-SUP-0007","SHIP_TO_NODE_ID":"ND-DC-EAST","ORDER_DATE":"2026-11-02","PROMISED_DATE":"2026-11-20","ORDERED_QTY":500,"DELIVERED_QTY":500,"DELIVERED_DATE":"2026-11-22","STATUS":"delivered","business_date":"2026-11-22","source":"synthetic"}
```

## Sample data plan

| Kind | Rows (synthetic, seeded) |
|---|---|
| supplier / item / node | 60 / 400 / 40 |
| order-line | about 5,000 (over 90 days) |
| shipment | about 3,900 |
| stock | 8,000 (one snapshot day) |

All **synthetic**; no customer data, nothing internal-only. Sizes are estimates, measured at build.
