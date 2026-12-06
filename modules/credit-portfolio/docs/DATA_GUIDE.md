<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit-portfolio: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/credit-portfolio/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `credit`. **Lake tables:** `credit.credit-obligor`, `credit.credit-facility`, `credit.credit-balance`, `credit.credit-rating-event`, `credit.credit-provision`, `credit.credit-collateral`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## credit-obligor (key OBLIGOR_ID; id `COB-<...>`; dated snapshot)

A borrower with its segment, sector, country and the internal and external ratings the rating systems supplied. One row per credit obligor per business date, keyed by OBLIGOR_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| OBLIGOR_ID | id | R | Obligor id: COB- and a number |
| NAME | text | R | Name (invented in the sample; personal for a retail borrower) (personal, masked by default (redact)) |
| SEGMENT | code | R | CORPORATE, SME, RETAIL, SOVEREIGN or FINANCIAL (one of `CORPORATE`, `SME`, `RETAIL`, `SOVEREIGN`, `FINANCIAL`) |
| SECTOR | code | R | The sector as classified by the bank (one of `ENERGY`, `UTILITIES`, `RETAIL`, `REAL_ESTATE`, `TECHNOLOGY`, `HEALTHCARE`, `TRANSPORT`, `MANUFACTURING`, `AGRICULTURE`, `FINANCIALS`) |
| COUNTRY_ISO2 | code | R | Country (joins to geography) |
| INTERNAL_RATING | code | R | The bank's internal rating grade (R01 best to R10 worst) as the rating system supplied it (one of `R01`, `R02`, `R03`, `R04`, `R05`, `R06`, `R07`, `R08`, `R09`, `R10`) |
| RATING_DATE | date | R | Date of that rating |
| EXTERNAL_RATING | code | O | An external agency rating as supplied |
| PARTY_REF | id | O | Link to the reference-data party (optional module) |

## credit-facility (key FACILITY_ID; id `CFC-<...>`; dated snapshot)

A loan, revolver, mortgage, card or other facility with its commitment, term and status. One row per credit facility per business date, keyed by FACILITY_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FACILITY_ID | id | R | Facility id: CFC- and a number |
| OBLIGOR_ID | id | R | The borrower (link to `credit-obligor`) |
| FACILITY_TYPE | code | R | TERM_LOAN, REVOLVER, MORTGAGE, CARD, OVERDRAFT or TRADE_FINANCE (one of `TERM_LOAN`, `REVOLVER`, `MORTGAGE`, `CARD`, `OVERDRAFT`, `TRADE_FINANCE`) |
| CURRENCY | code | R | ISO 4217 currency of the commitment (one of `USD`, `EUR`, `GBP`, `CAD`) |
| COMMITMENT | amount | R | Committed amount in the facility currency |
| ORIGINATION_DATE | date | R | Date originated |
| MATURITY_DATE | date | R | Contractual maturity |
| STATUS | code | R | ACTIVE, WATCH or DEFAULTED, as the credit system supplied it (one of `ACTIVE`, `WATCH`, `DEFAULTED`) |

Rules checked by `verify`: a facility matures after it is originated.

## credit-balance (key BALANCE_ID; id `CBL-<...>`; business_date)

A facility's outstanding balance, arrears and the delinquency bucket and stage as supplied for a business date. One row per credit balance per business date, keyed by BALANCE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BALANCE_ID | id | R | Balance id: CBL-, the facility number and the date |
| FACILITY_ID | id | R | The facility (link to `credit-facility`) |
| AS_OF_DATE | date | R | The business date |
| OUTSTANDING_USD | amount(USD) | R | Outstanding balance in US dollars as supplied |
| ACCRUED_INTEREST_USD | amount(USD) | R | Accrued interest in US dollars as supplied |
| DAYS_PAST_DUE | integer | R | Days past due as supplied |
| DELINQUENCY_BUCKET | code | R | CURRENT, 1-29, 30-59, 60-89 or 90+ (one of `CURRENT`, `1-29`, `30-59`, `60-89`, `90+`) |
| STAGE | code | R | STAGE_1, STAGE_2 or STAGE_3 as the provisioning process supplied it (one of `STAGE_1`, `STAGE_2`, `STAGE_3`) |

## credit-rating-event (key RATING_EVENT_ID; id `CRE-<...>`; business_date)

A change of an obligor's rating, with the old and new grade as supplied. One row per rating event per business date, keyed by RATING_EVENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| RATING_EVENT_ID | id | R | Event id: CRE- and a number |
| OBLIGOR_ID | id | R | The obligor (link to `credit-obligor`) |
| EVENT_DATE | date | R | Date of the change |
| OLD_RATING | code | R | The grade before (one of `R01`, `R02`, `R03`, `R04`, `R05`, `R06`, `R07`, `R08`, `R09`, `R10`) |
| NEW_RATING | code | R | The grade after (one of `R01`, `R02`, `R03`, `R04`, `R05`, `R06`, `R07`, `R08`, `R09`, `R10`) |
| DIRECTION | code | R | UPGRADE or DOWNGRADE, as the rating system classed it (one of `UPGRADE`, `DOWNGRADE`) |
| SOURCE_TYPE | code | R | INTERNAL or EXTERNAL (one of `INTERNAL`, `EXTERNAL`) |

## credit-provision (key PROVISION_ID; id `CPR-<...>`; business_date)

The expected credit loss of a facility with its inputs (exposure, probability of default, loss given default) exactly as the provisioning engine supplied them. One row per credit provision per business date, keyed by PROVISION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PROVISION_ID | id | R | Provision id: CPR-, the facility number and the date |
| FACILITY_ID | id | R | The facility (link to `credit-facility`) |
| AS_OF_DATE | date | R | The business date |
| STAGE | code | R | STAGE_1, STAGE_2 or STAGE_3 as supplied (one of `STAGE_1`, `STAGE_2`, `STAGE_3`) |
| EAD_USD | amount(USD) | R | Exposure at default as supplied |
| PD_PCT | amount | R | Probability of default in percent as supplied by the engine |
| LGD_PCT | amount | R | Loss given default in percent as supplied by the engine |
| ECL_USD | amount(USD) | R | Expected credit loss as supplied by the engine; never modelled here |
| MODEL_NAME | text | R | The provisioning model that supplied it |

## credit-collateral (key COLLATERAL_ID; id `CCL-<...>`; dated snapshot)

A piece of collateral or a guarantee securing a facility, with the value as appraised and supplied. One row per credit collateral per business date, keyed by COLLATERAL_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| COLLATERAL_ID | id | R | Collateral id: CCL- and a number |
| FACILITY_ID | id | R | The facility it secures (link to `credit-facility`) |
| COLLATERAL_TYPE | code | R | REAL_ESTATE, CASH, SECURITIES, GUARANTEE or EQUIPMENT (one of `REAL_ESTATE`, `CASH`, `SECURITIES`, `GUARANTEE`, `EQUIPMENT`) |
| VALUE_USD | amount(USD) | R | The appraised value in US dollars as supplied |
| VALUATION_DATE | date | R | Date of the appraisal |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: INTERNAL_RATING, STAGE, PD_PCT, LGD_PCT, EAD_USD and ECL_USD are the rating and provisioning systems' own; the module never rates, stages, models or re-computes them.

## Joins to other modules

- `PARTY_REF` of an obligor joins to the `party` kind of `reference-data`; `COUNTRY_ISO2` joins to `geography.country`.
- `limits`: a limit's scope can name an obligor, sector or country; the utilisation figure is the limit module's.

## Sources and refresh

No public source. A site loads its obligor and facility master, daily balances, rating events, the collateral register and the provisioning engine's output, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/credit/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/credit/<kind>/`. `python tools/drishti.py credit-portfolio build --lake <folder>` loads the Delta tables `credit.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `credit-portfolio-store` serves them. Tested with the demo connector off. Example line (`credit-obligor`, from the shipped data):

```json
{"OBLIGOR_ID":"COB-00001","NAME":"Cedar Partners Ltd","SEGMENT":"SME","SECTOR":"HEALTHCARE","COUNTRY_ISO2":"SG","INTERNAL_RATING":"R04","RATING_DATE":"2026-04-01","EXTERNAL_RATING":"BB","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| credit-obligor | 80 | 2 (2026-11-23 to 2026-12-06) |
| credit-facility | 140 | 2 (2026-11-23 to 2026-12-06) |
| credit-balance | 700 | 10 (2026-11-23 to 2026-12-04) |
| credit-rating-event | 16 | 11 (2026-11-24 to 2026-12-06) |
| credit-provision | 140 | 2 (2026-11-23 to 2026-12-04) |
| credit-collateral | 146 | 2 (2026-11-23 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
