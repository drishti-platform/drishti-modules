<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset-management: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/asset-management/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `assets`. **Lake tables:** `assets.am-benchmark`, `assets.am-fund`, `assets.am-holding`, `assets.am-benchmark-constituent`, `assets.am-exposure`, `assets.am-lookthrough`, `assets.am-nav`, `assets.am-performance`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## am-benchmark (key BENCHMARK_ID; id `ABM-<...>`; dated snapshot)

A reference index a fund is measured against, with its provider and currency. One row per benchmark per business date, keyed by BENCHMARK_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BENCHMARK_ID | id | R | Benchmark id: ABM- and a number |
| NAME | text | R | Index name (invented in the sample) |
| PROVIDER | text | R | The index provider |
| ASSET_CLASS | code | R | EQUITY, FIXED_INCOME or MONEY_MARKET (one of `EQUITY`, `FIXED_INCOME`, `MONEY_MARKET`) |
| CURRENCY | code | R | ISO 4217 currency |

## am-fund (key FUND_ID; id `AFD-<...>`; dated snapshot)

A fund or mandate with its strategy, base currency, domicile, benchmark and manager. One row per fund per business date, keyed by FUND_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FUND_ID | id | R | Fund id: AFD- and a number |
| NAME | text | R | Fund name (invented in the sample) |
| STRATEGY | code | R | EQUITY, FIXED_INCOME, MULTI_ASSET or MONEY_MARKET (one of `EQUITY`, `FIXED_INCOME`, `MULTI_ASSET`, `MONEY_MARKET`) |
| BASE_CURRENCY | code | R | ISO 4217 base currency |
| DOMICILE | code | R | Country of domicile |
| INCEPTION_DATE | date | R | Launch date |
| BENCHMARK_ID | id | R | The benchmark it is measured against (link to `am-benchmark`) |
| MANAGER_ID | text | R | The portfolio manager |
| STATUS | code | R | OPEN, CLOSED or LIQUIDATING (one of `OPEN`, `CLOSED`, `LIQUIDATING`) |

## am-holding (key HOLDING_ID; id `AHD-<...>`; business_date)

A position of a fund at a business date with its market value and weight as the accounting system supplied them. One row per holding per business date, keyed by HOLDING_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HOLDING_ID | id | R | Holding id: AHD- and a number |
| FUND_ID | id | R | The fund (link to `am-fund`) |
| AS_OF_DATE | date | R | The business date |
| SECURITY_ID | text | R | A synthetic security identifier |
| SECURITY_NAME | text | R | Security name (invented in the sample) |
| ASSET_CLASS | code | R | EQUITY or BOND (one of `EQUITY`, `BOND`) |
| SECTOR | code | R | The sector as classified by the data supplier (one of `TECHNOLOGY`, `FINANCIALS`, `HEALTHCARE`, `ENERGY`, `INDUSTRIALS`, `CONSUMER`, `UTILITIES`, `MATERIALS`, `GOVERNMENT`) |
| COUNTRY_ISO2 | code | R | Country of risk (joins to geography) |
| CURRENCY | code | R | ISO 4217 currency of the value |
| MARKET_VALUE | amount | R | Market value in the currency, as supplied by fund accounting; never priced here |
| WEIGHT_PCT | amount | R | Weight in the fund in percent as supplied |

## am-benchmark-constituent (key CONSTITUENT_ID; id `ABC-<...>`; business_date)

A member of a benchmark with its weight as the index provider supplied it. One row per benchmark constituent per business date, keyed by CONSTITUENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CONSTITUENT_ID | id | R | Constituent id: ABC- and a number |
| BENCHMARK_ID | id | R | The benchmark (link to `am-benchmark`) |
| AS_OF_DATE | date | R | The business date |
| SECURITY_ID | text | R | The security's identifier |
| WEIGHT_PCT | amount | R | Weight in percent as supplied |

## am-exposure (key EXPOSURE_ID; id `AEX-<...>`; business_date)

A fund's weight by sector, country, asset class or currency, as the reporting system supplied it. One row per exposure breakdown per business date, keyed by EXPOSURE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EXPOSURE_ID | id | R | Exposure id: AEX- and a number |
| FUND_ID | id | R | The fund (link to `am-fund`) |
| AS_OF_DATE | date | R | The business date |
| DIMENSION | code | R | SECTOR, COUNTRY, ASSET_CLASS or CURRENCY (one of `SECTOR`, `COUNTRY`, `ASSET_CLASS`, `CURRENCY`) |
| BUCKET | text | R | The value of the dimension (for example a sector name) |
| WEIGHT_PCT | amount | R | Weight in percent as supplied |
| VALUE | amount | R | Value in the fund's base currency as supplied |

## am-lookthrough (key LOOKTHROUGH_ID; id `ALT-<...>`; business_date)

A fund that holds another fund, with the weight of the underlying fund in the parent. One row per look-through link per business date, keyed by LOOKTHROUGH_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LOOKTHROUGH_ID | id | R | Look-through id: ALT- and a number |
| FUND_ID | id | R | The parent fund (link to `am-fund`) |
| AS_OF_DATE | date | R | The business date |
| UNDERLYING_FUND_ID | id | R | The fund it holds (link to `am-fund`) |
| WEIGHT_PCT | amount | R | Weight of the underlying fund in the parent, as supplied |

Rules checked by `verify`: a fund does not hold itself.

## am-nav (key NAV_ID; id `ANV-<...>`; business_date)

A fund's NAV, units and NAV per unit for a business date, as fund accounting supplied them. One row per net asset value per business date, keyed by NAV_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| NAV_ID | id | R | NAV id: ANV-, the fund number and the date |
| FUND_ID | id | R | The fund (link to `am-fund`) |
| AS_OF_DATE | date | R | The business date |
| NAV_TOTAL | amount | R | Net asset value in the fund currency as supplied; never computed here |
| UNITS | amount | R | Units outstanding as supplied |
| NAV_PER_UNIT | amount | R | NAV per unit as supplied |
| CURRENCY | code | R | ISO 4217 currency |

## am-performance (key PERFORMANCE_ID; id `APF-<...>`; business_date)

A fund's return over a period against its benchmark's, as the performance system supplied it. One row per performance per business date, keyed by PERFORMANCE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PERFORMANCE_ID | id | R | Performance id: APF- and a number |
| FUND_ID | id | R | The fund (link to `am-fund`) |
| AS_OF_DATE | date | R | The business date |
| PERIOD | code | R | MTD, QTD, YTD or 1Y (one of `MTD`, `QTD`, `YTD`, `1Y`) |
| FUND_RETURN_PCT | amount | R | Fund return in percent as supplied; never computed here |
| BENCHMARK_RETURN_PCT | amount | R | Benchmark return in percent as supplied |
| ACTIVE_RETURN_PCT | amount | R | Fund minus benchmark in percent as supplied |
| SOURCE_SYSTEM | text | R | The performance system that supplied it |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: MARKET_VALUE, WEIGHT_PCT, NAV_TOTAL, NAV_PER_UNIT and the returns are the supplying systems' own; the module never prices, rebalances or computes performance.

## Joins to other modules

- `COUNTRY_ISO2` joins to `geography.country`; `SECURITY_ID` joins to a `listed-companies` issuer or a `market-data` instrument by the identifier a site supplies.
- Look-through is data: `am-lookthrough` rows name the underlying fund; the module does not compute a look-through itself.

## Sources and refresh

No public source is built in. A site loads fund accounting's holdings and NAV, the index provider's constituents and the performance system's returns, one JSONL file per table and business date. Public fund holdings (for example regulatory filings) can come through `listed-companies` once that module exists.

## Loading

The generator writes `<test-data folder>/assets/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/assets/<kind>/`. `python tools/drishti.py asset-management build --lake <folder>` loads the Delta tables `assets.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `asset-management-store` serves them. Tested with the demo connector off. Example line (`am-benchmark`, from the shipped data):

```json
{"BENCHMARK_ID":"ABM-001","NAME":"Synthetic World Equity Index","PROVIDER":"Synthetic Index Provider","ASSET_CLASS":"EQUITY","CURRENCY":"USD","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| am-benchmark | 8 | 2 (2026-11-23 to 2026-12-04) |
| am-fund | 12 | 2 (2026-11-23 to 2026-12-04) |
| am-holding | 300 | 2 (2026-11-23 to 2026-12-04) |
| am-benchmark-constituent | 240 | 2 (2026-11-23 to 2026-12-04) |
| am-exposure | 190 | 2 (2026-11-23 to 2026-12-04) |
| am-lookthrough | 4 | 2 (2026-11-23 to 2026-12-04) |
| am-nav | 60 | 10 (2026-11-23 to 2026-12-04) |
| am-performance | 48 | 2 (2026-11-23 to 2026-12-04) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
