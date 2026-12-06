<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail-sales: data guide

> **Planned design.** General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in
> [../../../docs/DATA_CONVENTIONS.md](../../../docs/DATA_CONVENTIONS.md).

**Domain folder:** `retail`. **Lake tables:** `retail.store`, `retail.product`, `retail.customer`, `retail.sales-line`,
`retail.promotion`, `retail.stock-position`, `retail.retail-calendar`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`.

## store (reference, dated snapshot; key STORE_ID; id `RSTO-<number>`)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| STORE_ID | id | R | `RSTO-` + 4 digits (`^RSTO-\d{4}$`) |
| NAME | text | R | |
| FORMAT | code | R | `hyper`, `super`, `convenience`, `online` |
| COUNTRY_ISO2 | code | R | link to geography `country` |
| ADMIN1_ISO | code | R | link to geography `admin1` |
| CITY_ID | id | O | link to geography `city` |
| POSTAL_CODE | text | O | |
| LAT, LON | amount | O | |
| SELLING_AREA_M2 | amount | O | |
| OPENED_ON, CLOSED_ON | date | R, O | trading window (drives like-for-like) |
| REGION_MANAGER | text | O | for row rules |

## product (reference, dated snapshot; key SKU; id `RPRD-<number>`)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SKU | id | R | `RPRD-` + 6 digits |
| NAME, BRAND, SUPPLIER | text | R, O, O | |
| CATEGORY_L1, CATEGORY_L2, CATEGORY_L3 | text | R | the hierarchy (promoted columns drive the BI hierarchy) |
| LIST_PRICE | amount | R | as supplied, in CURRENCY |
| UNIT_COST | amount | O | as supplied; never derived |
| CURRENCY | code | R | |
| UOM | code | R | `each`, `kg`, `l` |
| LAUNCHED_ON, DELISTED_ON | date | O | |

## customer (reference; pseudonymous; key CUSTOMER_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CUSTOMER_ID | id | R | `RCUS-` + digits; a random synthetic key, never a real identifier |
| LOYALTY_TIER | code | O | |
| JOINED_ON | date | O | |
| HOME_STORE_ID | id | O | link |
| AGE_BAND | code | O | banded (`18-24` ...), never a birth date |

No names, addresses or contact data exist in this kind.

## sales-line (series; key TXN_ID + LINE_NO; the high-volume table)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TXN_ID | id | R | basket (transaction) id, `RSAL-` + store + date + number |
| LINE_NO | integer | R | position in the basket |
| STORE_ID | id | R | link |
| SKU | id | R | link |
| CUSTOMER_ID | id | O | link (null for anonymous baskets) |
| SALE_TS | timestamp | R | local store time |
| SALE_DATE | date | R | equals `business_date` |
| CHANNEL | code | R | `store`, `online`, `click_collect` |
| QTY | amount | R | negative for a return |
| GROSS_AMOUNT | amount | R | before discount |
| DISCOUNT_AMOUNT | amount | R | zero when none |
| NET_AMOUNT | amount | R | as supplied (gross minus discount); a contract check compares them |
| PROMO_ID | id | O | link to `promotion` |
| CURRENCY | code | R | |

A **basket** is the set of lines sharing TXN_ID (a model grouping, not a stored table).

## promotion (reference; key PROMO_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PROMO_ID | id | R | `RPRM-` + number |
| NAME | text | R | |
| MECHANIC | code | R | `percent_off`, `multibuy`, `price_cut`, `coupon` |
| DISCOUNT_PCT | amount | O | |
| START_DATE, END_DATE | date | R | |
| SCOPE_TYPE | code | R | `sku`, `category`, `store_group` |
| SCOPE_REF | record list | R | SKUs, categories or stores it applies to |

## stock-position (series; daily snapshot; key STORE_ID + SKU + SNAPSHOT_DATE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| STORE_ID, SKU | id | R | links |
| SNAPSHOT_DATE | date | R | equals `business_date` |
| ON_HAND | amount | R | units at close |
| ON_ORDER | amount | O | |
| IS_OUT_OF_STOCK | flag | R | as supplied |

## retail-calendar (reference; key CAL_DATE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CAL_DATE | date | R | |
| DAY_OF_WEEK, ISO_WEEK, MONTH | integer | R | |
| FISCAL_YEAR, FISCAL_PERIOD, FISCAL_WEEK | integer | R | from the `fiscal-year-start` setting |
| SAME_DAY_LAST_YEAR | date | R | the date 364 days earlier (weekday aligned), the like-for-like comparator |
| IS_HOLIDAY, HOLIDAY_NAME | flag, text | R, O | by country list kept in the module |

## Keys, partitioning, history and contracts

- **Partitioning:** `business_date` (sale date for sales lines, snapshot date for stock; reference tables are dated snapshots).
  **History:** reference rows keep earlier snapshots (a product's price or a store's closure is read as-of); sales lines are
  append-only, corrections arrive as negative and new lines, never as updates.
- **Cadence:** sales-line and stock-position daily (intraday micro-batches if a till feed is connected); store, product, customer,
  promotion nightly; retail-calendar annually.
- **Contracts** (class `fundamental`): `NET_AMOUNT = GROSS_AMOUNT - DISCOUNT_AMOUNT` within a cent (review point, not a rejection);
  `QTY` non-zero; every `STORE_ID`, `SKU`, `PROMO_ID` exists in its reference kind (relationship check, reported); `SALE_DATE`
  inside the store's trading window.
- **Like-for-like and baskets** are model measures over these tables, defined in the BI model, not stored columns.

## Joins to other modules

| Column | Joins to |
|---|---|
| store COUNTRY_ISO2, ADMIN1_ISO, CITY_ID | geography `country`, `admin1`, `city` (required) |
| store POSTAL_CODE | geography `postal-area` (optional) |

## Sources and refresh

Synthetic only: `tools/gen_retail_sample.py` (seeded, JSONL out; profiles below). A customer who loads real data supplies JSONL
for the same kinds from their own systems; CSV is accepted on its deprecation path and converted to JSONL.

## Loading

Generator writes `${module.dir}/data/testdata/retail/<kind>/<YYYY-MM-DD>.jsonl.gz`; `module data retail-sales build` loads Delta
`retail.<kind>` under the named lake; the pack's delta connector (layout columns `business_date`, `STORE_ID`) serves them; tested
with the demo connector off. Example (`sales-line`):

```json
{"TXN_ID":"RSAL-0042-20261128-000731","LINE_NO":2,"STORE_ID":"RSTO-0042","SKU":"RPRD-104522","SALE_TS":"2026-11-28T11:42:10","SALE_DATE":"2026-11-28","CHANNEL":"store","QTY":2,"GROSS_AMOUNT":7.98,"DISCOUNT_AMOUNT":0.80,"NET_AMOUNT":7.18,"PROMO_ID":"RPRM-0031","CURRENCY":"USD","business_date":"2026-11-28","source":"synthetic"}
```

## Sample data plan, public versus internal

| Profile | Stores | SKUs | Customers | Days | Sales lines | Committed |
|---|---|---|---|---|---|---|
| small (tests, tutorials) | 40 | 1,500 | 5,000 | 28 | about 300K | yes, about 10 MB compressed |
| standard (demo) | 200 | 5,000 | 50,000 | 90 | about 6M | no, generated on demand |
| large (benchmarks) | 600 | 20,000 | 500,000 | 365 | tens of millions | no, never on a laptop; run once, on a lane that allows heavy jobs |

Stores are placed in real countries and admin-1 regions using geography keys (US, CA, GB by default). Everything is **synthetic**;
nothing is public data or internal-only. Customer exports a site loads are the customer's and never committed.
