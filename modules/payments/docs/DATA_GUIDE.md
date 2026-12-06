<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# payments: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/payments/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `payments`. **Lake tables:** `payments.payment-cutoff`, `payments.payment`, `payments.payment-exception`, `payments.payment-fraud-flag`, `payments.payment-flow`, `payments.payment-settlement`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## payment-cutoff (key CUTOFF_ID; id `PCT-<...>`; dated snapshot)

The daily cut-off time of a rail and currency at its settlement system. One row per payment cut-off per business date, keyed by CUTOFF_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CUTOFF_ID | id | R | Cut-off id: PCT-, the rail and the currency |
| RAIL | code | R | WIRE, ACH, SEPA, CHEQUE, INSTANT or CARD (one of `WIRE`, `ACH`, `SEPA`, `CHEQUE`, `INSTANT`, `CARD`) |
| CURRENCY | code | R | ISO 4217 currency |
| CUTOFF_TIME | text | R | Local time HH:MM after which a payment misses the day |
| TIME_ZONE | text | R | IANA time zone of the cut-off |
| SETTLEMENT_SYSTEM | text | R | The settlement system or scheme (invented in the sample) |
| BUSINESS_DAYS_ONLY | flag | R | Whether the rail runs only on business days |

## payment (key PAYMENT_ID; id `PMT-<...>`; business_date; every view audited)

One payment with its rail, direction, amount, parties, status and cut-off; the fraud score is as the fraud engine supplied it. One row per payment per business date, keyed by PAYMENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PAYMENT_ID | id | R | Payment id: PMT-, the date and a number |
| RAIL | code | R | WIRE, ACH, SEPA, CHEQUE, INSTANT or CARD (one of `WIRE`, `ACH`, `SEPA`, `CHEQUE`, `INSTANT`, `CARD`) |
| DIRECTION | code | R | IN or OUT (one of `IN`, `OUT`) |
| STATUS | code | R | INITIATED, VALIDATED, SENT, SETTLED, REJECTED or RETURNED (one of `INITIATED`, `VALIDATED`, `SENT`, `SETTLED`, `REJECTED`, `RETURNED`) |
| AMOUNT | amount | R | Amount in the payment currency |
| CURRENCY | code | R | ISO 4217 currency |
| AMOUNT_USD | amount(USD) | R | Amount in US dollars at the supplied rate |
| ORIGINATOR_NAME | text | R | Name of the originator (invented in the sample) (personal, masked by default (redact)) |
| BENEFICIARY_NAME | text | R | Name of the beneficiary (invented in the sample) (personal, masked by default (redact)) |
| ORIGIN_COUNTRY | code | R | Country of the originator |
| DEST_COUNTRY | code | R | Country of the beneficiary |
| CHANNEL | code | R | ONLINE, BRANCH, HOST_TO_HOST or API (one of `ONLINE`, `BRANCH`, `HOST_TO_HOST`, `API`) |
| INITIATED_AT | timestamp | R | When it was initiated (UTC) |
| SETTLED_AT | timestamp | O | When it settled (UTC) |
| CUTOFF_ID | id | R | The cut-off that applies to it (link to `payment-cutoff`) |
| FRAUD_SCORE | amount | O | Fraud score as supplied by the fraud engine; never computed here |
| FRAUD_FLAG | flag | R | Whether the fraud engine flagged it |

Rules checked by `verify`: a payment settles after it is initiated.

## payment-exception (key EXCEPTION_ID; id `PEX-<...>`; business_date; every view audited)

A payment that needs attention: missed cut-off, repair, hold, funds, duplicate or format error, with its owner and age. One row per payment exception per business date, keyed by EXCEPTION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EXCEPTION_ID | id | R | Exception id: PEX- and a number |
| PAYMENT_ID | id | R | The payment (link to `payment`) |
| EXCEPTION_TYPE | code | R | MISSED_CUTOFF, REPAIR_NEEDED, SANCTIONS_HOLD, INSUFFICIENT_FUNDS, DUPLICATE or FORMAT_ERROR (one of `MISSED_CUTOFF`, `REPAIR_NEEDED`, `SANCTIONS_HOLD`, `INSUFFICIENT_FUNDS`, `DUPLICATE`, `FORMAT_ERROR`) |
| RAISED_AT | timestamp | R | When it was raised (UTC) |
| STATUS | code | R | OPEN, IN_REPAIR, RESOLVED or WRITTEN_OFF (one of `OPEN`, `IN_REPAIR`, `RESOLVED`, `WRITTEN_OFF`) |
| OWNER_ID | text | R | Who works it |
| AGE_HOURS | integer | R | Hours since it was raised, as the operations system supplied it |
| RESOLUTION | text | O | How it was resolved |

## payment-fraud-flag (key FLAG_ID; id `PFF-<...>`; business_date; every view audited)

A flag the fraud engine put on a payment with its score, reason and disposition, all as supplied. One row per payment fraud flag per business date, keyed by FLAG_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FLAG_ID | id | R | Flag id: PFF- and a number |
| PAYMENT_ID | id | R | The payment (link to `payment`) |
| FLAG_SOURCE | text | R | The fraud engine that flagged it |
| SCORE | amount | R | Score as supplied; never computed here |
| REASON | code | R | NEW_BENEFICIARY, UNUSUAL_AMOUNT, UNUSUAL_COUNTRY or VELOCITY (one of `NEW_BENEFICIARY`, `UNUSUAL_AMOUNT`, `UNUSUAL_COUNTRY`, `VELOCITY`) |
| DISPOSITION | code | R | RELEASED, HELD, REJECTED or UNDER_REVIEW (one of `RELEASED`, `HELD`, `REJECTED`, `UNDER_REVIEW`) |
| FRAUD_ALERT_REF | id | O | The alert in the `fraud` module (a supplied key) |

## payment-flow (key FLOW_ID; id `PFL-<...>`; business_date)

A day's payments of a rail and currency: count, value, rejects, returns and the straight-through rate as supplied. One row per payment flow per business date, keyed by FLOW_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FLOW_ID | id | R | Flow id: PFL-, the rail, the currency and the date |
| FLOW_DATE | date | R | The business date |
| RAIL | code | R | The rail (one of `WIRE`, `ACH`, `SEPA`, `CHEQUE`, `INSTANT`, `CARD`) |
| CURRENCY | code | R | ISO 4217 currency |
| PAYMENT_COUNT | integer | R | Payments of the day |
| VALUE_USD | amount(USD) | R | Value in US dollars as supplied |
| REJECT_COUNT | integer | R | Rejected payments |
| RETURN_COUNT | integer | R | Returned payments |
| STP_RATE_PCT | amount | R | Straight-through processing rate in percent as the operations system supplied it |

## payment-settlement (key SETTLEMENT_ID; id `PST-<...>`; business_date)

A settlement system's gross and net position for a day, in US dollars as supplied. One row per payment settlement per business date, keyed by SETTLEMENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SETTLEMENT_ID | id | R | Settlement id: PST-, the cut-off and the date |
| SETTLEMENT_DATE | date | R | The business date |
| CUTOFF_ID | id | R | The rail and currency (link to `payment-cutoff`) |
| SYSTEM | text | R | The settlement system |
| CURRENCY | code | R | ISO 4217 currency |
| GROSS_IN_USD | amount(USD) | R | Gross inflows as supplied |
| GROSS_OUT_USD | amount(USD) | R | Gross outflows as supplied |
| NET_USD | amount(USD) | R | Net position as supplied (negative when the bank pays) |
| STATUS | code | R | PENDING or SETTLED (one of `PENDING`, `SETTLED`) |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: FRAUD_SCORE, SCORE, DISPOSITION, STP_RATE_PCT and the settlement positions are the supplying systems' own; the module never scores, re-routes or re-computes them.

## Joins to other modules

- `payment-fraud-flag.FRAUD_ALERT_REF` holds the id of a `fraud-alert` (supplied; the join works when `fraud` is installed).
- `ORIGIN_COUNTRY` and `DEST_COUNTRY` join to `geography.country`.

## Sources and refresh

No public source. A site loads the payment hub's payments, its cut-off table, the repair queue's exceptions, the fraud engine's flags and the settlement systems' positions, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/payments/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/payments/<kind>/`. `python tools/drishti.py payments build --lake <folder>` loads the Delta tables `payments.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `payments-store` serves them. Tested with the demo connector off. Example line (`payment-cutoff`, from the shipped data):

```json
{"CUTOFF_ID":"PCT-WIRE-USD","RAIL":"WIRE","CURRENCY":"USD","CUTOFF_TIME":"17:00","TIME_ZONE":"America/New_York","SETTLEMENT_SYSTEM":"synthetic-wire-rtgs","BUSINESS_DAYS_ONLY":true,"business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| payment-cutoff | 16 | 2 (2026-11-23 to 2026-12-06) |
| payment | 774 | 14 (2026-11-23 to 2026-12-06) |
| payment-exception | 332 | 14 (2026-11-23 to 2026-12-06) |
| payment-fraud-flag | 108 | 12 (2026-11-23 to 2026-12-06) |
| payment-flow | 110 | 14 (2026-11-23 to 2026-12-06) |
| payment-settlement | 110 | 14 (2026-11-23 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
