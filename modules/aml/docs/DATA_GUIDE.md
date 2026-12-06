<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# aml: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/aml/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `aml`. **Lake tables:** `aml.aml-customer`, `aml.aml-account`, `aml.aml-transaction`, `aml.aml-alert`, `aml.aml-case`, `aml.aml-case-decision`, `aml.aml-report`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## aml-customer (key CUSTOMER_ID; id `ACU-<...>`; dated snapshot; every view audited)

A customer under monitoring with the risk rating the bank's own process supplied. One row per aml customer per business date, keyed by CUSTOMER_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CUSTOMER_ID | id | R | Customer id: ACU- and a number |
| NAME | text | R | Customer name (fictitious in the sample) (personal, masked by default (redact)) |
| CUSTOMER_TYPE | code | R | PERSON or ENTITY (one of `PERSON`, `ENTITY`) |
| COUNTRY_ISO2 | code | R | Country of residence or registration (ISO 3166-1 alpha-2; joins to geography) |
| REGION | code | R | The bank's region of the customer (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| SEGMENT | code | R | Business segment (one of `RETAIL`, `SME`, `CORPORATE`, `PRIVATE`) |
| ONBOARDED_ON | date | R | Date the relationship started |
| RISK_RATING | code | R | Customer risk rating as supplied by the bank's rating process; never recomputed here (one of `LOW`, `MEDIUM`, `HIGH`) |
| RATING_DATE | date | R | Date of that rating |
| PEP_FLAG | flag | R | Politically exposed person, as supplied |
| PARTY_REF | id | O | Link to the reference_data party (optional module) |
| DATE_OF_BIRTH | date | O | Date of birth of a person (shown as a band) (personal, masked by default (band)) |

## aml-account (key ACCOUNT_ID; id `AAC-<...>`; dated snapshot; every view audited)

An account of a customer, with its type, currency and status. One row per aml account per business date, keyed by ACCOUNT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ACCOUNT_ID | id | R | Account id: AAC- and a number |
| CUSTOMER_ID | id | R | Owner (link to `aml-customer`) |
| ACCOUNT_TYPE | code | R | CURRENT, SAVINGS, CARD, LOAN or TRADE (one of `CURRENT`, `SAVINGS`, `CARD`, `LOAN`, `TRADE`) |
| CURRENCY | code | R | ISO 4217 currency of the account |
| OPENED_ON | date | R | Opening date |
| STATUS | code | R | ACTIVE, DORMANT or CLOSED (one of `ACTIVE`, `DORMANT`, `CLOSED`) |
| BRANCH_COUNTRY | code | R | Country of the booking branch |
| ACCOUNT_NUMBER | text | R | Account number (only the last four digits are shown) (personal, masked by default (last4)) |

## aml-transaction (key TXN_ID; id `ATX-<...>`; business_date; every view audited)

One monetary transaction of an account, as the core system booked it. One row per aml transaction per business date, keyed by TXN_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TXN_ID | id | R | Transaction id: ATX-, the date and a number |
| ACCOUNT_ID | id | R | Account (link to `aml-account`) |
| TXN_TS | timestamp | R | When the transaction was booked (UTC) |
| TXN_TYPE | code | R | CASH_IN, CASH_OUT, WIRE_IN, WIRE_OUT, CARD or TRANSFER (one of `CASH_IN`, `CASH_OUT`, `WIRE_IN`, `WIRE_OUT`, `CARD`, `TRANSFER`) |
| DIRECTION | code | R | IN or OUT of the account (one of `IN`, `OUT`) |
| AMOUNT | amount(account-currency) | R | Amount in the account currency |
| CURRENCY | code | R | ISO 4217 currency of the amount |
| AMOUNT_USD | amount(USD) | R | Amount in US dollars at the rate the source supplied |
| COUNTERPARTY_NAME | text | O | Name of the other party (fictitious in the sample) (personal, masked by default (redact)) |
| COUNTERPARTY_COUNTRY | code | O | Country of the other party for a wire |
| CHANNEL | code | R | BRANCH, ONLINE, ATM, WIRE or CARD (one of `BRANCH`, `ONLINE`, `ATM`, `WIRE`, `CARD`) |

## aml-alert (key ALERT_ID; id `AAL-<...>`; business_date; every view audited)

An alert raised by the monitoring engine, with its score as the engine supplied it and its state in the review. One row per aml alert per business date, keyed by ALERT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ALERT_ID | id | R | Alert id: AAL- and a number |
| CUSTOMER_ID | id | R | Customer the alert is about (link to `aml-customer`) |
| ACCOUNT_ID | id | O | Account the alert is about (link to `aml-account`) |
| REGION | code | R | Region of the customer (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| SCENARIO | code | R | The monitoring scenario that fired, as the engine names it (one of `STRUCTURING`, `RAPID_MOVEMENT`, `HIGH_RISK_JURISDICTION`, `CASH_INTENSIVE`, `DORMANT_REACTIVATION`, `WATCHLIST_NAME_HIT`, `ROUND_AMOUNTS`) |
| SCORE | amount | R | Score as supplied by the monitoring engine; never computed or adjusted here |
| SEVERITY | code | R | LOW, MEDIUM, HIGH or CRITICAL as supplied (one of `LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) |
| RAISED_AT | timestamp | R | When the engine raised it (UTC) |
| STATUS | code | R | State in the review (one of `OPEN`, `IN_REVIEW`, `ESCALATED`, `CLOSED_NO_ACTION`, `LINKED_TO_CASE`) |
| TXN_COUNT | integer | R | Transactions the alert covers |
| TOTAL_AMOUNT_USD | amount(USD) | R | Sum of the covered transactions as supplied |
| ENGINE | text | R | Name of the monitoring engine that supplied it |
| CASE_ID | id | O | Case the alert was linked to (link to `aml-case`) |
| LIST_ENTRY_REF | id | O | Watch-list entry the engine matched (a supplied key into the watchlists module) |

## aml-case (key CASE_ID; id `ACS-<...>`; business_date; every view audited)

An investigation of a customer, grouping alerts, with its owner, priority and outcome. One row per aml case per business date, keyed by CASE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CASE_ID | id | R | Case id: ACS- and a number |
| CUSTOMER_ID | id | R | Customer under investigation (link to `aml-customer`) |
| REGION | code | R | Region of the customer (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| OPENED_AT | timestamp | R | When the case was opened (UTC) |
| OWNER_ID | text | R | The investigator who owns the case |
| STATUS | code | R | OPEN, UNDER_REVIEW, ESCALATED, PENDING_REPORT or CLOSED (one of `OPEN`, `UNDER_REVIEW`, `ESCALATED`, `PENDING_REPORT`, `CLOSED`) |
| PRIORITY | code | R | LOW, MEDIUM, HIGH or URGENT (one of `LOW`, `MEDIUM`, `HIGH`, `URGENT`) |
| ALERT_COUNT | integer | R | Alerts linked to the case |
| TOTAL_AMOUNT_USD | amount(USD) | R | Sum of the linked alerts' amounts |
| DUE_DATE | date | R | Date the review is due |
| CLOSED_AT | timestamp | O | When the case was closed |
| OUTCOME | code | O | NO_ACTION, REPORT_FILED or EXIT_RELATIONSHIP once closed (one of `NO_ACTION`, `REPORT_FILED`, `EXIT_RELATIONSHIP`) |

Rules checked by `verify`: a case closes after it opens.

## aml-case-decision (key DECISION_ID; id `ADC-<...>`; business_date; every view audited)

A decision on a case made by one person and checked by another (four eyes). One row per case decision per business date, keyed by DECISION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| DECISION_ID | id | R | Decision id: ADC- and a number |
| CASE_ID | id | R | Case the decision is about (link to `aml-case`) |
| DECISION_TYPE | code | R | REQUEST_INFO, ESCALATE, FILE_REPORT or CLOSE_NO_ACTION (one of `REQUEST_INFO`, `ESCALATE`, `FILE_REPORT`, `CLOSE_NO_ACTION`) |
| MAKER_ID | text | R | The person who made (proposed) the decision |
| MADE_AT | timestamp | R | When it was made (UTC) |
| CHECKER_ID | text | O | The second person who checked it |
| CHECKED_AT | timestamp | O | When it was checked (UTC) |
| DECISION_STATUS | code | R | PENDING_CHECK, APPROVED or REJECTED (one of `PENDING_CHECK`, `APPROVED`, `REJECTED`) |
| RATIONALE | text | O | Free-text reason (fictitious in the sample) (personal, masked by default (redact)) |

Rules checked by `verify`: four eyes: the checker must differ from the maker; a decision is checked after it is made; an approved or rejected decision names its checker.

## aml-report (key REPORT_ID; id `ARP-<...>`; business_date; every view audited)

A suspicious activity or transaction report (SAR or STR) prepared for a regulator and its filing state. One row per suspicious activity report per business date, keyed by REPORT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| REPORT_ID | id | R | Report id: ARP- and a number |
| CASE_ID | id | R | Case the report comes from (link to `aml-case`) |
| REPORT_TYPE | code | R | SAR or STR (one of `SAR`, `STR`) |
| JURISDICTION | code | R | Country whose regulator receives it |
| REGULATOR | text | R | Name of the receiving unit |
| FILED_ON | date | O | Date it was filed |
| STATUS | code | R | DRAFT, PENDING_APPROVAL, FILED or ACKNOWLEDGED (one of `DRAFT`, `PENDING_APPROVAL`, `FILED`, `ACKNOWLEDGED`) |
| PREPARER_ID | text | R | Who prepared it |
| APPROVER_ID | text | O | Who approved it (a different person) |
| REGULATOR_REF | text | O | The reference the regulator returned |

Rules checked by `verify`: four eyes: the approver must differ from the preparer.

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: SCORE, SEVERITY and RISK_RATING are the engine's and the bank's own; the module never computes, adjusts or re-ranks them. A figure that is not supplied is shown as missing.

## Joins to other modules

- `aml-customer.PARTY_REF` joins to the `party` kind of `reference_data` (optional).
- `aml-alert.LIST_ENTRY_REF` joins to `watchlist-entry` of `watchlists` by the supplied key; the module does no name matching.
- `COUNTRY_ISO2`, `COUNTERPARTY_COUNTRY` and `JURISDICTION` are ISO 3166-1 codes and join to `geography.country`.

## Sources and refresh

No public source. A site loads the output of its monitoring engine (alerts with scores), core-banking customers, accounts and transactions, and its case system (cases, decisions, reports), one JSONL file per table and business date. The module's generator makes the synthetic sample only.

## Loading

The generator writes `<test-data folder>/aml/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/aml/<kind>/`. `python tools/drishti.py aml build --lake <folder>` loads the Delta tables `aml.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `aml-store` serves them. Tested with the demo connector off. Example line (`aml-customer`, from the shipped data):

```json
{"CUSTOMER_ID":"ACU-000001","NAME":"Ullswater Kingsmere","CUSTOMER_TYPE":"PERSON","COUNTRY_ISO2":"FR","REGION":"EMEA","SEGMENT":"SME","ONBOARDED_ON":"2020-07-24","RISK_RATING":"LOW","RATING_DATE":"2026-08-21","PEP_FLAG":false,"PARTY_REF":"PARTY-SYN-00001","DATE_OF_BIRTH":"1981-11-11","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| aml-customer | 120 | 2 (2026-11-23 to 2026-12-06) |
| aml-account | 236 | 2 (2026-11-23 to 2026-12-06) |
| aml-transaction | 1,062 | 14 (2026-11-23 to 2026-12-06) |
| aml-alert | 132 | 14 (2026-11-23 to 2026-12-06) |
| aml-case | 24 | 10 (2026-11-27 to 2026-12-06) |
| aml-case-decision | 52 | 10 (2026-11-27 to 2026-12-06) |
| aml-report | 1 | 1 (2026-12-06 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
