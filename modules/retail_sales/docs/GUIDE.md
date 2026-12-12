<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail_sales: guide

> **Version 0.1.0 (coded).** What is described here exists in the module's files. Steps that need a running server have not been run end to end
> yet (full testing comes later); the few *planned* items are marked.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, a lake section and the `geography` module installed:

```ini
[lake.retail]
root = ${site.dir}/lakes/retail
```

Python for the data tools is the install's own interpreter with the Drishti Lake wheel on its path (nothing is installed by the module).

## 2. Install

**UI:** Admin, Modules, Available, `retail_sales`, Install (`geography` is installed with it). **CLI:**

```
python tools/drishti.py module add retail_sales-0.1.0.dmod --reason "add retail_sales"
python tools/drishti.py module list
```

To build the `.dmod` from source: `mvn verify -Ddrishti.home=<install>` in `modules/retail_sales` (the parent is the framework's pinned SDK).

## 3. Enable per user

Entitle roles (Admin, Modules, retail_sales, Roles); each entitled user activates it. Row rules can limit a user to a region's stores
(a rule on the table `retail.store_dim`, for example `$.ADMIN1_ISO in user.desks`, set by the site's administrators).

## 4. Configure through the app's `.ini`

```ini
[module.retail_sales]
enabled        = true
lake           = lake.retail
currency       = USD
fiscal-year-start = 02-01        # month-day the fiscal year starts (the generator and the BI model use 02-01)
like-for-like-min-trading-days = 364   # a store is comparable after this many days open (the loader sets store.COMPARABLE_FROM)
week-start     = MONDAY
```

## 5. Load the data

The three data tools are in the module's `tools/`; folders come from the command line or the environment, never from fixed paths:

```
export DRISHTI_RETAIL_OUT=<folder for generated JSONL>
python modules/retail_sales/tools/generate_data.py --profile sample      # seeded JSONL (sample, small, standard, large)
python tools/drishti.py retail_sales verify --data $DRISHTI_RETAIL_OUT   # every row against the contracts, plus the relationship checks
python tools/drishti.py retail_sales build --data $DRISHTI_RETAIL_OUT --lake <the [lake.retail] root>     # JSONL -> Delta
```

The committed sample is in `modules/retail_sales/data/testdata` (use it as `--data`). The planned framework form is
`module data retail_sales generate|build|verify`. For real data, point your export jobs at the landing folder (JSONL, one file per kind and date named
`<kind>.<YYYY-MM-DD>.jsonl.gz`).

## 6. Use it

**In the UI.** The Retail home shows the stores, the promotions, the stock-outs, load freshness and what needs attention. Open the **retail sales**
model in BI to build your own view; the three reports (weekly trading, promotion review, stock-out list) are ready to open; pivot presets give
sales by region and category, a promotion view and stock cover by store. Click a store on the map to filter and drill. A page for each record opens
from its command-bar word.

**Like-for-like.** A store is comparable when it traded for the whole of both periods and for `like-for-like-min-trading-days`; the model flags
each sales line (`IS_COMPARABLE`, `IS_COMPARABLE_NEXT`) from the store's `COMPARABLE_FROM` date and computes `LFL growth` over comparable stores from
the supplied sales (an aggregation, not a forecast).

## COMMANDS

**Command bar.** Type the word, then `<GO>`.

```
RSTO RSTO-0002                                   a store
RSTO where COUNTRY_ISO2 == 'US'                  stores in the US
RPRD where CATEGORY_L1 == 'Grocery'              products of a category
RSAL where STORE_ID == 'RSTO-0002' and SALE_DATE == '2026-11-28'     one store's sales lines of a day
RPRM where MECHANIC == 'percent_off'             promotions by mechanic
RSTK where IS_OUT_OF_STOCK == true               stock-outs
RCUS RCUS-000001   ·   RCAL 2026-11-28           a customer; a calendar day
```

**Command line.** The `retail` group (`cli/retail_sales_cli.py`), reading the server as you:

```
python tools/drishti.py retail_sales about
python tools/drishti.py retail_sales stores --country US --format super
python tools/drishti.py retail_sales products --category Grocery --brand Meadowfield
python tools/drishti.py retail_sales promotions --mechanic percent_off
python tools/drishti.py retail_sales sales --store RSTO-0002 --date 2026-11-28 --limit 20
python tools/drishti.py retail_sales stock-outs --store RSTO-0002 --date 2026-11-30
python tools/drishti.py retail_sales show store RSTO-0002
python tools/drishti.py bi mq --model retail_sales@1 --select stores.COUNTRY_ISO2 --measures Sales   # the generic BI command, on the module's model
```

All list commands take `--limit N` and `--json`.

**Rachana functions** (in a Sutra panel, a table's calculated column or a console formula): `retail_growth(current, prior)`,
`retail_lfl_flag(saleDate, comparableFrom)`, `retail_basket_value(netAmount, baskets)`.

```
retail_growth(1100, 1000)                         0.1
retail_lfl_flag('2026-11-28', '2025-05-01')       true
retail_basket_value(7180, 410)                    17.51
```

**BI and pivot.** Measures of the model (`Sales`, `Units`, `Baskets`, `Average basket`, `Discount rate`, `Promotion share`, `Sales growth`, `LFL growth`,
`Sales YTD`, `On hand`, `Stock-out rate`, ...) are used by name in reports and pivots; pivot presets open with `/pivot?preset=retail_sales_by_region_category`,
`retail-promotion-view` and `retail-stock-cover`. Typed in a pivot's Values: `calc(sum(NET_AMOUNT), where = PROMO_ID != null) / sum(NET_AMOUNT)`.

**API.** The module's own calls (pages reach them through `/m/retail_sales/api/`):

```
GET /api/v1/retail_sales/about        {id, version, landing, kinds, status}
GET /api/v1/retail_sales/surface     {words, cli, functions, api}
```

Everything else is the framework's generic API: `GET /api/v1/search?q=RSAL where STORE_ID == 'RSTO-0002'`,
`GET /api/v1/entities/store/RSTO-0002/raw`, `GET /api/v1/bi/models`.

**GenUI and MCP.** No tools in 0.1.0 (planned).

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `retail_growth` | `current, prior` | growth of current over prior as a fraction ((current - prior) / prior); null when prior is zero or missing | `retail_growth(NET_AMOUNT, prior)` | `retail_growth(1100, 1000) = 0.1` |
| `retail_lfl_flag` | `saleDate, comparableFrom` | true when a sale date falls on or after the store's comparable-from date (ISO dates) | `retail_lfl_flag(SALE_DATE, COMPARABLE_FROM)` | `retail_lfl_flag('2026-11-28', '2025-05-01') = true` |
| `retail_basket_value` | `netAmount, baskets` | average basket value: net amount over the number of baskets; null when no baskets | `retail_basket_value(NET_AMOUNT, BASKETS)` | `retail_basket_value(7180, 410) = 17.51219512195122` |

<!-- commands:end -->

## 8. Screens it adds

Retail home, a page for each kind (Store, Product, Promotion, Customer, Sales line, Stock position, Calendar day), the three BI reports and the three
pivot presets. *Planned:* a store map page, a basket explorer and a like-for-like waterfall as module pages.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:retail_sales` (a Sutra, route or Home). To open it:

- **UI:** pick `retail_sales` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module retail_sales`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module retail_sales` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
