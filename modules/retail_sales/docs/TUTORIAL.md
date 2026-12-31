<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: bi
minutes: 20
level: beginner
needs:
  modules: [geography, retail_sales]
  data: [store, product, sales-line]
-->
# retail_sales: tutorial

A hands-on walk from an empty lake to a like-for-like number. About 20 minutes with the committed sample. Every step shows the screen, the command line and the YAML behind it. Commands marked "needs a running server" read through the server's API; `verify` and `build` run on the files alone.

## Step 1. Load the sample

**In the UI:** Admin, Lakes shows the seven `retail.*` tables with their row counts (stores 12 rows over two snapshot dates, sales lines 3,996, stock positions 1,920).

**From the command line** (folders are yours; nothing is fixed):

```
export DRISHTI_RETAIL_DATA=<module>/data/testdata
python tools/drishti.py retail_sales verify --data $DRISHTI_RETAIL_DATA
python tools/drishti.py retail_sales build --data $DRISHTI_RETAIL_DATA --lake <the [lake.retail] root>
```

```
store                  12 rows
product               120 rows
customer              400 rows
promotion              12 rows
retail-calendar       385 rows
sales-line          3,996 rows
stock-position      1,920 rows
0 problem(s); 0 review point(s) (net not equal to gross less discount)
```

**YAML:** the tables and their promoted columns are in `lakes/retail.yaml`; the delta connector is in `packs/retail_sales/pack.yaml`:

```yaml
lake: retail
format: delta
root: ${lake.root}
tables:
  retail.store:
    uri: ${lake.root}/retail/store
    format: delta
    contract: store@1
    id: STORE_ID
    promote:
    - NAME
    - FORMAT
```

## Step 2. Look at a store

**In the UI:** type `RSTO RSTO-0002` in the command bar. The page shows the format, region, trading window and `COMPARABLE_FROM`.

**From the command line (needs a running server):**

```
python tools/drishti.py retail_sales show store RSTO-0002
python tools/drishti.py retail_sales stores --country US --format super
```

**YAML:** the contract `packs/retail_sales/contracts/store.contract.yaml`:

```yaml
kind: store
mnemonic: RSTO
key: [STORE_ID]
id-pattern: ['^RSTO-\d{4}$']
dated-by: business_date
```

## Step 3. Find the day's sales

**In the UI:** `RSAL where STORE_ID == 'RSTO-0002' and SALE_DATE == '2026-11-30'`. A basket is the set of lines that share a `TXN_ID`; the `Baskets` and `Average basket` measures group them for you.

**From the command line (needs a running server):**

```
python tools/drishti.py retail_sales sales --store RSTO-0002 --date 2026-11-30 --limit 20
```

**YAML:** the command word `RSAL` also names the pivot preset in `console/pivot-presets.yaml` (`retail_sales_by_region_category`, source `retail.sales_fact`).

## Step 4. Open the weekly trading report

**In the UI:** BI, Reports, **Weekly trading** (model `retail_sales`). Pick a fiscal week and a country in the slicers; click a region on the map to filter the page; read `Sales`, `Sales last year`, `LFL growth`, `Baskets`, `Average basket` and `Discount rate`.

**From the command line:**

```
python tools/drishti.py bi mq --model retail_sales@1 --select stores.COUNTRY_ISO2 --measures Sales
```

This asks the model behind the report for `Sales` by country, as you.

**YAML:** `rupaka/reports/weekly-trading.report.yaml` binds the model `retail_sales@1`; each visual lists its wells (`values: [Sales]`):

```yaml
report: weekly-trading
title: Weekly trading
model: retail_sales@1
```

## Step 5. Read like-for-like

**In the UI:** the `LFL growth` card of the weekly trading report. A store is comparable from `COMPARABLE_FROM` (opening plus 364 days). In the sample, store `RSTO-0006` opened recently and is excluded; the long-open stores `RSTO-0002` and `RSTO-0003` are included. This is an aggregation of supplied sales, not a forecast.

**From the command line:**

```
python tools/drishti.py bi mq --model retail_sales@1 --select stores.COUNTRY_ISO2 --measures "LFL growth"
```

**YAML:** the sales table flags each line (`IS_COMPARABLE`, and `IS_COMPARABLE_NEXT` for last year's rows), and the measure is a filtered sum:

```yaml
LFL growth: { expr: "ratio(calc(sum(sales.NET_AMOUNT), where = sales.IS_COMPARABLE), same_period_last_year(calc(sum(sales.NET_AMOUNT), where = sales.IS_COMPARABLE_NEXT), sales.SALE_DATE)) - 1", format: pct2 }
```

## Step 6. Promotions and stock

**In the UI:** open **Promotion review** (promotion share of sales, discount by mechanic) and **Stock-out list**; or the pivot presets `/pivot?preset=retail-promotion-view` and `retail-stock-cover`.

**From the command line (needs a running server):**

```
python tools/drishti.py retail_sales promotions --mechanic percent_off
python tools/drishti.py retail_sales stock-outs --store RSTO-0002
```

**YAML:** the presets are `retail-promotion-view` and `retail-stock-cover` in `console/pivot-presets.yaml`; the reports are `rupaka/reports/promotion-review.report.yaml` and `rupaka/reports/stock-out-list.report.yaml`.

## Step 7. Make your own view

**In the UI:** in BI choose New report, model `retail_sales`, drag `products.CATEGORY_L1` to the axis and `Sales` to the values; open the **Product** hierarchy to drill from category to product. Save it in your workspace.

**From the command line:**

```
python tools/drishti.py bi mq --model retail_sales@1 --select products.CATEGORY_L1 --measures Sales
```

**YAML:** a saved report has the same shape as the shipped ones: a `report:` name, a `model: retail_sales@1` and the visuals with their wells.
