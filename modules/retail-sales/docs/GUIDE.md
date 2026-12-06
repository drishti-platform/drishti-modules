<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# retail-sales: guide

> **Planned design.** Commands, settings and screens are the intended shape; the module is not built.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, a lake section and the `geography` module installed:

```ini
[lake.retail]
root = ${site.dir}/lakes/retail
```

## 2. Install

**UI:** Admin, Modules, Available, `retail-sales`, Install (`geography` is installed with it). **CLI:**

```
python tools/drishti.py module install --file retail-sales-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, retail-sales, Roles); each entitled user activates it. Row rules can limit a user to a region's stores.

## 4. Configure through the app's `.ini`

```ini
[module.retail-sales]
enabled        = true
lake           = lake.retail
currency       = USD
fiscal-year-start = 02-01        # month-day the fiscal year starts
like-for-like-min-trading-days = 364   # a store is comparable after this many days open
week-start     = MONDAY
```

## 5. Load the data

```
python tools/drishti.py module data retail-sales generate --profile small    # seeded JSONL
python tools/drishti.py module data retail-sales build --lake lake.retail     # JSONL -> Delta
python tools/drishti.py module data retail-sales verify
```

## 6. Use it

**In the UI.** The Retail home shows the chosen date against the same weekday last year, a store map coloured by sales or growth, the
category mix, promotions running and stock-outs. Open the **retail sales** model in BI to build your own view; pivot presets give
sales by region and category and a promotion view. Click a store for its trading history.

**From the command line (planned):**

```
python tools/drishti.py cmd RSAL --filter "STORE_ID=RSTO-0042,SALE_DATE=2026-11-28" --by CATEGORY_L1
python tools/drishti.py cmd RPRM --filter "STATE=active"
python tools/drishti.py bi run retail-sales weekly-trading --week 2026-W48
```

**Like-for-like.** A store is comparable when it traded for the whole of both periods and for `like-for-like-min-trading-days`;
the model computes growth over comparable stores from the supplied sales (an aggregation, not a forecast).

## 7. Screens it adds

Retail home, Stores (map and grid), Products, Sales explorer, Baskets, Promotions, Stock, Like-for-like.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:retail   # the Retail home` (a Sutra, route or Home). To open it:

- **UI:** pick `retail-sales` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module retail-sales`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module retail-sales` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
