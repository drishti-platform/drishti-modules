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
  modules: [energy_markets]
  data: [energy-hub, power-price, power-load]
-->
# energy_markets: tutorial

Hands on, about twenty minutes: install the module, load its synthetic fourteen-day sample into a lake, look at a hub, a price, the
generation mix and gas storage, and pivot prices by hub and hour. Steps marked planned are not built. The data is synthetic,
and the module shows what operators publish: nothing is forecast or priced here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `energy_markets`, Install; then switch it on in your module list. `geography` is optional.

**From the command line:**

```
python tools/drishti.py module add energy_markets-0.1.3.dmod --reason "add energy_markets"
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

**In the UI:** Admin, Lakes lists the loaded `energy_markets` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.energy]
root = <lake folder>
```

`verify` prints the rows per kind (9 hubs, 4,704 prices, 2,352 loads, 8,064 generation rows, 20 gas prices, 156 storage rows, 296
outages). `build` writes Delta tables `energy.<kind>` partitioned by `business_date` (the delivery date).

## Step 3. Open a hub and a price

**In the UI:** `EHUB EHUB-ERCOT-HB-NORTH` shows the hub (market, area, time zone, price unit). `PWR PWR-ERCOT-HB-NORTH-20261204-07-DA` shows one
day-ahead hourly price. A negative price is valid and shown as published.

The `energy-hub` record page (example `EHUB EHUB-ERCOT-HB-NORTH`) shows: Hub, Kind, Market, Area, Time zone, Price unit. The `power-price` record page (example `PWR PWR-ERCOT-HB-NORTH-20261204-07-DA`) shows: Hub, Date, Hour ending, Type, Price.

**From the command line:**

```
python tools/drishti.py cmd PWR --filter "HUB_ID=EHUB-ERCOT-HB-NORTH,DELIVERY_DATE=2026-12-04"
python tools/drishti.py energy_markets lookup energy-hub EHUB-ERCOT-HB-NORTH
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: energy-hub
mnemonic: EHUB
key: [HUB_ID]
id-pattern: [^EHUB-]
dated-by: business_date
fields:
  - {name: HUB_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: KIND, type: text, presence: required, enum: [power-hub, power-zone, gas-hub, balancing-area, storage-region]}
  - {name: MARKET, type: text, presence: required}
---
kind: power-price
mnemonic: PWR
key: [HUB_ID, DELIVERY_DATE, HOUR_ENDING, PRICE_TYPE]
id-pattern: [^PWR-]
dated-by: business_date
fields:
  - {name: PRICE_ID, type: id, presence: required}
  - {name: HUB_ID, type: id, presence: required, link: energy-hub}
  - {name: DELIVERY_DATE, type: date, presence: required}
  - {name: HOUR_ENDING, type: integer, presence: required}
```

## Step 4. Load against the operator's forecast

**In the UI:** `PLOAD LOAD-ERCOT-20261204-07` shows `LOAD_MW` beside the operator's own `FORECAST_MW` and the time that forecast was published. The
forecast is data the operator supplied; the module computes none.

The `power-load` record page (example `PLOAD LOAD-ERCOT-20261204-07`) shows: Area, Date, Hour ending, Load, MW, Forecast, MW.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: power-load
mnemonic: PLOAD
key: [AREA_ID, DELIVERY_DATE, HOUR_ENDING]
id-pattern: [^LOAD-]
dated-by: business_date
fields:
  - {name: LOAD_ID, type: id, presence: required}
  - {name: AREA_ID, type: text, presence: required}
  - {name: HUB_ID, type: id, presence: optional, link: energy-hub}
  - {name: DELIVERY_DATE, type: date, presence: required}
```

**From the command line:**

```
python tools/drishti.py energy_markets kinds
```

## Step 5. Generation mix and outages

**In the UI:** `PGEN GEN-DE-LU-20261204-07-wind` shows one fuel in one hour (the source's own label is kept in `SOURCE_FUEL`; storage discharge is
positive, charge negative). `OUTG OUT-PJM-20261204-004` shows an outage with its type (`PLANNED`, `FORCED`, `UNKNOWN`) and window.

The `generation-mix` record page (example `PGEN GEN-DE-LU-20261204-07-wind`) shows: Area, Date, Hour ending, Fuel, Generation, MW. The `outage` record page (example `OUTG OUT-PJM-20261204-004`) shows: Area, Unit, Fuel, Outage, MW, Type, State.

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: generation-mix
mnemonic: PGEN
key: [AREA_ID, DELIVERY_DATE, HOUR_ENDING, FUEL]
id-pattern: [^GEN-]
dated-by: business_date
fields:
  - {name: GEN_ID, type: id, presence: required}
  - {name: AREA_ID, type: text, presence: required}
  - {name: DELIVERY_DATE, type: date, presence: required}
  - {name: HOUR_ENDING, type: integer, presence: required}
---
kind: outage
mnemonic: OUTG
key: [OUTAGE_ID, VERSION]
id-pattern: [^OUT-]
dated-by: business_date
fields:
  - {name: OUTAGE_ID, type: id, presence: required}
  - {name: AREA_ID, type: text, presence: required}
  - {name: UNIT_ID, type: text, presence: optional}
  - {name: UNIT_NAME, type: text, presence: optional}
```

**From the command line:**

```
python tools/drishti.py energy_markets kinds
```

## Step 6. Gas and storage

**In the UI:** `GASP GAS-EIA-HENRY-HUB-20261204` is Henry Hub spot in $/MMBtu. `GSTO GST-Lower48-20261203` is the week's working gas in Bcf with the agency's
own five-year band, shown as published and never recomputed.

The `gas-price` record page (example `GASP GAS-EIA-HENRY-HUB-20261204`) shows: Hub, Date, Type, Price. The `gas-storage` record page (example `GSTO GST-Lower48-20261203`) shows: Region, Week ending, Working gas, Bcf, Net change, Bcf.

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: gas-price
mnemonic: GASP
key: [HUB_ID, DELIVERY_DATE]
id-pattern: [^GAS-]
dated-by: business_date
fields:
  - {name: GASP_ID, type: id, presence: required}
  - {name: HUB_ID, type: id, presence: required, link: energy-hub}
  - {name: DELIVERY_DATE, type: date, presence: required}
  - {name: PRICE, type: amount, presence: required}
---
kind: gas-storage
mnemonic: GSTO
key: [REGION, REPORT_DATE]
id-pattern: [^GST-]
dated-by: business_date
fields:
  - {name: GST_ID, type: id, presence: required}
  - {name: REGION, type: text, presence: required}
  - {name: REPORT_DATE, type: date, presence: required}
  - {name: WORKING_GAS_BCF, type: amount, presence: required}
```

**From the command line:**

```
python tools/drishti.py energy_markets kinds
```

## Step 7. Pivot and BI

**In the UI:** Open the pivot preset `ENPRICE` (rows: hub; columns: hour ending; value: average price) or `ENMIX` (rows: area, fuel; value: generation in
GWh). The BI models are "Power market day", "Gas storage review" and "Outage list" (`tables/energy/`).

**From the command line:** the presets open from the command box by their word; the rows behind them are checked with `python tools/drishti.py energy_markets verify`, as in step 2.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/energy_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-04 --days 14 --seed 20261206
```

The same seed gives the same rows. Real-source scripts (EIA, ENTSO-E, AESO, IESO) are written and not yet run against the live sources; their keys go in the site's
`secrets.env`, never in the module.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

With `geography` installed, join a hub to its country: `join energy-hub to geography.country on COUNTRY_ISO2`. The price and load
time-series panels and the hub map are planned.
