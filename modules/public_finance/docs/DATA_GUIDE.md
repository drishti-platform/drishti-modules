<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public_finance: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/public_finance/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `public_finance`. **Lake tables:** `public_finance.jurisdiction` (the kind `pf-jurisdiction`), `budget-line`, `spending`, `debt`, `award`. pf-jurisdiction is a dated
reference snapshot; budget-line is loaded per fiscal-year release; spending and award are series per business day (new and amended records);
debt is a daily series. Presence: R required, O optional. Common columns: `business_date`, `source`, `loaded_at`. All amounts carry their currency; none are converted.

## pf-jurisdiction (key JURISDICTION_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| JURISDICTION_ID | id | R | `PF-J-` + code (`US-FED`, `CA-FED`, `US-NY`) |
| NAME | text | R | |
| LEVEL | code | R | national, state-province, local, supranational |
| COUNTRY_ISO2 | code | R | link to `geography.country` |
| ADMIN1_ISO | code | O | link to admin-1 (state or province level) |
| CURRENCY | code | R | the reporting currency |
| FISCAL_YEAR_START_MMDD | text | R | for example `1001` (US federal) |

## budget-line (key JURISDICTION_ID + FISCAL_YEAR + FUNCTION_CODE + LINE_TYPE + VERSION)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BL_ID | id | R | `PF-BL-` + jurisdiction + year + function + type |
| JURISDICTION_ID | id | R | link |
| FISCAL_YEAR | integer | R | |
| FUNCTION_CODE | code | R | the source's functional classification code |
| FUNCTION_NAME | text | R | |
| LINE_TYPE | code | R | appropriation, outlay, revenue, estimate |
| VERSION | code | R | proposed, enacted, actual (as labelled by the source) |
| AMOUNT | amount | R | as published, in `CURRENCY` |
| CURRENCY | code | R | |

## spending (key SPEND_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SPEND_ID | id | R | `PF-SP-` + source key |
| JURISDICTION_ID | id | R | link |
| AGENCY_CODE, AGENCY_NAME | code, text | R | the spending body |
| PERIOD | date | R | first day of the month |
| FUNCTION_CODE | code | O | |
| OBLIGATED_AMOUNT | amount | O | as published |
| OUTLAYED_AMOUNT | amount | O | as published |
| CURRENCY | code | R | |

## debt (key JURISDICTION_ID + INSTRUMENT + business_date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| DEBT_ID | id | R | `PF-DB-` + jurisdiction + instrument + date |
| JURISDICTION_ID | id | R | link |
| INSTRUMENT | code | R | bills, notes, bonds, inflation-linked, savings, other (source classes) |
| HOLDER_CLASS | code | O | public, intragovernmental, total |
| OUTSTANDING_AMOUNT | amount | R | face value outstanding, as published |
| CURRENCY | code | R | |

## award (key AWARD_KEY = AWARD_ID + MODIFICATION_NO)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| AWARD_KEY | id | R | `PF-AW-<source id>-<MODIFICATION_NO>` (pattern `^PF-AW-`) |
| AWARD_ID | text | R | the source's award id |
| MODIFICATION_NO | integer | R | 0 for the original, then amendments (each its own row) |
| JURISDICTION_ID | id | R | link |
| AWARD_DATE | date | R | |
| AWARD_YEAR | integer | R | |
| AGENCY_CODE, AGENCY_NAME | code, text | R | the buyer |
| AWARDEE_NAME | text | R | the organisation as published (not a person) |
| AWARDEE_ID | text | O | the source's identifier (for example UEI or business number) as supplied |
| AWARD_CLASS | code | O | contract, grant, loan, other |
| PRODUCT_CODE | code | O | NAICS, PSC or CPV code as published |
| DESCRIPTION | text | O | |
| PLACE_COUNTRY_ISO2, PLACE_ADMIN1_ISO | code | O | place of performance, links to geography |
| AMOUNT | amount | R | as published |
| CURRENCY | code | R | |

## Keys, history and contracts

- **Keys** as in the headings. Amended records are new rows on their date; as-of picks the latest per key on or before the date asked.
- **Contracts** (planned, class `fundamental` for pf-jurisdiction and budget-line, `transactional` for spending and award; cadence annual, monthly or daily):
  patterns and enums as above; currency codes ISO 4217; `FISCAL_YEAR` four digits; relationship checks, reported not dropped: `JURISDICTION_ID`,
  `COUNTRY_ISO2`, `ADMIN1_ISO` exist. Function and product code lists differ by source: each is kept with a `CODE_SYSTEM` noted in the contract, never mapped by guess.

## Joins to other modules

| Other kind | Column here | Joins to |
|---|---|---|
| geography country, admin1 | COUNTRY_ISO2, ADMIN1_ISO, PLACE_* | maps |
| economics (optional) | COUNTRY_ISO2 + year | GDP beside debt and spending |
| reference_data party (optional, later) | AWARDEE_ID | only on an exact supplied identifier; no name matching |
| climate_and_emissions (optional, later) | PLACE_COUNTRY_ISO2 | awards by hazard region |

## Sources and refresh

| Script (planned) | Output | Cadence | Terms |
|---|---|---|---|
| `tools/refresh_usaspending.py` | award, spending (US federal) | daily or weekly | open (re-check) |
| `tools/refresh_fiscal_data.py` | debt, budget-line (US) | daily (debt), annual | open (re-check) |
| `tools/refresh_open_canada.py` | award (Canada) | quarterly | OGL Canada (re-check) |
| `tools/refresh_ted.py` | award (EU) | weekly | attribution (re-check) |
| `tools/generate_data.py` (seeded) | all kinds, synthetic | on demand | synthetic |

One script per source, never combined. Check each source's current terms before its data is committed. IMF data is excluded.

## Loading

JSONL at `${module.dir}/data/testdata/public_finance/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, `module data public_finance build` into Delta
`public_finance.<kind>`, then the pack's delta connector; tests run with the demo connector off.

Example line (`award`):

```json
{"AWARD_KEY":"PF-AW-SYN-000123-0","AWARD_ID":"SYN-000123","MODIFICATION_NO":0,"JURISDICTION_ID":"US-FED","AWARD_DATE":"2026-09-14","AWARD_YEAR":2026,"AGENCY_CODE":"AGY-07","AGENCY_NAME":"Synthetic Transport Agency","AWARDEE_NAME":"Example Roadworks Ltd","AWARD_CLASS":"contract","PLACE_COUNTRY_ISO2":"US","PLACE_ADMIN1_ISO":"US-OH","AMOUNT":2450000.0,"CURRENCY":"USD","business_date":"2026-09-14","source":"synthetic"}
```

## Sample data plan

| Kind | Committed sample | Rows |
|---|---|---|
| pf-jurisdiction | synthetic | 10 |
| budget-line | synthetic | 660 |
| spending | synthetic | 360 |
| debt | synthetic | 100 |
| award | synthetic first; a small real extract only after the audit | about 3,750 |

Synthetic names are clearly fictional. Public data: audit pending, nothing internal-only in use. Sizes are estimates, measured at build.
