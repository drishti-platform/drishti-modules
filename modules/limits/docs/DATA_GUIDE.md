<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# limits: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/limits/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `limits`. **Lake tables:** `limits.limit-scope`, `limits.limit-definition`, `limits.limit-utilisation`, `limits.limit-breach`, `limits.limit-request`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## limit-scope (key SCOPE_ID; id `LSC-<...>`; dated snapshot)

A place a limit applies to (firm, desk, book, counterparty, country, sector) with its parent, so scopes form a tree. One row per limit scope per business date, keyed by SCOPE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SCOPE_ID | id | R | Scope id: LSC- and a code |
| SCOPE_TYPE | code | R | FIRM, DESK, BOOK, COUNTERPARTY, COUNTRY, SECTOR or PORTFOLIO (one of `FIRM`, `DESK`, `BOOK`, `COUNTERPARTY`, `COUNTRY`, `SECTOR`, `PORTFOLIO`) |
| NAME | text | R | Scope name |
| PARENT_SCOPE_ID | id | O | The scope above it in the tree (link to `limit-scope`) |

## limit-definition (key LIMIT_ID; id `LDF-<...>`; dated snapshot)

A limit on a named measure at a scope: its value, type, owner and validity. One row per limit per business date, keyed by LIMIT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LIMIT_ID | id | R | Limit id: LDF- and a number |
| NAME | text | R | Limit name |
| MEASURE | text | R | The measure the limit constrains, named as the measuring system names it |
| SCOPE_ID | id | R | The scope it applies to (link to `limit-scope`) |
| SCOPE_TYPE | code | R | The scope's type (one of `FIRM`, `DESK`, `BOOK`, `COUNTERPARTY`, `COUNTRY`, `SECTOR`, `PORTFOLIO`) |
| LIMIT_VALUE | amount | R | The limit, in the measure's unit |
| UNIT | code | R | USD, EUR or PERCENT (one of `USD`, `EUR`, `PERCENT`) |
| LIMIT_TYPE | code | R | HARD, SOFT or EARLY_WARNING (one of `HARD`, `SOFT`, `EARLY_WARNING`) |
| OWNER_ID | text | R | The person who owns the limit |
| EFFECTIVE_FROM | date | R | First day it applies |
| EFFECTIVE_TO | date | O | Last day it applies |
| STATUS | code | R | ACTIVE or SUSPENDED (one of `ACTIVE`, `SUSPENDED`) |

Rules checked by `verify`: a limit ends after it starts.

## limit-utilisation (key UTIL_ID; id `LUT-<...>`; business_date)

A limit's daily usage: the measured value as supplied by the measuring system, the limit, the utilisation and the headroom. One row per limit utilisation per business date, keyed by UTIL_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| UTIL_ID | id | R | Utilisation id: LUT-, the limit number and the date |
| LIMIT_ID | id | R | The limit (link to `limit-definition`) |
| AS_OF_DATE | date | R | The business date measured |
| MEASURE_VALUE | amount | R | The measured value as supplied by the measuring system; never computed here |
| LIMIT_VALUE | amount | R | The limit in force that day |
| UTILISATION_PCT | amount | R | Measure over limit in percent, as the limit system supplied it |
| HEADROOM | amount | R | Limit minus measure, as supplied (negative in a breach) |
| STATUS | code | R | OK, WARNING or BREACH, as supplied (one of `OK`, `WARNING`, `BREACH`) |

## limit-breach (key BREACH_ID; id `LBR-<...>`; business_date)

A day on which a limit was exceeded, with the excess, its owner and the state of the follow-up. One row per limit breach per business date, keyed by BREACH_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BREACH_ID | id | R | Breach id: LBR- and a number |
| LIMIT_ID | id | R | The limit (link to `limit-definition`) |
| DETECTED_ON | date | R | The business date of the excess |
| BREACH_AMOUNT | amount | R | Excess over the limit, as supplied |
| PERCENT_OVER | amount | R | Excess in percent of the limit, as supplied |
| SEVERITY | code | R | MEDIUM or HIGH, as the limit system classes it (one of `MEDIUM`, `HIGH`) |
| STATUS | code | R | OPEN, ACKNOWLEDGED, EXCUSED or RESOLVED (one of `OPEN`, `ACKNOWLEDGED`, `EXCUSED`, `RESOLVED`) |
| OWNER_ID | text | R | Who follows it up |
| DUE_DATE | date | R | Date by which it is to be resolved |
| RESOLVED_ON | date | O | Date resolved |

Rules checked by `verify`: a breach resolves after it is detected.

## limit-request (key REQUEST_ID; id `LAP-<...>`; business_date)

A request to raise, lower or temporarily exceed a limit, made by one person and approved by another (four eyes). One row per limit request per business date, keyed by REQUEST_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| REQUEST_ID | id | R | Request id: LAP- and a number |
| LIMIT_ID | id | R | The limit (link to `limit-definition`) |
| REQUEST_TYPE | code | R | TEMPORARY_EXCESS, INCREASE or DECREASE (one of `TEMPORARY_EXCESS`, `INCREASE`, `DECREASE`) |
| REQUESTED_VALUE | amount | R | The value asked for |
| REQUESTER_ID | text | R | Who asked |
| REQUESTED_ON | date | R | Date asked |
| APPROVER_ID | text | O | The second person who decided |
| STATUS | code | R | PENDING, APPROVED or REJECTED (one of `PENDING`, `APPROVED`, `REJECTED`) |
| EXPIRES_ON | date | O | When a temporary change ends |

Rules checked by `verify`: four eyes: the approver must differ from the requester; a decided request names its approver.

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: MEASURE_VALUE, UTILISATION_PCT, HEADROOM, STATUS and SEVERITY are the measuring and limit systems' own; the module never measures, re-computes or re-classes them.

## Joins to other modules

- A scope of type COUNTRY can carry an ISO 3166-1 code in its id and join to `geography.country` (optional).
- `MEASURE` is the measuring system's own measure name; a site may join it to the measure catalogue of its risk module.

## Sources and refresh

No public source. A site loads its limit set-up (scopes, limits, requests) and each measuring system's daily values and utilisations, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/limits/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/limits/<kind>/`. `python tools/drishti.py limits build --lake <folder>` loads the Delta tables `limits.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `limits-store` serves them. Tested with the demo connector off. Example line (`limit-scope`, from the shipped data):

```json
{"SCOPE_ID":"LSC-FIRM-ALL","SCOPE_TYPE":"FIRM","NAME":"Firm","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| limit-scope | 24 | 2 (2026-11-23 to 2026-12-06) |
| limit-definition | 48 | 2 (2026-11-23 to 2026-12-06) |
| limit-utilisation | 240 | 10 (2026-11-23 to 2026-12-04) |
| limit-breach | 11 | 8 (2026-11-25 to 2026-12-04) |
| limit-request | 11 | 8 (2026-11-23 to 2026-12-04) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
