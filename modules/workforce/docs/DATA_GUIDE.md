<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# workforce: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/workforce/contracts/`); the data is synthetic only. General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `workforce`. **Lake tables:** `workforce.org-unit`, `headcount`, `movement`, `absence`, `pay-band`. org-unit and pay-band are
dated reference snapshots; headcount is a **month-end snapshot** (one row per person per month); movement and absence are series loaded per
business day. Presence: R required, O optional. Common columns: `business_date`, `source`, `loaded_at`.
**Never stored:** names, birth dates, national ids, addresses, per-person pay amounts, health details of any absence.

## org-unit (key ORG_UNIT_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ORG_UNIT_ID | id | R | `OU-` + code (`^OU-[A-Z0-9-]+$`) |
| NAME | text | R | |
| PARENT_UNIT_ID | id | O | link to org-unit; null at the root (the hierarchy) |
| LEVEL_NO | integer | R | 1 = top |
| LEGAL_ENTITY_ID | id | O | optional link to a `reference_data` party |
| COUNTRY_ISO2, ADMIN1_ISO | code | O | links to geography (unit's base) |
| COST_CENTRE | text | O | |
| VALID_FROM, VALID_TO | date | R, O | reorganisations keep history |

## headcount (key EMPLOYEE_KEY + business_date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HC_ID | id | R | `WF-HC-<EMPLOYEE_KEY>-<YYYYMM>` |
| EMPLOYEE_KEY | id | R | pseudonymous key (a seeded hash; no link to a real person) |
| ORG_UNIT_ID | id | R | link |
| JOB_FAMILY | code | R | for example engineering, sales, support |
| GRADE | code | O | |
| PAY_BAND_ID | id | O | link to pay-band |
| EMPLOYMENT_TYPE | code | R | permanent, fixed-term, contractor |
| FTE | amount | R | 0 to 1 |
| WORK_COUNTRY_ISO2, WORK_ADMIN1_ISO | code | O | links to geography |
| AGE_BAND | code | O | `<25`, `25-34`, `35-44`, `45-54`, `55+` (never a birth date) |
| TENURE_YEARS | amount | O | whole years, supplied |
| START_DATE | date | O | month of joining may be reduced to the first of the month |
| MANAGER_KEY | id | O | EMPLOYEE_KEY of the manager |

## movement (key EMPLOYEE_KEY + EVENT_DATE + MOVEMENT_TYPE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| MV_ID | id | R | `WF-MV-` + key + date + type |
| EMPLOYEE_KEY | id | R | |
| MOVEMENT_TYPE | code | R | join, leave, transfer, promotion |
| EVENT_DATE | date | R | |
| FROM_UNIT_ID, TO_UNIT_ID | id | O | links (join has only TO, leave only FROM) |
| LEAVE_REASON | code | O | voluntary, involuntary, retirement, end-of-contract, other (coarse codes only) |

## absence (key EMPLOYEE_KEY + START_DATE + ABSENCE_TYPE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| AB_ID | id | R | `WF-AB-` + key + start + type |
| EMPLOYEE_KEY | id | R | |
| ABSENCE_TYPE | code | R | annual, sick, parental, unpaid, other (coarse: no medical detail) |
| START_DATE, END_DATE | date | R, O | end is null while open |
| DAYS | amount | R | working days in the record |
| ORG_UNIT_ID | id | R | the unit at the time |

## pay-band (key PAY_BAND_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PAY_BAND_ID | id | R | `PB-` + code |
| GRADE | code | R | |
| BAND_MIN, BAND_MAX | amount | R | the band limits as supplied (a policy table, not a person's pay) |
| CURRENCY | code | R | |
| COUNTRY_ISO2 | code | O | band per country |

## Keys, history and contracts

- **History:** `headcount` has one snapshot per month-end `business_date`; as-of picks the latest on or before the date asked. org-unit keeps
  `VALID_FROM / VALID_TO`. Movement and absence rows are never updated: a correction is a new row on its date (the latest wins in as-of).
- **Contracts** (planned, class `transactional` for headcount, movement, absence; `fundamental` for org-unit, pay-band; cadence monthly or daily):
  patterns and enums as above; FTE between 0 and 1; `END_DATE` not before `START_DATE`; relationship checks, reported not dropped: unit and
  band links exist; the org tree has no cycles; every `MANAGER_KEY` exists in the same snapshot. **Tags** (planned): `EMPLOYEE_KEY`, `AGE_BAND`, `MANAGER_KEY` carry a
  "personal" tag so masks apply when available.
- **Measures** (BI model): headcount = rows; FTE = sum of FTE; attrition = leavers in the period over the average of opening and closing headcount;
  absence rate = absence days over working days of headcount. All are ratios of supplied counts.

## Joins to other modules

| Other kind | Column here | Joins to |
|---|---|---|
| geography country, admin1 | WORK_COUNTRY_ISO2, WORK_ADMIN1_ISO, COUNTRY_ISO2 | maps and regional grouping |
| reference_data party (optional) | LEGAL_ENTITY_ID | the employing entity |
| it_operations (optional, later) | ORG_UNIT_ID | service owners by unit |

## Sources and refresh

| Script | Output | Cadence | Terms |
|---|---|---|---|
| `tools/generate_data.py` (seeded) | all five kinds | on demand | synthetic |

No public source, no refresh script.

## Loading

JSONL at `${module.dir}/data/testdata/workforce/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, `module data workforce build` into Delta `workforce.<kind>`, then the
pack's delta connector; tests run with the demo connector off.

Example line (`headcount`):

```json
{"HC_ID":"WF-HC-E00042-202611","EMPLOYEE_KEY":"E00042","ORG_UNIT_ID":"OU-ENG-PLAT","JOB_FAMILY":"engineering","GRADE":"G5","PAY_BAND_ID":"PB-G5-CA","EMPLOYMENT_TYPE":"permanent","FTE":1.0,"WORK_COUNTRY_ISO2":"CA","AGE_BAND":"35-44","TENURE_YEARS":4,"business_date":"2026-11-30","source":"synthetic"}
```

## Sample data plan

| Kind | Rows (synthetic, seeded) |
|---|---|
| org-unit | 26 (three levels) |
| headcount | about 500 (500 people, the latest month end; the generator can write more) |
| movement | 300 |
| absence | about 2,000 |
| pay-band | 24 |

All **synthetic**; no real personal data is ever committed. Nothing internal-only. Sizes are estimates, measured at build.
