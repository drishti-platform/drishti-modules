<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# hospital_operations: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/hospital_operations/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `hospital`. **Lake tables:** `hospital.facility`, `hospital.ward`, `hospital.bed-census`, `hospital.admission`, `hospital.waiting-time`, `hospital.theatre-session`, `hospital.staffing`.
**Reference snapshots** (full set per refresh date): `facility`, `ward`. **Series** (new rows per business day): `bed-census`, `admission`, `waiting-time`, `theatre-session`, `staffing`. All are partitioned by `business_date`; an as-of query on a snapshot kind picks the latest snapshot on or before the date.

**Shell versus add-on:** shell-capable; works with no other module. **Landing:** `landing: home:hospital_operations`.

**Dependencies:** required none; optional geography (declared as `required: false` in the data `needs.yaml`).

Presence: R required, O optional. Sens.: sensitivity tag (`PII` direct personal, `PII-pseudo` pseudonymous or banded, `commercial` confidential to its owner) and the mask or rule applied by default. Common columns on every table: `business_date`, `source`, `loaded_at`.

## facility (a hospital or site; key FACILITY_ID; id `HOS-F-...`; snapshot; on change (monthly snapshot))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| FACILITY_ID | id | R | `HOS-F-` + code (`^HOS-F-[A-Z0-9]{3,8}$`) |  |
| NAME | text | R | facility name |  |
| FACILITY_TYPE | code | R | ACUTE, SPECIALIST, COMMUNITY, MENTAL_HEALTH |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` |  |
| LAT | amount | O | degrees |  |
| LON | amount | O | degrees |  |
| LICENSED_BEDS | integer | O | licensed bed count |  |
| TZ_NAME | text | O | IANA time zone |  |

## ward (a ward or unit; key WARD_ID; id `HOS-W-...`; snapshot; on change (monthly snapshot))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| WARD_ID | id | R | `HOS-W-` + facility code + `-` + ward code |  |
| FACILITY_ID | id | R | link to `facility` |  |
| NAME | text | R | ward name |  |
| SPECIALTY | code | R | MEDICINE, SURGERY, ICU, MATERNITY, PAEDIATRICS, EMERGENCY, ... |  |
| BED_COUNT | integer | R | beds in the ward |  |
| ISOLATION_BEDS | integer | O | of which isolation |  |

## bed-census (occupancy per ward per day (midnight and peak); key WARD_ID + business_date; id `HOS-C-...`; series; daily; the live table adds movements during the day)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| CENSUS_ID | id | R | `HOS-C-` + ward code + date |  |
| WARD_ID | id | R | link to `ward` |  |
| BEDS_OPEN | integer | R | beds staffed and open |  |
| BEDS_OCCUPIED | integer | R | occupied at midnight |  |
| PEAK_OCCUPIED | integer | O | peak during the day |  |
| ADMISSIONS | integer | O | admissions that day |  |
| DISCHARGES | integer | O | discharges that day |  |
| BLOCKED_BEDS | integer | O | open beds unusable (cleaning, delayed discharge) |  |

## admission (one admission (pseudonymous); key ADMISSION_ID; id `HOS-A-...`; series; daily (admissions of the business date; discharge updates arrive as a new dated row, never an update in place))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| ADMISSION_ID | id | R | `HOS-A-` + sequence |  |
| PATIENT_REF | id | R | pseudonymous token, stable per patient within the dataset | PII-pseudo: hash |
| FACILITY_ID | id | R | link to `facility` |  |
| WARD_ID | id | O | link to `ward` |  |
| ADMIT_TS | timestamp | R | admission time |  |
| DISCHARGE_TS | timestamp | O | discharge time when known |  |
| ADMIT_TYPE | code | R | EMERGENCY, ELECTIVE, TRANSFER, MATERNITY |  |
| AGE_BAND | code | R | 0-17, 18-39, 40-64, 65-79, 80+; never an age or birth date | PII-pseudo: band |
| SEX | code | O | F, M, X, U | PII-pseudo: redact |
| RESIDENCE_REGION | code | O | ADMIN1_ISO of residence; never a postcode | PII-pseudo: region only |
| DIAGNOSIS_GROUP | code | O | broad group (for example CIRCULATORY, RESPIRATORY) | PII-pseudo: redact |
| LENGTH_OF_STAY_H | amount | O | hours, derived when discharged (unit: hour) |  |

## waiting-time (waiting list position summary per specialty; key FACILITY_ID + SPECIALTY + business_date; id `HOS-T-...`; series; weekly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| WAIT_ID | id | R | `HOS-T-` + facility + specialty + date |  |
| FACILITY_ID | id | R | link to `facility` |  |
| SPECIALTY | code | R | specialty |  |
| PATHWAY | code | R | ELECTIVE, EMERGENCY_DEPT, DIAGNOSTIC, CANCER |  |
| WAITING_COUNT | integer | R | people waiting |  |
| MEDIAN_WAIT_DAYS | amount | O | as supplied (unit: day) |  |
| P90_WAIT_DAYS | amount | O | as supplied (unit: day) |  |
| OVER_TARGET_COUNT | integer | O | waiting longer than target |  |
| TARGET_DAYS | integer | O | the standard that applies |  |

## theatre-session (a scheduled theatre session; key SESSION_ID; id `HOS-S-...`; series; daily)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| SESSION_ID | id | R | `HOS-S-` + facility + theatre + date + slot |  |
| FACILITY_ID | id | R | link to `facility` |  |
| THEATRE | code | R | theatre code |  |
| SESSION_DATE | date | R | date |  |
| SLOT | code | R | AM, PM, EVE |  |
| PLANNED_MIN | integer | R | planned minutes |  |
| USED_MIN | integer | O | minutes in use (knife to skin to close) |  |
| CASES_PLANNED | integer | O | cases scheduled |  |
| CASES_DONE | integer | O | cases done |  |
| LATE_START_MIN | integer | O | minutes late |  |

## staffing (staff on duty per ward and shift; key WARD_ID + SHIFT_DATE + SHIFT; id `HOS-R-...`; series; daily)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| STAFFING_ID | id | R | `HOS-R-` + ward + date + shift |  |
| WARD_ID | id | R | link to `ward` |  |
| SHIFT_DATE | date | R | date |  |
| SHIFT | code | R | DAY, NIGHT |  |
| ROLE_GROUP | code | R | NURSE, DOCTOR, ALLIED, SUPPORT; a group, never a person |  |
| PLANNED_FTE | amount | R | planned (unit: full-time equivalent) |  |
| ACTUAL_FTE | amount | R | on duty (unit: full-time equivalent) |  |
| AGENCY_FTE | amount | O | of which agency |  |

## Sensitive fields and masks

`admission` is the only kind that refers to a patient. It carries a **pseudonymous reference** (`PATIENT_REF`), never a name, address, date of birth or national id; age is a band, postcode a region only. `PATIENT_REF` and `DIAGNOSIS_GROUP` are masked by default (hash and redact) and need an entitled role to unmask. Staffing is counts per ward and shift, never named staff. **The shipped data is synthetic; no real patient data is ever committed.** Until the framework's tag masks exist, the module marks the columns in its contracts (`sensitivity:`) and the pack applies masks in the console parts.

| Table.column | Tag | Default mask |
|---|---|---|
| admission.PATIENT_REF | PII-pseudo | hash |
| admission.AGE_BAND | PII-pseudo | band |
| admission.SEX | PII-pseudo | redact |
| admission.RESIDENCE_REGION | PII-pseudo | region only |
| admission.DIAGNOSIS_GROUP | PII-pseudo | redact |

Masks: `hash` (stable token), `redact` (value hidden), `band` (kept only as a band), `region only` (coarsened to admin-1), `row rule` (the row is visible only to roles entitled to that value). Each sensitive field carries `sensitivity:` in its contract; the mask is applied in the pack and console parts until the framework's tag masks exist.

## Keys, history and contracts

- **Business keys:** facility `FACILITY_ID`; ward `WARD_ID`; bed-census `WARD_ID + business_date`; admission `ADMISSION_ID`; waiting-time `FACILITY_ID + SPECIALTY + business_date`; theatre-session `SESSION_ID`; staffing `WARD_ID + SHIFT_DATE + SHIFT`. A key is unique within one `business_date` snapshot (reference kinds) or one business date (series kinds).
- **History:** rows are never updated in place; a change is a new dated row (snapshot kinds) or a new movement.
- **Contracts:** `contracts/<kind>.contract.yaml` per kind in the pack, class `fundamental`, with presence, type, pattern and `sensitivity` as in the tables above. Every link column must resolve in its target kind; a failed relationship is reported, never dropped silently.

## Joins to other modules' kinds

| Kind here | Column | Joins to |
|---|---|---|
| facility | COUNTRY_ISO2, ADMIN1_ISO, TZ_NAME | geography `country`, `admin1`, `time-zone` (optional) |
| admission | RESIDENCE_REGION | geography `admin1` (region only) |
| public_health | ADMIN1_ISO | `indicator-value` and `surveillance-count` of the same region, for context pages |

## Sources and refresh

| Source | Output | Terms |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Public statistics, optional (for example NHS England waiting-time and bed-availability releases, Open Government Licence) | facility-level aggregates for `waiting-time` and `bed-census` | Open Government Licence v3.0; attribution; re-check in the audit |
| Customer extracts (ADT, theatre and rostering systems) | all kinds | customer data, never committed; mapped by a source module later |

Each public source has one standalone refresh script (`tools/refresh_<source>.py`) writing JSONL into the test-data layout; the synthetic generator is `tools/generate_data.py` (seeded, deterministic). Never one combined script. Refresh scripts for public sources are written but untested against the live source (none is run by the build). All licences are the owner's understanding and must be re-checked in the public-data audit before any data is shipped.

## Loading

1. A generator or refresh script writes `${module.dir}/data/testdata/hospital/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz` (one file per business date).
2. `module data hospital_operations build` loads them into Delta tables `hospital.<kind>` under the named lake.
3. The pack's delta connector (declared in `pack.yaml`, enabled by the lake switch, `layout` columns `business_date` plus the key) serves the tables; tests run with the demo connector off.

Layout of one line of `facility` (all required columns plus the system columns; values here are placeholders):

```json
{"FACILITY_ID":"X-1", "NAME":"X-1", "FACILITY_TYPE":"X-1", "COUNTRY_ISO2":"X-1", "business_date":"2026-12-01","source":"synthetic"}
```

## Sample data plan and public versus internal

Committed sample (synthetic unless stated, never above 10,000 rows per file): 7 facilities, 120 wards, 365 days of bed census (about 9,000 rows), 8,000 admissions, 4,000 waiting-time rows, 3,000 theatre sessions, 6,000 staffing rows. Larger profiles are generated on demand and never committed. Public-source rows carry their `source` so a bundle can exclude anything whose terms forbid redistribution; sizes are estimates, to be measured at build. No real personal data and no customer data is ever committed.
