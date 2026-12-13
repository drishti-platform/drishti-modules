<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate_and_emissions: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/climate_and_emissions/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `climate`. **Lake tables:** `climate.emission-country`, `climate.emission-asset`, `climate.hazard-zone`,
`climate.corporate-emission`, `climate.financed-emission`. Presence: R required, O optional. Common columns on every table:
`business_date`, `source`, `loaded_at`. **No figure is computed by Drishti:** emission quantities, attribution factors and scores are
the supplied values; the module only sums, groups and compares them.

## emission-country (key COUNTRY_ISO2 + SECTOR + GAS + YEAR; id `CLM-EC-<ISO2>-<SECTOR>-<GAS>-<YEAR>`) - public, series by refresh date

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EC_ID | id | R | pattern `^CLM-EC-[A-Z]{2}-[A-Z0-9_]+-[A-Z0-9]+-[0-9]{4}$` |
| COUNTRY_ISO2 | code | R | link to `geography.country` |
| YEAR | integer | R | calendar year of the emission |
| SECTOR | code | R | inventory sector (power, industry, transport, buildings, agriculture, waste, fuel-exploitation, other) |
| GAS | code | R | `CO2`, `CH4`, `N2O`, `F-GAS`, `CO2E` (CO2E is supplied by the source, not converted here) |
| EMISSIONS_KT | amount (kilotonnes) | R | as published |
| SOURCE_VERSION | text | R | the inventory release (for example an EDGAR edition) |

## emission-asset (key EA_ID = ASSET_ID + PERIOD + GAS) - public, series

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EA_ID | id | R | `CLM-EA-<asset>-<YYYYMM>-<gas>` (pattern `^CLM-EA-`) |
| ASSET_ID | text | R | the source's asset id |
| NAME | text | R | facility name as published |
| SECTOR, SUBSECTOR | code | R, O | for example `power`, `coal` |
| COUNTRY_ISO2 | code | R | link to country |
| ADMIN1_ISO | code | O | link to admin-1 |
| LAT, LON | amount (degrees) | R | location |
| OWNER_NAME | text | O | owner as published (a name, not a link; matching to parties is outside this module) |
| PERIOD | date | R | first day of the month (monthly) or of the year |
| GAS | code | R | as above |
| EMISSIONS_T | amount (tonnes) | R | as published (an estimate by the source, shown as supplied) |
| CONFIDENCE | code | O | the source's confidence class |

## hazard-zone (key HZ_ID = place + PERIL + SCENARIO + HORIZON_YEAR) - public, reference snapshot

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HZ_ID | id | R | `CLM-HZ-` + region + peril + scenario + horizon |
| COUNTRY_ISO2 | code | R | link to country |
| ADMIN1_ISO | code | O | link to admin-1 (null = a country-level rating) |
| PERIL | code | R | flood, cyclone, wildfire, heat, drought, sea-level, earthquake |
| SCENARIO | code | R | `current` or the scenario named by the source |
| HORIZON_YEAR | integer | R | the year the rating refers to |
| RATING | amount | R | the source index value, as published |
| RATING_SCALE | text | R | the source's scale (for example `0-10`), so ratings from different indices are never mixed |
| INDEX_NAME | text | R | the source index |

## corporate-emission (key PARTY_ID + PERIOD_YEAR + SCOPE + SCOPE3_CATEGORY) - customer or synthetic, series by year

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CE_ID | id | R | `CLM-CE-` + party + year + scope (+ category) |
| PARTY_ID | id | R | link to `reference_data` party (optional module: kept as text when unbound) |
| PARTY_NAME | text | O | name for display when the party is unbound |
| PERIOD_YEAR | integer | R | reporting year |
| SCOPE | code | R | `1`, `2-LOCATION`, `2-MARKET`, `3` |
| SCOPE3_CATEGORY | integer | O | 1 to 15 when SCOPE is 3 |
| EMISSIONS_TCO2E | amount (tonnes CO2e) | R | as reported |
| ASSURANCE | code | O | none, limited, reasonable |
| BOUNDARY_NOTE | text | O | the reporting boundary as stated by the reporter |
| REVENUE_AMOUNT, REVENUE_CCY | amount, code | O | supplied, so an intensity can be shown beside the total |
| SECTOR | code | O | sector label supplied (for grouping) |
| COUNTRY_ISO2 | code | O | domicile, link to country |

## financed-emission (key PORTFOLIO_ID + COUNTERPARTY_ID + AS_OF + ASSET_CLASS) - customer or synthetic, dated snapshot

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FE_ID | id | R | `CLM-FE-` + portfolio + counterparty + as-of |
| PORTFOLIO_ID | code | R | the customer's portfolio or book |
| COUNTERPARTY_ID | id | R | party id (link to `reference_data` when bound) |
| AS_OF | date | R | the position date |
| ASSET_CLASS | code | R | loans, bonds, equity, project-finance, mortgages ... as supplied |
| SECTOR | code | O | as supplied |
| COUNTRY_ISO2 | code | O | link to country |
| OUTSTANDING_AMOUNT, CURRENCY | amount, code | R | the exposure, as supplied |
| ATTRIBUTION_FACTOR | amount | O | share of the counterparty's emissions assigned to the lender, **supplied**, never computed here |
| FINANCED_TCO2E | amount (tonnes CO2e) | O | financed emissions, **supplied** |
| DATA_QUALITY_SCORE | integer | O | 1 to 5 (PCAF-style) as supplied |
| METHOD_NOTE | text | O | the customer's method reference |

## Keys, history and contracts

- **Keys** as in the headings. Public series are loaded per refresh date with new or revised years; an as-of query picks, for each key,
  the latest `business_date` on or before the date asked, so a revised year replaces its earlier value without rewriting rows.
- **Contracts** (planned `contracts/<kind>.contract.yaml`, class `fundamental` for public kinds and `transactional` for the two customer kinds;
  `cadence` annual or monthly for series, annual or quarterly for hazard snapshots): patterns and enums as in the tables;
  non-negative emissions; latitude -90..90, longitude -180..180; relationship checks (reported, not dropped): every `COUNTRY_ISO2` exists in
  `geography.country`, every `ADMIN1_ISO` in `geography.admin1`, `SCOPE3_CATEGORY` only when `SCOPE = 3`.
- Unknown facts (for example an index's exact licence wording) are marked `review`, never invented.

## Joins to other modules

| Other kind | Column here | Joins to |
|---|---|---|
| geography `country`, `admin1` | COUNTRY_ISO2, ADMIN1_ISO | every kind; drives the maps |
| reference_data party (optional) | PARTY_ID, COUNTERPARTY_ID | corporate and financed emissions to the party |
| economics (optional) | COUNTRY_ISO2, YEAR | GDP or population beside emissions (intensity shown from supplied columns) |
| insurance / cat_exposure (later) | COUNTRY_ISO2, ADMIN1_ISO | location hazard rating by region |
| banking (application) | COUNTERPARTY_ID, PORTFOLIO_ID | credit book to financed emissions |

## Sources and refresh

| Script (planned) | Output kinds | Cadence | Terms |
|---|---|---|---|
| `tools/refresh_edgar.py` | emission-country | annual | attribution (re-check) |
| `tools/refresh_climate_trace.py` | emission-asset | monthly (selected sectors) | CC BY 4.0 (re-check) |
| `tools/refresh_hazard_indices.py` | hazard-zone | annual | open with attribution (re-check) |
| `tools/generate_data.py` (seeded) | corporate-emission, financed-emission | on demand | synthetic |

One script per source; none is combined. Licences are the owner's understanding and are re-checked before any data is committed.

## Loading

1. Scripts and the generator write `${module.dir}/data/testdata/climate/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`.
2. `module data climate_and_emissions build` loads Delta tables `climate.<kind>` under the named lake.
3. The pack's delta connector (layout `business_date` plus key) serves them; tests run with the demo connector off.

Example line (`financed-emission`):

```json
{"FE_ID":"CLM-FE-CORP-BOOK-CP0001-2026-12-31","PORTFOLIO_ID":"CORP-BOOK","COUNTERPARTY_ID":"CP0001","AS_OF":"2026-12-31","ASSET_CLASS":"loans","SECTOR":"power","COUNTRY_ISO2":"CA","OUTSTANDING_AMOUNT":12500000.0,"CURRENCY":"CAD","ATTRIBUTION_FACTOR":0.021,"FINANCED_TCO2E":8420.5,"DATA_QUALITY_SCORE":3,"business_date":"2026-12-31","source":"synthetic","loaded_at":"2026-12-31T06:00:00Z"}
```

## Sample data plan

| Kind | Committed sample | Rows (rough) |
|---|---|---|
| emission-country | synthetic placeholder (30 countries, 6 sectors, 3 gases, 3 years); a real public subset only after the audit | 1,620 |
| emission-asset | synthetic placeholder (500 facilities, 4 months, 4 sectors) | 2,000 |
| hazard-zone | synthetic placeholder (30 countries, 7 perils, 2 scenarios, some regions) | about 490 |
| corporate-emission | synthetic, seeded (150 parties, 3 years) | 2,700 |
| financed-emission | synthetic, seeded (3 portfolios) | about 360 |

Version 0.1.0 commits **synthetic placeholders for the public kinds too** (the real public data waits for the audit). Public kinds: licences to be audited, none internal-only so far. Customer kinds: **synthetic only in the repository**; real customer files are never committed.
Sizes are estimates, to be measured at build.
