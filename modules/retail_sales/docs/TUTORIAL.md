<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail_sales: tutorial

A hands-on walk from an empty lake to a like-for-like number. About 20 minutes with the committed sample. Each step shows the screen, the command and the file.

## 1. Load the sample

**CLI** (folders are yours; nothing is fixed):

```
export DRISHTI_RETAIL_DATA=<module>/data/testdata
python tools/drishti.py retail_sales verify --data $DRISHTI_RETAIL_DATA
python tools/drishti.py retail_sales build --data $DRISHTI_RETAIL_DATA --lake <the [lake.retail] root>
```

**UI:** Admin, Lakes shows the seven `retail.*` tables with their row counts (stores 12 rows over two snapshot dates, sales lines 3,996, stock positions 1,920).

**YAML:** the tables and their promoted columns are in `lakes/retail.yaml`; the delta connector is in `packs/retail_sales/pack.yaml`.

## 2. Look at a store

**UI:** type `RSTO RSTO-0002` in the command bar. The page shows the format, region, trading window and `COMPARABLE_FROM`.

**CLI:** `python tools/drishti.py retail_sales show store RSTO-0002`, or list the US supers: `python tools/drishti.py retail_sales stores --country US --format super`.

## 3. Find the day's sales

**UI:** `RSAL where STORE_ID == 'RSTO-0002' and SALE_DATE == '2026-11-30'`.

**CLI:** `python tools/drishti.py retail_sales sales --store RSTO-0002 --date 2026-11-30 --limit 20`.

A basket is the set of lines that share a `TXN_ID`; the `Baskets` and `Average basket` measures group them for you.

## 4. Open the weekly trading report

**UI:** BI, Reports, **Weekly trading** (model `retail_sales`). Pick a fiscal week and a country in the slicers; click a region on the map to filter the page; read `Sales`, `Sales last year`, `LFL growth`, `Baskets`, `Average basket` and `Discount rate`.

**CLI:** `python tools/drishti.py bi mq --model retail_sales@1 --select stores.COUNTRY_ISO2 --measures Sales` asks the model behind the report for `Sales` by country, as you.

**YAML:** `rupaka/reports/weekly-trading.report.yaml` binds the model `retail_sales@1`; each visual lists its wells (`values: [Sales]`).

## 5. Read like-for-like

A store is comparable from `COMPARABLE_FROM` (opening plus 364 days). The sales table flags each line (`IS_COMPARABLE`, and `IS_COMPARABLE_NEXT` for last year's rows), and the measure is a filtered sum:

```yaml
LFL growth: { expr: "ratio(calc(sum(sales.NET_AMOUNT), where = sales.IS_COMPARABLE), same_period_last_year(calc(sum(sales.NET_AMOUNT), where = sales.IS_COMPARABLE_NEXT), sales.SALE_DATE)) - 1", format: pct2 }
```

In the sample, store `RSTO-0006` opened recently and is excluded; the long-open stores `RSTO-0002` and `RSTO-0003` are included. This is an aggregation of supplied sales, not a forecast.

## 6. Promotions and stock

**UI:** open **Promotion review** (promotion share of sales, discount by mechanic) and **Stock-out list**; or the pivot presets `/pivot?preset=retail-promotion-view` and `retail-stock-cover`.

**CLI:** `python tools/drishti.py retail_sales promotions --mechanic percent_off`, `python tools/drishti.py retail_sales stock-outs --store RSTO-0002`.

## 7. Make your own view

In BI choose New report, model `retail_sales`, drag `products.CATEGORY_L1` to the axis and `Sales` to the values; open the **Product** hierarchy to drill from category to product. Save it in your workspace.
