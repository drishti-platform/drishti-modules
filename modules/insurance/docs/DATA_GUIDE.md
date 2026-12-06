<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# insurance: data guide

> **Planned design.** Tables, columns and contracts below are the intended shape. General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in [../../../docs/DATA_CONVENTIONS.md](../../../docs/DATA_CONVENTIONS.md) and are not repeated here.

**Domain folder:** `insurance`. **Lake tables:** `insurance.policy`, `insurance.exposure`, `insurance.claim`, `insurance.claim-movement`, `insurance.treaty`, `insurance.loss-triangle`.
**Reference snapshots** (full set per refresh date): `policy`, `exposure`, `claim`, `treaty`, `loss-triangle`. **Series** (new rows per business day): `claim-movement`. All are partitioned by `business_date`; an as-of query on a snapshot kind picks the latest snapshot on or before the date.

**Shell versus add-on:** shell-capable; works with no other module. **Landing:** `landing: home:insurance-book   # the Insurance book overview`.

**Dependencies:** required none; optional geography (declared as `required: false` in the data `needs.yaml`).

Presence: R required, O optional. Sens.: sensitivity tag (`PII` direct personal, `PII-pseudo` pseudonymous or banded, `commercial` confidential to its owner) and the mask or rule applied by default. Common columns on every table: `business_date`, `source`, `loaded_at`.

## policy (a policy as issued; key POLICY_NO; id `INS-P-...`; snapshot; daily snapshot of in-force policies (policy changes are new dated rows; nothing is updated in place))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| POLICY_ID | id | R | `INS-P-` + policy number |  |
| POLICY_NO | code | R | business key |  |
| INSURED_NAME | text | R | name of the insured | PII: redact |
| LINE_OF_BUSINESS | code | R | PROPERTY, MOTOR, LIABILITY, MARINE, HEALTH, LIFE, ... | commercial: row rule |
| BUSINESS_UNIT | code | O | underwriting unit | commercial: row rule |
| INCEPTION_DATE | date | R | start of cover |  |
| EXPIRY_DATE | date | R | end of cover |  |
| CURRENCY_CODE | code | R | ISO 4217 |  |
| GROSS_PREMIUM | amount | R | written premium as supplied (unit: policy currency) | commercial: row rule |
| SUM_INSURED | amount | O | as supplied |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` |  |
| STATUS | code | R | IN_FORCE, CANCELLED, EXPIRED, LAPSED |  |

## exposure (a covered risk or location on a policy; key EXPOSURE_ID; id `INS-X-...`; snapshot; daily snapshot with the policy)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| EXPOSURE_ID | id | R | `INS-X-` + policy number + `-` + sequence |  |
| POLICY_NO | code | R | link to `policy` |  |
| EXPOSURE_TYPE | code | R | BUILDING, VEHICLE, PERSON_GROUP, VESSEL, CARGO, LIABILITY |  |
| DESCRIPTION | text | O | short description (no personal data) |  |
| INSURED_VALUE | amount | R | value covered as supplied |  |
| DEDUCTIBLE | amount | O | as supplied |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` |  |
| POSTAL_ID | id | O | link to geography `postal-area`, only when a customer opts in |  |
| LAT | amount | O | degrees, only when opted in |  |
| LON | amount | O | degrees, only when opted in |  |

## claim (a claim as reported; key CLAIM_NO; id `INS-C-...`; snapshot; daily snapshot of open and recently closed claims)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| CLAIM_ID | id | R | `INS-C-` + claim number |  |
| CLAIM_NO | code | R | business key |  |
| POLICY_NO | code | R | link to `policy` |  |
| EXPOSURE_ID | id | O | link to `exposure` |  |
| CLAIMANT_REF | id | O | pseudonymous claimant token | PII-pseudo: hash |
| LOSS_DATE | date | R | date of loss (accident date) |  |
| REPORTED_DATE | date | R | date reported |  |
| CLAIM_CAUSE | code | O | broad cause code | PII-pseudo: redact |
| STATUS | code | R | OPEN, CLOSED, REOPENED, DENIED |  |
| CLOSED_DATE | date | O | when closed |  |
| CAT_EVENT | text | O | catastrophe event code as supplied |  |

## claim-movement (a payment or reserve movement on a claim; key MOVEMENT_ID; id `INS-M-...`; series; daily)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| MOVEMENT_ID | id | R | `INS-M-` + sequence |  |
| CLAIM_NO | code | R | link to `claim` |  |
| MOVEMENT_DATE | date | R | booking date |  |
| MOVEMENT_TYPE | code | R | PAID_INDEMNITY, PAID_EXPENSE, RESERVE_CHANGE, RECOVERY |  |
| AMOUNT | amount | R | signed movement (unit: policy currency) | commercial: row rule |
| CURRENCY_CODE | code | R | ISO 4217 |  |
| TREATY_ID | id | O | link to `treaty` when ceded as supplied |  |

## treaty (a reinsurance treaty; key TREATY_ID; id `INS-T-...`; snapshot; on change (monthly snapshot))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| TREATY_ID | id | R | `INS-T-` + code |  |
| NAME | text | R | treaty name |  |
| TREATY_TYPE | code | R | QUOTA_SHARE, SURPLUS, EXCESS_OF_LOSS, STOP_LOSS, FACULTATIVE |  |
| REINSURER | text | R | reinsurer name (a company) |  |
| LINE_OF_BUSINESS | code | R | lines covered | commercial: row rule |
| INCEPTION_DATE | date | R | start |  |
| EXPIRY_DATE | date | R | end |  |
| SHARE_PCT | amount | O | ceded share as supplied (unit: percent) |  |
| RETENTION | amount | O | retention as supplied |  |
| LIMIT | amount | O | limit as supplied |  |
| CURRENCY_CODE | code | R | ISO 4217 |  |

## loss-triangle (a development triangle cell (derived: aggregation of supplied claim movements); key LINE_OF_BUSINESS + ACCIDENT_PERIOD + DEVELOPMENT_PERIOD + BASIS; id `INS-L-...`; snapshot; daily or monthly, rebuilt from `claim-movement` by the loader; never hand-supplied)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| CELL_ID | id | R | `INS-L-` + line + accident period + development period + basis |  |
| LINE_OF_BUSINESS | code | R | line | commercial: row rule |
| ACCIDENT_PERIOD | code | R | year or quarter of the loss date |  |
| DEVELOPMENT_PERIOD | integer | R | periods since the accident period start |  |
| BASIS | code | R | PAID or INCURRED (incurred = paid + supplied case reserve); never ULTIMATE |  |
| AMOUNT | amount | R | cumulative sum of supplied movements (unit: reporting currency) | commercial: row rule |
| CLAIM_COUNT | integer | O | claims in the cell |  |
| CURRENCY_CODE | code | R | ISO 4217; no conversion is done unless the movements are in one currency |  |

## Sensitive fields and masks

`policy.INSURED_NAME` and `claim.CLAIMANT_REF` are personal in real data and are **masked by default** (redact and hash); the synthetic data uses invented names only. Addresses are at region level (admin-1 and country) unless a customer opts in to postal area. Premium, reserve and treaty terms are **commercial-confidential**: row rule on `LINE_OF_BUSINESS` and `BUSINESS_UNIT`. Health-related claims (`CLAIM_CAUSE`) are coded broadly and masked in the same way.

| Table.column | Tag | Default mask |
|---|---|---|
| policy.INSURED_NAME | PII | redact |
| policy.LINE_OF_BUSINESS | commercial | row rule |
| policy.BUSINESS_UNIT | commercial | row rule |
| policy.GROSS_PREMIUM | commercial | row rule |
| claim.CLAIMANT_REF | PII-pseudo | hash |
| claim.CLAIM_CAUSE | PII-pseudo | redact |
| claim-movement.AMOUNT | commercial | row rule |
| treaty.LINE_OF_BUSINESS | commercial | row rule |
| loss-triangle.LINE_OF_BUSINESS | commercial | row rule |
| loss-triangle.AMOUNT | commercial | row rule |

Masks: `hash` (stable token), `redact` (value hidden), `band` (kept only as a band), `region only` (coarsened to admin-1), `row rule` (the row is visible only to roles entitled to that value). Each sensitive field carries `sensitivity:` in its contract; the mask is applied in the pack and console parts until the framework's tag masks exist.

## Keys, history and contracts

- **Business keys:** policy `POLICY_NO`; exposure `EXPOSURE_ID`; claim `CLAIM_NO`; claim-movement `MOVEMENT_ID`; treaty `TREATY_ID`; loss-triangle `LINE_OF_BUSINESS + ACCIDENT_PERIOD + DEVELOPMENT_PERIOD + BASIS`. A key is unique within one `business_date` snapshot (reference kinds) or one business date (series kinds).
- **History:** rows are never updated in place; a change is a new dated row (snapshot kinds) or a new movement.
- **Contracts:** `contracts/<kind>.contract.yaml` per kind in the pack, class `fundamental`, with presence, type, pattern and `sensitivity` as in the tables above. Every link column must resolve in its target kind; a failed relationship is reported, never dropped silently.

## Joins to other modules' kinds

| Kind here | Column | Joins to |
|---|---|---|
| policy, exposure | COUNTRY_ISO2, ADMIN1_ISO, POSTAL_ID | geography `country`, `admin1`, `postal-area` (optional) |
| claim | POLICY_NO, EXPOSURE_ID | `policy`, `exposure` |
| claim-movement | CLAIM_NO, TREATY_ID | `claim`, `treaty` |
| later: cat-exposure | EXPOSURE_ID, ADMIN1_ISO | insured locations by peril zone |

## Sources and refresh

| Source | Output | Terms |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Customer policy, claims and treaty extracts | all kinds | customer data, never committed; a source module can map a system later |
| Public statistics, optional (for example NAIC and EIOPA aggregate releases) | market aggregates as context | terms differ by release; read in the audit; none shipped |

Each public source has one standalone refresh script (`tools/refresh_<source>.py`) writing JSONL into the test-data layout; the synthetic generator is `tools/generate_insurance.py` (seeded, deterministic). Never one combined script. Refresh scripts for public sources are written but untested against the live source (none is run by the build). All licences are the owner's understanding and must be re-checked in the public-data audit before any data is shipped.

## Loading

1. A generator or refresh script writes `${module.dir}/data/testdata/insurance/<kind>/<YYYY-MM-DD>.jsonl.gz` (one file per business date).
2. `module data insurance build` loads them into Delta tables `insurance.<kind>` under the named lake.
3. The pack's delta connector (declared in `pack.yaml`, enabled by the lake switch, `layout` columns `business_date` plus the key) serves the tables; tests run with the demo connector off.

Layout of one line of `policy` (all required columns plus the system columns; values here are placeholders):

```json
{"POLICY_ID":"X-1", "POLICY_NO":"X-1", "INSURED_NAME":"X-1", "LINE_OF_BUSINESS":"X-1", "INCEPTION_DATE":1, "EXPIRY_DATE":1, "CURRENCY_CODE":"X-1", "GROSS_PREMIUM":1, "COUNTRY_ISO2":"X-1", "STATUS":"X-1", "business_date":"2026-12-01","source":"synthetic"}
```

## Sample data plan and public versus internal

Committed sample (synthetic unless stated, never above 10,000 rows per file): 6,000 policies, 6,000 exposures, 4,000 claims, 14,000 claim movements, 20 treaties, a derived triangle set of about 3,000 cells. Larger profiles are generated on demand and never committed. Public-source rows carry their `source` so a bundle can exclude anything whose terms forbid redistribution; sizes are estimates, to be measured at build. No real personal data and no customer data is ever committed.
