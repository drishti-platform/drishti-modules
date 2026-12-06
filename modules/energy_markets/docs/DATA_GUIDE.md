<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_markets: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector); the **real-source refresh scripts are
> written but not yet run against the live sources**. The tables below are the shipped contracts (`packs/energy_markets/contracts/`), generated from them. General rules (JSONL then
> Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `energy`. **Lake tables:** `energy.energy-hub`, `energy.power-price`, `energy.power-load`,
`energy.generation-mix`, `energy.gas-price`, `energy.gas-storage`, `energy.outage`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`.
Time columns: `DELIVERY_DATE` (the local market date) and `HOUR_ENDING` (1 to 24, local market time, 25 on a fall-back day), plus
`TS_UTC` (timestamp) so series from different time zones align. `business_date` equals `DELIVERY_DATE` for series tables.

## energy-hub (reference; key HUB_ID; id `EHUB-<code>`; dated snapshot)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HUB_ID | id | R | `EHUB-` + code (`^EHUB-`) e.g. `EHUB-ERCOT-HB-NORTH` |
| NAME | text | R | |
| KIND | code | R | `power-hub`, `power-zone`, `gas-hub`, `balancing-area`, `storage-region` |
| MARKET | text | R | operator or agency (EIA, CAISO, ERCOT, PJM, ENTSO-E, AESO, IESO ...) |
| AREA_ID | text | R | the operator's own area code (also used in the other tables) |
| COUNTRY_ISO2, ADMIN1_ISO | code | R, O | links to geography |
| TZ_NAME | text | R | IANA time zone of the market (link to geography `time-zone`) |
| LAT, LON | amount | O | map point |
| CURRENCY, PRICE_UNIT | code, text | R | `USD`, `$/MWh`; `EUR`, `EUR/MWh`; `$/MMBtu` |
| COMMODITY_REF | id | O | link to market_data `commodity` (for example Henry Hub natural gas) |

## power-price (key HUB_ID + DELIVERY_DATE + HOUR_ENDING + PRICE_TYPE; hourly, daily files)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PRICE_ID | id | R | `PWR-` + hub code + date + hour + type (`^PWR-`) |
| HUB_ID | id | R | link to `energy-hub` |
| DELIVERY_DATE | date | R | local market date |
| HOUR_ENDING | integer | R | 1 to 25 |
| TS_UTC | timestamp | R | start of the interval in UTC |
| PRICE_TYPE | code | R | `DAY_AHEAD`, `REAL_TIME`, `SETTLEMENT` (as the operator names it) |
| PRICE | amount | R | in the hub's `PRICE_UNIT`; may be negative |
| ENERGY_COMPONENT, CONGESTION_COMPONENT, LOSS_COMPONENT | amount | O | where the operator publishes the split |
| IS_REVISED | flag | R | true when the operator replaced an earlier value |

## power-load (key AREA_ID + DELIVERY_DATE + HOUR_ENDING)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LOAD_ID | id | R | `LOAD-` + area + date + hour |
| AREA_ID, HUB_ID | text, id | R, O | operator area; the area's hub row if any |
| DELIVERY_DATE, HOUR_ENDING, TS_UTC | date, integer, timestamp | R | as above |
| LOAD_MW | amount | O | actual demand in MW (null while not yet published) |
| FORECAST_MW | amount | O | the operator's own day-ahead forecast |
| FORECAST_AS_OF | timestamp | O | when that forecast was published |

## generation-mix (key AREA_ID + DELIVERY_DATE + HOUR_ENDING + FUEL)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| GEN_ID | id | R | `GEN-` + area + date + hour + fuel |
| AREA_ID, DELIVERY_DATE, HOUR_ENDING, TS_UTC | text, date, integer, timestamp | R | the area, the delivery date, the hour ending (1 to 25) and the interval start in UTC |
| FUEL | code | R | normalised: `gas`, `coal`, `nuclear`, `hydro`, `wind`, `solar`, `oil`, `biomass`, `storage`, `other`; the source's own label kept in SOURCE_FUEL |
| SOURCE_FUEL | text | R | |
| GENERATION_MW | amount | R | net generation; storage discharge positive, charge negative |

## gas-price (key HUB_ID + DELIVERY_DATE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| GASP_ID | id | R | `GAS-` + hub + date |
| HUB_ID | id | R | link to `energy-hub` (kind `gas-hub`) |
| DELIVERY_DATE | date | R | |
| PRICE | amount | R | `$/MMBtu` (spot, as published) |
| PRICE_TYPE | code | R | `SPOT`, `DAY_AHEAD` |

## gas-storage (key REGION + REPORT_DATE; weekly)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| GST_ID | id | R | `GST-` + region + report date |
| REGION | code | R | `Lower48`, `East`, `Midwest`, `Mountain`, `Pacific`, `SouthCentral`; EU countries for ENTSO-E/AGSI-style data if added |
| REPORT_DATE | date | R | week ending |
| WORKING_GAS_BCF | amount | R | working gas in storage, Bcf |
| NET_CHANGE_BCF | amount | O | change on the week |
| FIVE_YEAR_AVG_BCF, FIVE_YEAR_MIN_BCF, FIVE_YEAR_MAX_BCF | amount | O | the agency's own five-year band, as published (not recomputed) |

## outage (key OUTAGE_ID; one row per outage version)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| OUTAGE_ID | id | R | `OUT-` + source id (`^OUT-`) |
| AREA_ID | text | R | |
| UNIT_ID, UNIT_NAME | text | O | plant or unit |
| FUEL | code | R | as in generation-mix |
| CAPACITY_MW | amount | O | installed capacity |
| OUTAGE_MW | amount | O | capacity unavailable |
| OUTAGE_TYPE | code | R | `PLANNED`, `FORCED`, `UNKNOWN` |
| STATE | code | R | `ACTIVE`, `SCHEDULED`, `ENDED`, `CANCELLED` |
| START_TS_UTC, END_TS_UTC | timestamp | R, O | window; end null while open |
| VERSION | integer | R | source revision; later versions replace earlier ones as of their `business_date` |

## Keys, partitioning, history and contracts

- Series tables are **partitioned by `business_date`** (the delivery date); the loader appends the day's rows; revisions arrive as
  new rows with `IS_REVISED` or a higher `VERSION`, and as-of queries return the latest version published on or before the date.
- `energy-hub` is a dated snapshot, refreshed quarterly.
- **Cadence** (contract `cadence`): power-price and power-load hourly data loaded **daily** (day-ahead after publication, actuals
  next morning); generation-mix daily; gas-price daily on business days; gas-storage weekly (Thursday for the US); outage daily;
  energy-hub quarterly.
- **Contracts** (class `fundamental`): `PRICE`, `LOAD_MW` and `GENERATION_MW` are `amount` and finite; negative price allowed;
  `HOUR_ENDING` 1 to 25; `FUEL` from the enum; every `HUB_ID` must exist in `energy-hub`; `OUTAGE_MW <= CAPACITY_MW` flagged as a
  review point, not rejected.

## Joins to other modules

| Column | Joins to |
|---|---|
| energy-hub COUNTRY_ISO2, ADMIN1_ISO, TZ_NAME | geography `country`, `admin1`, `time-zone` (optional) |
| energy-hub COMMODITY_REF | market_data `commodity` (optional) |

## Sources and refresh

| Source | Kinds | Script | State | Cadence | Key needed |
|---|---|---|---|---|---|
| Synthetic generator | all seven | `tools/generate_data.py` (seeded, JSONL.gz) | **built** | on demand | none |
| EIA Open Data | power-load, generation-mix, gas-price, gas-storage (EIA publishes no nodal prices) | `tools/refresh_eia.py` | written, untested | daily; storage weekly | `EIA_API_KEY` |
| ENTSO-E | power-load, generation-mix, power-price, outage | `tools/refresh_entsoe.py` | written, untested | daily | `ENTSOE_TOKEN` |
| AESO | power-price, power-load, generation-mix | `tools/refresh_aeso.py` | written, untested | daily | `AESO_API_KEY` |
| IESO | power-price, power-load, generation-mix | `tools/refresh_ieso.py` | written, untested | daily | none expected |

## Loading

The generator and (later) each refresh script write `<test-data folder>/energy/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in
`${module.dir}/data/testdata/energy/<kind>/`. `python tools/drishti.py energy_markets build --lake <folder>` loads Delta
tables `energy.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `energy_markets_store` serves them. Tested
with the demo connector off. Example line (`power-price`, from the shipped data):

```json
{"PRICE_ID":"PWR-ERCOT-HB-NORTH-20261206-07-DA","HUB_ID":"EHUB-ERCOT-HB-NORTH","DELIVERY_DATE":"2026-12-06","HOUR_ENDING":7,"TS_UTC":"2026-12-06T12:00:00Z","PRICE_TYPE":"DAY_AHEAD","PRICE":37.46,"IS_REVISED":false,"business_date":"2026-12-06","source":"synthetic"}
```

## Sample data, public versus internal

- **Committed test data is synthetic look-alike**: hub names echo real market zones, every figure is invented by a fixed-seed model (a daily
  shape, a weekday effect, noise; a solar-belly dip at hubs with much solar, which can make prices negative). Tests never need a key or network.
- **Volumes** (every table under 10,000 rows): energy-hub 9 (one snapshot); power-price 4,704 (7 power hubs, 14 days, 24 hours, day-ahead and
  real-time); power-load 2,352; generation-mix 8,064 (four areas: ERCOT, CAISO, IESO, DE-LU; 14 days); gas-price 20 (two gas hubs, ten business
  days); gas-storage 156 (26 weekly reports, six regions); outage 296. About 520 KB compressed.
- **Real data** is fetched by the refresh scripts, once built, on a site with the keys. EIA is public domain; ENTSO-E, AESO and IESO terms are
  to be confirmed in the public-data audit, and their real extracts are **internal-only** until then.
