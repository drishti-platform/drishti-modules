<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public-health: data guide

> **Planned design.** Tables, columns and contracts below are the intended shape. General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in [../../../docs/DATA_CONVENTIONS.md](../../../docs/DATA_CONVENTIONS.md) and are not repeated here.

**Domain folder:** `phealth`. **Lake tables:** `phealth.indicator`, `phealth.indicator-value`, `phealth.surveillance-count`, `phealth.vaccination`.
**Reference snapshots** (full set per refresh date): `indicator`, `indicator-value`, `vaccination`. **Series** (new rows per business day): `surveillance-count`. All are partitioned by `business_date`; an as-of query on a snapshot kind picks the latest snapshot on or before the date.

**Shell versus add-on:** add-on; requires geography. **Landing:** `landing: home:phealth-overview   # the Public health overview`.

**Dependencies:** required geography; optional none (declared as `required: false` in the data `needs.yaml`).

Presence: R required, O optional. Sens.: sensitivity tag (`PII` direct personal, `PII-pseudo` pseudonymous or banded, `commercial` confidential to its owner) and the mask or rule applied by default. Common columns on every table: `business_date`, `source`, `loaded_at`.

## indicator (an indicator definition; key INDICATOR_CODE; id `PH-I-...`; snapshot; quarterly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| INDICATOR_ID | id | R | `PH-I-` + code |  |
| INDICATOR_CODE | code | R | source code (for example WHO `WHOSIS_000001`); business key |  |
| NAME | text | R | indicator name |  |
| THEME | code | R | MORTALITY, DISEASE, IMMUNISATION, RISK_FACTORS, SYSTEMS, ... |  |
| UNIT | code | R | unit as published (per 100,000, percent, years, ...) |  |
| DEFINITION | text | O | definition text |  |
| SOURCE_URL | text | O | where the definition is published |  |

## indicator-value (an indicator value for a place and period; key INDICATOR_CODE + COUNTRY_ISO2 + ADMIN1_ISO + PERIOD + DIMENSION; id `PH-V-...`; snapshot; quarterly (sources revise past years; a dated snapshot keeps each state))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| VALUE_ID | id | R | `PH-V-` + indicator + place + period + dimension hash |  |
| INDICATOR_CODE | code | R | link to `indicator` |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1`; null for country level |  |
| PERIOD | code | R | year or `YYYY-Www` |  |
| PERIOD_START | date | R | first day of the period |  |
| DIMENSION | code | O | split such as SEX=F or AGE=0-4; `ALL` by default |  |
| VALUE | amount | O | as published (unit from the indicator) |  |
| LOW | amount | O | lower bound when published |  |
| HIGH | amount | O | upper bound when published |  |
| SUPPRESSED | flag | O | true when the source withheld the figure |  |

## surveillance-count (weekly disease counts by region; key DISEASE_CODE + COUNTRY_ISO2 + ADMIN1_ISO + WEEK_START; id `PH-C-...`; series; weekly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| COUNT_ID | id | R | `PH-C-` + disease + place + week |  |
| DISEASE_CODE | code | R | disease code (local list; ICD-10 chapter where known) |  |
| DISEASE_NAME | text | R | disease name |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` |  |
| WEEK_START | date | R | Monday of the epidemiological week |  |
| CASES | integer | O | reported cases |  |
| DEATHS | integer | O | reported deaths |  |
| SUPPRESSED | flag | O | true when withheld |  |
| DATA_STATUS | code | O | PROVISIONAL or FINAL as published |  |

## vaccination (vaccination coverage by region and year; key VACCINE_CODE + COUNTRY_ISO2 + ADMIN1_ISO + YEAR; id `PH-A-...`; snapshot; quarterly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| VACC_ID | id | R | `PH-A-` + vaccine + place + year |  |
| VACCINE_CODE | code | R | vaccine antigen code (for example DTP3, MCV1, HPV) |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` |  |
| YEAR | integer | R | year |  |
| COVERAGE_PCT | amount | O | as published (unit: percent) |  |
| TARGET_POPULATION | integer | O | denominator as published |  |
| COVERAGE_SOURCE | code | O | ADMINISTRATIVE, SURVEY, ESTIMATE |  |

## Sensitive fields and masks

Aggregate public data only; no individual-level data of any kind. Small counts (below 5) in a source are kept as published and flagged in `SUPPRESSED`; the module never tries to reconstruct a suppressed figure. The WHO licence is the only access concern (non-commercial): WHO-sourced rows carry `source=who-gho` so a bundle can exclude them.

| Table.column | Tag | Default mask |
|---|---|---|

Masks: `hash` (stable token), `redact` (value hidden), `band` (kept only as a band), `region only` (coarsened to admin-1), `row rule` (the row is visible only to roles entitled to that value). Each sensitive field carries `sensitivity:` in its contract; the mask is applied in the pack and console parts until the framework's tag masks exist.

## Keys, history and contracts

- **Business keys:** indicator `INDICATOR_CODE`; indicator-value `INDICATOR_CODE + COUNTRY_ISO2 + ADMIN1_ISO + PERIOD + DIMENSION`; surveillance-count `DISEASE_CODE + COUNTRY_ISO2 + ADMIN1_ISO + WEEK_START`; vaccination `VACCINE_CODE + COUNTRY_ISO2 + ADMIN1_ISO + YEAR`. A key is unique within one `business_date` snapshot (reference kinds) or one business date (series kinds).
- **History:** rows are never updated in place; a change is a new dated row (snapshot kinds) or a new movement.
- **Contracts:** `contracts/<kind>.contract.yaml` per kind in the pack, class `fundamental`, with presence, type, pattern and `sensitivity` as in the tables above. Every link column must resolve in its target kind; a failed relationship is reported, never dropped silently.

## Joins to other modules' kinds

| Kind here | Column | Joins to |
|---|---|---|
| indicator-value, surveillance-count, vaccination | COUNTRY_ISO2, ADMIN1_ISO | geography `country`, `admin1` (required: the module requires geography) |
| hospital-operations `facility` | ADMIN1_ISO | context pages by region |
| clinical-trials `study` | CONDITION_MAIN (text) | no hard link |

## Sources and refresh

| Source | Output | Terms |
|---|---|---|
| WHO Global Health Observatory OData API | indicator definitions and values by country and year | CC BY-NC-SA 3.0 IGO: attribution, non-commercial, share-alike. **Internal demos only** until the owner decides; raised before any external or client use |
| CDC open data (data.cdc.gov) | US surveillance counts, vaccination coverage | US government data, generally public domain; each dataset's licence field must be read in the audit |
| Our World in Data vaccination series, optional | vaccination coverage | CC BY 4.0 for most series; attribution; re-check |
| Synthetic generator (seeded) | a small stand-in so demos run offline and WHO data stays out of shipped bundles | generated |

Each public source has one standalone refresh script (`tools/refresh_<source>.py`) writing JSONL into the test-data layout; the synthetic generator is `tools/generate_public_health.py` (seeded, deterministic). Never one combined script. Refresh scripts for public sources are written but untested against the live source (none is run by the build). All licences are the owner's understanding and must be re-checked in the public-data audit before any data is shipped.

## Loading

1. A generator or refresh script writes `${module.dir}/data/testdata/phealth/<kind>/<YYYY-MM-DD>.jsonl.gz` (one file per business date).
2. `module data public-health build` loads them into Delta tables `phealth.<kind>` under the named lake.
3. The pack's delta connector (declared in `pack.yaml`, enabled by the lake switch, `layout` columns `business_date` plus the key) serves the tables; tests run with the demo connector off.

Layout of one line of `indicator` (all required columns plus the system columns; values here are placeholders):

```json
{"INDICATOR_ID":"X-1", "INDICATOR_CODE":"X-1", "NAME":"X-1", "THEME":"X-1", "UNIT":"X-1", "business_date":"2026-12-01","source":"synthetic"}
```

## Sample data plan and public versus internal

Committed sample (synthetic unless stated, never above 10,000 rows per file): 60 indicators, 12,000 indicator values (about 190 countries by a few indicators and years), 8,000 weekly surveillance counts, 4,000 vaccination rows. Larger profiles are generated on demand and never committed. Public-source rows carry their `source` so a bundle can exclude anything whose terms forbid redistribution; sizes are estimates, to be measured at build. No real personal data and no customer data is ever committed.
