<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-analytics-py: tutorial

> Version 0.1.0. About 20 minutes with the module's own sample. Each step shows the command line, the screen and, where it applies, the YAML or output.

## Step 1. Check the machine

```
python -m energy_analytics check
```

You should see `ok` for numpy, pandas, polars, pyarrow, deltalake, scipy and `drishti_lake`. If one says `MISSING` the command prints what to install and
installs nothing. Fix it yourself, then run the check again.

## Step 2. Make a scratch lake from the energy-markets sample

The module reads the energy-markets tables, so they must be in a lake. With the energy-markets CLI group (any scratch folder you own, as an absolute path):

```
python tools/drishti.py energy-markets build --lake <scratch>/lake
```

This loads 14 days of synthetic prices, load, mix, storage and outages into `<scratch>/lake/energy/<kind>`.

## Step 3. Run the analytics for one day

```
python -m energy_analytics run --lake <scratch>/lake --as-of 2026-12-06
```

Expected output, one line per kind (rows for the shipped sample):

```
price-profile     ok      14 rows  .../energy-analytics-py-results/price-profile/price-profile.2026-12-06.jsonl.gz
price-volatility  ok       7 rows  ...
hub-correlation   ok      49 rows  ...
price-duration    ok     147 rows  ...
mix-share         ok      24 rows  ...
load-price-fit    ok       7 rows  ...
storage-band      ok       6 rows  ...
```

Seven hubs give 14 profiles (day-ahead and real-time), 49 correlation cells (7 x 7), 147 duration rows (7 hubs x 21 percentiles); four areas give 24 mix
rows; six storage regions give six rows. Run `price-volatility` alone with `--only price-volatility`; run it again and the day is replaced, not duplicated.

## Step 4. Read a figure and its explanation

```
python tools/drishti.py energy-analytics-py explain price-volatility
zcat <scratch>/lake/energy-analytics-py-results/price-volatility/price-volatility.2026-12-06.jsonl.gz | head -1
```

The row carries `VOLATILITY`, `OBSERVATIONS` (13 daily changes), the window (`2026-11-23` to `2026-12-06`), and `METHOD` and `INPUTS` in words. In the UI,
type `PVOL PVL-ERCOT-HB-NORTH-20261206-DAY_AHEAD` and `<GO>`: the record page shows the same fields.

## Step 5. The price profile

`PPROF PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD` (a Friday): average, on-peak (hours ending 7 to 22), off-peak, minimum, maximum and the hours above the
threshold (100 by default). Sunday 6 December has no on-peak price: the field is empty, not zero. Try `--threshold 40` to count more hours.

## Step 6. Correlation and the duration curve

`EACORR` opens the pivot of the correlation matrix (hub against hub). `PDUR PDC-ERCOT-HB-NORTH-202612-050` is the median price of December to date; the
rows of one hub at percentiles 0, 5, ... 100 are its price duration curve: the price that was reached or exceeded in `EXCEEDED_PCT` percent of the hours.

## Step 7. Mix share and the load-price fit

`MIXSH MXS-ERCOT-20261206-wind` is the share of wind in ERCOT's generation that day; every row of an area carries the area's low-carbon share. `LPFIT
LPF-AESO-POOL-202612-DAY_AHEAD` gives the slope, the intercept and R squared of price on load for December to date (144 hours). A high R squared says price
and load moved together; it does not say why.

## Step 8. The storage band

`SBAND SBD-Lower48-20261203`: working gas against the same week of earlier years. The sample holds one year of weekly reports, so `POSITION` is `NO_BAND` and
`BAND_YEARS` is 0; the agency's published band is shown beside it (`AGENCY_*`). With earlier years loaded the own band fills in.

## Step 9. Run a week

```
python -m energy_analytics run --lake <scratch>/lake --as-of 2026-12-02
python -m energy_analytics run --lake <scratch>/lake --as-of 2026-12-03
```

Each run adds a business date; volatility and correlation for each day use the 30 days up to that day. Look at the table by business date in the BI model
"Price statistics".

## Step 10. Remove the scratch lake

Delete the scratch folder you made. Nothing else was written: the worker keeps to `<lake>/energy-analytics-py/` and its own results folder.

## What to try next

Run for a REAL_TIME price type (`--price-type REAL_TIME`), compare the correlation of day-ahead and real-time, change the threshold, and read the `METHOD` of
each kind with `explain`. To see how the module is put together, read "How a pure-Python module works" in the guide.
