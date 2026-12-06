<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-analytics-py: data guide

> **Built in 0.1.0** (the Python worker, seven output kinds with contracts, Sutras and BI tables, the sample and its tests). The tables below are the
> shipped contracts (`packs/energy-analytics-py/contracts/`), generated from them. General rules (JSONL then Delta then connector, `business_date`,
> as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `energy-analytics-py`. **Lake tables:** `energy-analytics-py.price-profile`, `energy-analytics-py.price-volatility`,
`energy-analytics-py.hub-correlation`, `energy-analytics-py.price-duration`, `energy-analytics-py.mix-share`, `energy-analytics-py.load-price-fit`,
`energy-analytics-py.storage-band`. Presence: R required, O optional. System columns on every table: `business_date` (the day the run was made for),
`source` (`energy-analytics-py 0.1.0`) and `loaded_at`.

**Every row explains itself.** `METHOD` states the statistic and its constants in words; `INPUTS` names the energy-markets tables, the price type and
the dates and row counts the figure was computed from. Both are required on every row of every kind. These are **statistics on supplied data**: nothing
here prices, forecasts or learns.

**Which library does what**

| Library | Used for | Outputs |
|---|---|---|
| polars | group-bys and joins | price-profile, mix-share, the joins of load-price-fit, the daily averages of price-volatility, hub-correlation and price-duration |
| numpy | the maths | price-volatility (log changes, standard deviation), price-duration (percentiles), the common-day counts of hub-correlation |
| pandas | calendar work | price-volatility (daily calendar), hub-correlation (days side by side), storage-band (ISO weeks) |
| scipy | statistics | load-price-fit (`scipy.stats.linregress`) |

## price-profile (key HUB_ID + DELIVERY_DATE + PRICE_TYPE; id `PPF-`; one row per hub, day and price type)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PROFILE_ID | id | R | `PPF-` + hub code + date + price type (`^PPF-`) |
| HUB_ID | id | R | link to energy-markets `energy-hub` |
| DELIVERY_DATE | date | R | the market date of the profile |
| PRICE_TYPE | code | R | `DAY_AHEAD`, `REAL_TIME`, `SETTLEMENT`: the series the hours came from |
| HOURS | integer | R | hourly prices in the day (23, 24 or 25) |
| AVG_PRICE | amount | R | mean of all hours, in the hub's price unit |
| PEAK_PRICE | amount | O | mean of hours ending 7 to 22 on Monday to Friday; empty on a weekend (no holiday calendar) |
| OFFPEAK_PRICE | amount | O | mean of the other hours |
| MIN_PRICE, MAX_PRICE | amount | R | lowest and highest hour |
| HOURS_ABOVE | integer | R | hours with a price above THRESHOLD |
| THRESHOLD | amount | R | the threshold used (default 100, in the hub's own unit; `--threshold`) |
| PRICE_UNIT | text | O | the hub's price unit from `energy-hub` (`$/MWh`, `EUR/MWh`) |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

## price-volatility (key HUB_ID + PRICE_TYPE; id `PVL-`; one row per hub for the day the run is for)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| VOL_ID | id | R | `PVL-` + hub code + date + price type (`^PVL-`) |
| HUB_ID | id | R | link to `energy-hub` |
| PRICE_TYPE | code | R | the price series (default `DAY_AHEAD`) |
| WINDOW_DAYS | integer | R | the window length in calendar days (30) |
| WINDOW_FROM, WINDOW_TO | date | R | the first and last day with data inside the window |
| OBSERVATIONS | integer | R | daily log changes in the window (at least 5: below that no row is written) |
| DAILY_VOLATILITY | amount | R | sample standard deviation (ddof 1) of the daily log changes |
| VOLATILITY | amount | R | DAILY_VOLATILITY times the square root of ANNUALISATION_DAYS; a ratio (0.35 = 35 percent a year) |
| ANNUALISATION_DAYS | integer | R | 365: power trades every day |
| MEAN_LOG_CHANGE | amount | R | mean of the daily log changes |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

Formula: with `P[t]` the daily average of the hourly prices, `r[t] = ln(P[t] / P[t-1])` between consecutive calendar days where both are above zero;
`VOLATILITY = stdev(r over the last 30 days, ddof 1) * sqrt(365)`. Days with a zero or negative average, and gaps, give no change.

## hub-correlation (key HUB_A + HUB_B + PRICE_TYPE; id `HCR-`; the matrix as long-form rows, every ordered pair)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CORR_ID | id | R | `HCR-` + hub codes + date (`^HCR-`) |
| HUB_A, HUB_B | id | R | the two hubs (links to `energy-hub`); the diagonal (a hub with itself) is 1 |
| PRICE_TYPE | code | R | the price series |
| WINDOW_DAYS | integer | R | 30 |
| WINDOW_FROM, WINDOW_TO | date | R | the first and last day of the daily table |
| OBSERVATIONS | integer | R | days both hubs have a price (at least 5, else no row) |
| CORRELATION | amount | R | Pearson coefficient of the daily average prices (levels), -1 to 1 |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

## price-duration (key HUB_ID + MONTH + PRICE_TYPE + PERCENTILE; id `PDC-`; 21 rows per hub for the month to date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| DUR_ID | id | R | `PDC-` + hub code + month + percentile (`^PDC-`) |
| HUB_ID | id | R | link to `energy-hub` |
| MONTH | text | R | `YYYY-MM`, the month of the day the run is for (month to date) |
| PRICE_TYPE | code | R | the price series |
| PERCENTILE | integer | R | 0 to 100 in steps of 5 |
| EXCEEDED_PCT | amount | R | 100 minus PERCENTILE: the share of hours at or above PRICE |
| PRICE | amount | R | `numpy.percentile` (linear interpolation) of the month's hourly prices |
| HOURS | integer | R | hourly prices in the month so far |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

## mix-share (key AREA_ID + DELIVERY_DATE + FUEL; id `MXS-`; one row per area, day and fuel)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| MIX_ID | id | R | `MXS-` + area + date + fuel (`^MXS-`) |
| AREA_ID | text | R | the operator area of `generation-mix` (also the AREA_ID of its hubs) |
| HUB_IDS | text | O | the `energy-hub` ids of the area, comma separated; empty when the area has no hub row |
| DELIVERY_DATE | date | R | |
| FUEL | code | R | normalised fuel as in `generation-mix` |
| GENERATION_MWH | amount | R | the day's generation of the fuel (each hourly MW row counts one hour) |
| HOURS | integer | R | distinct hours the fuel has in the day |
| IS_LOW_CARBON | flag | R | true for nuclear, hydro, wind, solar (biomass, storage and other are not counted) |
| SHARE_PCT | amount | R | 100 x GENERATION_MWH / AREA_TOTAL_MWH |
| AREA_LOW_CARBON_SHARE_PCT | amount | R | the low-carbon fuels' share of the area's day, the same on every row of the area |
| AREA_TOTAL_MWH | amount | R | net generation of the area's day (a storage charge lowers it) |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

## load-price-fit (key HUB_ID + MONTH + PRICE_TYPE; id `LPF-`; one row per hub, month to date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FIT_ID | id | R | `LPF-` + hub code + month + price type (`^LPF-`) |
| HUB_ID | id | R | link to `energy-hub` |
| AREA_ID | text | R | the hub's operator area, whose load is used |
| MONTH | text | R | `YYYY-MM` |
| PRICE_TYPE | code | R | the price series |
| OBSERVATIONS | integer | R | hours with both a price and a load (at least 24, else no row) |
| SLOPE | amount | R | price change per MW of load (the unit of the hub's price per MW) |
| INTERCEPT | amount | R | the fitted price at zero load |
| R_SQUARED | amount | R | squared correlation of price and load, 0 to 1 |
| P_VALUE | amount | R | two-sided p-value of the slope (`scipy.stats.linregress`) |
| SLOPE_STDERR | amount | R | standard error of the slope |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

A fit describes how price and load moved together in the month so far. It is not a cause and not a forecast.

## storage-band (key REGION + REPORT_DATE; id `SBD-`; the latest weekly report of each region)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BAND_ID | id | R | `SBD-` + region + report date (`^SBD-`) |
| REGION | code | R | as in `gas-storage` |
| REPORT_DATE | date | R | week ending of the report compared |
| ISO_WEEK | integer | R | the ISO week of the year the report is put on |
| WORKING_GAS_BCF | amount | R | working gas, Bcf |
| BAND_YEARS | integer | R | earlier years found for the same ISO week (up to 5); 0 means no band |
| BAND_MIN_BCF, BAND_MAX_BCF, BAND_AVG_BCF | amount | O | minimum, maximum, mean of the same ISO week of those years, from the lake's own history |
| VS_BAND_AVG_BCF, VS_BAND_AVG_PCT | amount | O | the report minus the band average, in Bcf and in percent |
| POSITION | code | R | `ABOVE`, `WITHIN`, `BELOW` the band, or `NO_BAND` |
| AGENCY_MIN_BCF, AGENCY_MAX_BCF, AGENCY_AVG_BCF | amount | O | the agency's own five-year band, copied as published, never recomputed |
| AGENCY_POSITION | code | R | `ABOVE`, `WITHIN`, `BELOW` the agency's band, or `NO_BAND` |
| METHOD | text | R | the statistic and its constants in words |
| INPUTS | text | R | the energy-markets tables, price type, dates and row counts the figure was computed from |

The shipped sample holds one year of weekly reports (June to December 2026), so its own band is empty (`NO_BAND`); the agency band beside it is
the figure the sample can show. With two or more years in the lake the band fills in.

## Keys, partitioning and history

- Each run is for **one business date** (`--as-of`) and writes `<kind>.<YYYY-MM-DD>.jsonl.gz` per kind; the loader replaces that date's rows
  (replace-date), so a rerun of a day gives the same rows and never duplicates. Partition column: `business_date`.
- Rolling figures (volatility, correlation, the month to date of duration and fit) are rolling by running the day each business day: the history of a
  rolling figure is the table's earlier dates. A backfill is one run per past day.
- **Inputs not found.** An output whose energy-markets table is missing is skipped and the run says which table and where it looked; the other outputs
  still run (exit code 2).
- **Cadence:** daily, after the energy-markets load of the business day.

## Joins to other modules

| Column | Joins to |
|---|---|
| HUB_ID, HUB_A, HUB_B | energy-markets `energy-hub` |
| REGION | energy-markets `gas-storage` |
| AREA_ID | energy-markets `generation-mix` and `power-load` |

## Loading

The worker reads `<lake>/energy/<kind>` (the energy-markets tables), writes the JSONL, and loads it into `<lake>/energy-analytics-py/<kind>` with the
Drishti Lake Python loader; the pack's delta connector `energy-analytics-py-store` serves the tables. The module ships a sample of its own output in
`${module.dir}/data/testdata/energy-analytics-py/<kind>/` (made from the energy-markets sample by `tools/generate_data.py`). Example line
(`price-volatility`):

```json
{"VOL_ID":"PVL-AESO-POOL-20261206-DAY_AHEAD","HUB_ID":"EHUB-AESO-POOL","PRICE_TYPE":"DAY_AHEAD","WINDOW_DAYS":30,"WINDOW_FROM":"2026-11-23","WINDOW_TO":"2026-12-06","OBSERVATIONS":13,"DAILY_VOLATILITY":0.083405,"VOLATILITY":1.593443,"ANNUALISATION_DAYS":365,"MEAN_LOG_CHANGE":-0.000709,"METHOD":"daily average of the hourly DAY_AHEAD prices (polars); ...","INPUTS":"energy.power-price DAY_AHEAD 2026-11-23..2026-12-06 (2352 rows)","business_date":"2026-12-06","source":"energy-analytics-py 0.1.0"}
```

The sample data is synthetic (energy-markets' generator), so the statistics describe invented figures; the volatility of a synthetic series is high
because the generator's prices swing from day to day.
