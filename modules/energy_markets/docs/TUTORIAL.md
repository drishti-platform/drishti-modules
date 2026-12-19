<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_markets: tutorial

Hands on, about twenty minutes: install the module, load its synthetic fourteen-day sample into a lake, look at a hub, a price, the
generation mix and gas storage, and pivot prices by hub and hour. Steps marked planned are not built. The data is synthetic,
and the module shows what operators publish: nothing is forecast or priced here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `energy_markets`, Install; then switch it on in your module list. `geography` is optional.

**From the command line:**

```
python tools/drishti.py module add energy_markets-0.1.0.dmod --reason "add energy_markets"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: energy_markets
landing: "home:energy_markets"
requires:
  optional:
    geography: ">=0.1 <1"
    market_data: ">=1.0 <2"
provides:
  kinds:
    energy_markets: [energy-hub, power-price, power-load, generation-mix, gas-price, gas-storage, outage]
```

## Step 2. Check and load the sample

```
python tools/drishti.py energy_markets verify
python tools/drishti.py energy_markets build --lake <lake folder>
```

Printed:

```
energy-hub: 9 rows checked
power-price: 4704 rows checked
power-load: 2352 rows checked
generation-mix: 8064 rows checked
gas-price: 20 rows checked
gas-storage: 156 rows checked
outage: 296 rows checked
```

```ini
[lake.energy]
root = <lake folder>
```

`verify` prints the rows per kind (9 hubs, 4,704 prices, 2,352 loads, 8,064 generation rows, 20 gas prices, 156 storage rows, 296
outages). `build` writes Delta tables `energy.<kind>` partitioned by `business_date` (the delivery date).

## Step 3. Open a hub and a price

**In the UI:** `EHUB EHUB-ERCOT-HB-NORTH` shows the hub (market, area, time zone, price unit). `PWR PWR-ERCOT-HB-NORTH-20261206-07-DA` shows one
day-ahead hourly price. A negative price is valid and shown as published.

**From the command line:**

```
python tools/drishti.py cmd PWR --filter "HUB_ID=EHUB-ERCOT-HB-NORTH,DELIVERY_DATE=2026-12-06"
python tools/drishti.py energy_markets lookup energy-hub EHUB-ERCOT-HB-NORTH
```

## Step 4. Load against the operator's forecast

`PLOAD LOAD-ERCOT-20261206-07` shows `LOAD_MW` beside the operator's own `FORECAST_MW` and the time that forecast was published. The
forecast is data the operator supplied; the module computes none.

## Step 5. Generation mix and outages

`PGEN GEN-DE-LU-20261206-07-wind` shows one fuel in one hour (the source's own label is kept in `SOURCE_FUEL`; storage discharge is
positive, charge negative). `OUTG OUT-PJM-20261206-000` shows an outage with its type (`PLANNED`, `FORCED`, `UNKNOWN`) and window.

## Step 6. Gas and storage

`GASP GAS-EIA-HENRY-HUB-20261204` is Henry Hub spot in $/MMBtu. `GSTO GST-Lower48-20261203` is the week's working gas in Bcf with the agency's
own five-year band, shown as published and never recomputed.

## Step 7. Pivot and BI

Open the pivot preset `ENPRICE` (rows: hub; columns: hour ending; value: average price) or `ENMIX` (rows: area, fuel; value: generation in
GWh). The BI models are "Power market day", "Gas storage review" and "Outage list" (`tables/energy/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  price-by-hub-by-hour:
    title: Price by hub by hour
    word: ENPRICE
    source: bi.energy_power_price
    views:
    - id: price-by-hub-by-hour-default
      rows: [HUB_ID]
      columns: [HOUR_ENDING]
      values:
      - {measure: Average price, as: Average price}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/energy_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows. Real-source scripts (EIA, ENTSO-E, AESO, IESO) are written and not yet run against the live sources; their keys go in the site's
`secrets.env`, never in the module.

## What to try next

With `geography` installed, join a hub to its country: `join energy-hub to geography.country on COUNTRY_ISO2`. The price and load
time-series panels and the hub map are planned.
