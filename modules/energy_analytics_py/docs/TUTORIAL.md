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
level: intermediate
needs:
  modules: [energy_markets, energy_analytics_py]
  data: [power-price, power-load, gas-storage]
-->
# energy_analytics_py: tutorial

About 20 minutes with the module's own sample. Every step shows the screen, the command line and the YAML behind it. The figures are statistics of supplied data; nothing is priced or forecast.

## Step 1. Check the machine

**In the UI:** Admin, Modules, `energy_analytics_py`: a node that lacks a library refuses the module there with the same words as the command below.

**From the command line:**

```
python -m energy_analytics check
```

```
energy_analytics_py 0.2.0 on Python 3.13.15
  ok      numpy      needs >=2.0      installed 2.5.3
  ok      pandas     needs >=2.2      installed 3.0.6
  ok      polars     needs >=2.1      installed 2.2.0
  ok      scipy      needs >=1.13     installed 1.18.1
```

If one line says `MISSING` the command prints what to install and installs nothing. Fix it yourself, then run the check again. (The versions above are those of the machine the check ran on.)

**YAML:** the libraries are declared in `module.yaml`:

```yaml
python:
  version: "3.11"
  path: [python]
  host-requires:
    numpy: ">=2.0"
    pandas: ">=2.2"
    polars: ">=2.1"
    scipy: ">=1.13"
```

## Step 2. Load the energy_markets sample

**In the UI:** Admin, Modules, `energy_markets`, then switch to the Energy markets lens: the Home shows the loaded tables.

**From the command line:**

```
python tools/drishti.py energy_markets build
```

This loads 14 days of synthetic prices, load, mix, storage and outages.

**YAML:** the module reads these kinds of `energy_markets` (the inputs of each engine are in `engines/<id>.yaml`):

```yaml
inputs:
  power-price: { kinds: [ power-price ] }
  energy-hub: { kinds: [ energy-hub ] }
```

## Step 3. Compute the analytics for one day

**In the UI:** type `PVOL` and `<GO>`, or ask for a record by id. The engine host hands the energy_markets tables of the business date to the engine on its worker shell, the engine answers, and the host writes the produced kind. Seven hubs give 14 profiles (day-ahead and real-time), 49 correlation cells (7 x 7), 147 duration rows (7 hubs x 21 percentiles); four areas give 24 mix rows; six storage regions give six rows. Asking again for the same day replaces it, it does not duplicate it.

**From the command line:** there is nothing to start; the engines run on a request, when the inputs' data version changes, and daily at 06:30. The module lists what it computes:

```
python -m energy_analytics kinds
```

```
PPROF  price-profile     key HUB_ID + DELIVERY_DATE + PRICE_TYPE      reads power-price, energy-hub
PVOL   price-volatility  key HUB_ID + PRICE_TYPE                      reads power-price
HCORR  hub-correlation   key HUB_A + HUB_B + PRICE_TYPE               reads power-price
PDUR   price-duration    key HUB_ID + MONTH + PRICE_TYPE + PERCENTILE reads power-price
MIXSH  mix-share         key AREA_ID + DELIVERY_DATE + FUEL           reads generation-mix, energy-hub
LPFIT  load-price-fit    key HUB_ID + MONTH + PRICE_TYPE              reads power-price, power-load, energy-hub
SBAND  storage-band      key REGION + REPORT_DATE                     reads gas-storage
```

**YAML:** one engine's settings, `engines/energy-analytics-price-profile.yaml`:

```yaml
drishti:
  engines:
    energy-analytics-price-profile:
      enabled: true
      asks:
        refresh: { outputs: [ price-profile ], as: system }
      outputs:
        price-profile: { store: { lake: "${lake.root}/energy_analytics_py", table: price-profile, mode: by-snapshot } }
      triggers:
        - { on: data-version, ask: refresh }
      access:
        visibility: row-rules
```

## Step 4. Read a figure and its explanation

**In the UI:** type `PVOL PVL-ERCOT-HB-NORTH-20261206-DAY_AHEAD` and `<GO>`: the record page shows `VOLATILITY`, `OBSERVATIONS` (13 daily changes), the window (`2026-11-23` to `2026-12-06`), and `METHOD` and `INPUTS` in words.

**From the command line:**

```
python -m energy_analytics explain price-volatility
```

```
price-volatility (PVOL)
  key      HUB_ID + PRICE_TYPE
  id       VOL_ID
  reads    energy.power-price
  method   daily average of the hourly DAY_AHEAD prices (polars); on a calendar of days (pandas) the log change ln(P[t]/P[t-1]) between consecutive calendar days, only where both averages are above zero; VOLATILITY is the sample standard deviation (ddof 1) of the changes in the last 30 days, times sqrt(365) (numpy); no row below 5 changes
```

`zcat modules/energy_analytics_py/data/testdata/energy_analytics_py/price-volatility/price-volatility.2026-12-06.jsonl.gz | head -1` prints one shipped row.

**YAML:** the contract `packs/energy_analytics_py/contracts/price-volatility.contract.yaml` names the command word and the key:

```yaml
kind: price-volatility
mnemonic: PVOL
key: [HUB_ID, PRICE_TYPE]
id-pattern: [^PVL-]
dated-by: business_date
```

## Step 5. The price profile

**In the UI:** `PPROF PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD` (a Friday): average, on-peak (hours ending 7 to 22), off-peak, minimum, maximum and the hours above the threshold (100 by default). Sunday 6 December has no on-peak price: the field is empty, not zero.

**From the command line:** `python -m energy_analytics explain price-profile` prints the method and the constants. A request parameter `threshold` set to 40 counts more hours.

**YAML:** the constants are options of the request (`Params`: price type `DAY_AHEAD`, threshold 100, on-peak hours ending 7 to 22 on weekdays); each constant used is written into the `METHOD` of the rows it shapes.

## Step 6. Correlation and the duration curve

**In the UI:** `EACORR` opens the pivot of the correlation matrix (hub against hub). `PDUR PDC-ERCOT-HB-NORTH-202612-050` is the median price of December to date; the rows of one hub at percentiles 0, 5, ... 100 are its price duration curve: the price that was reached or exceeded in `EXCEEDED_PCT` percent of the hours.

**From the command line:**

```
python -m energy_analytics explain hub-correlation
python -m energy_analytics explain price-duration
```

**YAML:** the pivot preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  hub-correlation-matrix:
    title: Hub correlation matrix
    word: EACORR
    source: bi.energy_hub_correlation
    views:
      - id: hub-correlation-matrix-default
        rows: [HUB_A]
        columns: [HUB_B]
        values:
          - {measure: Correlation, as: Correlation}
```

## Step 7. Mix share and the load-price fit

**In the UI:** `MIXSH MXS-ERCOT-20261206-wind` is the share of wind in ERCOT's generation that day; every row of an area carries the area's low-carbon share. `LPFIT LPF-AESO-POOL-202612-DAY_AHEAD` gives the slope, the intercept and R squared of price on load for December to date (144 hours). A high R squared says price and load moved together; it does not say why.

**From the command line:** `python -m energy_analytics explain load-price-fit` states the minimum (24 joined hours) below which no row is written.

**YAML:** the fit reads two inputs, in `engines/energy-analytics-load-price-fit.yaml`:

```yaml
inputs:
  power-price: { kinds: [ power-price ] }
  power-load: { kinds: [ power-load ] }
  energy-hub: { kinds: [ energy-hub ] }
```

## Step 8. The storage band

**In the UI:** `SBAND SBD-Lower48-20261203`: working gas against the same week of earlier years. The sample holds one year of weekly reports, so `POSITION` is `NO_BAND` and `BAND_YEARS` is 0; the agency's published band is shown beside it (`AGENCY_*`). With earlier years loaded the own band fills in.

**From the command line:** `python -m energy_analytics explain storage-band`.

**YAML:** the position is a closed list in the contract (`storage-band.contract.yaml`): `ABOVE`, `WITHIN`, `BELOW`, `NO_BAND`.

## Step 9. A week of days

**In the UI:** ask for `as-of` 2026-12-02 and then 2026-12-03: each day is its own computation; volatility and correlation for each day use the 30 days up to that day. Look at the table by business date in the BI model "Price statistics".

**From the command line:** `as-of` is a request parameter of the engines; the module's CLI group (`kinds`, `explain`, `check`) has no date option.

**YAML:** the daily recomputation is the manifest's refresh:

```yaml
feeds:
  refresh:
    schedule: {at: "06:30", days: daily}
    kinds: all
```

## Step 10. Nothing to clean up

**In the UI:** Admin, Engines lists the seven engines of the module.

**From the command line:** none needed; the engines write only their own kinds through the engine host, and no scratch lake or results folder was made.

**YAML:** each output names its table in the module's lake folder (`outputs: ... store: { lake: "${lake.root}/energy_analytics_py", mode: by-snapshot }`).

## What to try next

Ask for a REAL_TIME price type (`price-type`), compare the correlation of day-ahead and real-time, change the threshold, and read the `METHOD` of each kind with `explain`. To see how the module is put together, read "How a pure-Python module works" in the guide.
