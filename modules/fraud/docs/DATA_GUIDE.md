<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fraud: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/fraud/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `fraud`. **Lake tables:** `fraud.fraud-event`, `fraud.fraud-alert`, `fraud.fraud-rule-hit`, `fraud.fraud-queue`, `fraud.fraud-chargeback`, `fraud.fraud-loss`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## fraud-event (key EVENT_ID; id `FEV-<...>`; business_date; every view audited)

A card, account, application, payment or cheque event the fraud engine looked at, with the score and disposition as supplied. One row per fraud event per business date, keyed by EVENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EVENT_ID | id | R | Event id: FEV-, the date and a number |
| EVENT_TYPE | code | R | CARD_NOT_PRESENT, ACCOUNT_TAKEOVER, APPLICATION, PAYMENT_SCAM or CHECK (one of `CARD_NOT_PRESENT`, `ACCOUNT_TAKEOVER`, `APPLICATION`, `PAYMENT_SCAM`, `CHECK`) |
| CHANNEL | code | R | ONLINE, MOBILE, POS, BRANCH or CALL_CENTRE (one of `ONLINE`, `MOBILE`, `POS`, `BRANCH`, `CALL_CENTRE`) |
| REGION | code | R | Region of the event (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| CUSTOMER_REF | text | R | Opaque reference of the customer (hashed; never a name) (personal, masked by default (hash)) |
| CARD_LAST4 | text | O | Last four digits of the card, for card events (personal, masked by default (last4)) |
| OCCURRED_AT | timestamp | R | When the event happened (UTC) |
| AMOUNT | amount | R | Amount in the event currency |
| CURRENCY | code | R | ISO 4217 currency |
| AMOUNT_USD | amount(USD) | R | Amount in US dollars as supplied |
| MERCHANT_NAME | text | O | Merchant for a card event (invented in the sample) |
| COUNTRY_ISO2 | code | R | Country of the event (joins to geography) |
| DISPOSITION | code | R | GENUINE, SUSPECTED, UNDER_REVIEW or CONFIRMED_FRAUD, as the source supplied (one of `GENUINE`, `SUSPECTED`, `UNDER_REVIEW`, `CONFIRMED_FRAUD`) |
| SCORE | amount | R | Fraud score as supplied by the engine; never computed here |
| ENGINE | text | R | Engine that supplied the score |
| LIST_ENTRY_REF | id | O | Watch-list entry matched by the engine (a supplied key into watchlists) |

## fraud-alert (key ALERT_ID; id `FAL-<...>`; business_date; every view audited)

An alert on an event, in an investigator queue, with its analyst and, for a confirmed fraud, a second reviewer. One row per fraud alert per business date, keyed by ALERT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ALERT_ID | id | R | Alert id: FAL- and a number |
| EVENT_ID | id | R | The event it is about (link to `fraud-event`) |
| REGION | code | R | Region (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| RAISED_AT | timestamp | R | When raised (UTC) |
| SCORE | amount | R | Score as supplied |
| SEVERITY | code | R | LOW, MEDIUM or HIGH as supplied (one of `LOW`, `MEDIUM`, `HIGH`) |
| STATUS | code | R | OPEN, IN_REVIEW, CLOSED_FRAUD or CLOSED_GENUINE (one of `OPEN`, `IN_REVIEW`, `CLOSED_FRAUD`, `CLOSED_GENUINE`) |
| QUEUE_ID | id | R | The investigator queue (link to `fraud-queue`) |
| RULE_HITS | integer | R | Rules that fired, as supplied |
| ANALYST_ID | text | O | The analyst who took it |
| REVIEWER_ID | text | O | The second person who confirmed a fraud closure (four eyes) |

Rules checked by `verify`: four eyes: the reviewer must differ from the analyst; a fraud closure names its second reviewer.

## fraud-rule-hit (key HIT_ID; id `FRH-<...>`; business_date; every view audited)

One rule that fired on an alert, with the weight and action the rule engine supplied. One row per rule hit per business date, keyed by HIT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HIT_ID | id | R | Hit id: FRH- and a number |
| ALERT_ID | id | R | The alert (link to `fraud-alert`) |
| RULE_ID | text | R | The rule's id in the rule engine |
| RULE_NAME | text | R | The rule's name |
| HIT_AT | timestamp | R | When it fired (UTC) |
| WEIGHT | amount | R | Weight as supplied by the rule engine |
| ACTION | code | R | DECLINE, REVIEW, STEP_UP or ALLOW, as the rule engine supplied (one of `DECLINE`, `REVIEW`, `STEP_UP`, `ALLOW`) |

## fraud-queue (key QUEUE_ID; id `FQU-<...>`; dated snapshot)

A work queue of fraud alerts with its team, skill and service-level target. One row per investigator queue per business date, keyed by QUEUE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| QUEUE_ID | id | R | Queue id: FQU- and a number |
| NAME | text | R | Queue name |
| TEAM | text | R | Owning team |
| SKILL | code | R | senior or standard (one of `senior`, `standard`) |
| SLA_MINUTES | integer | R | Minutes within which an alert should be picked up |
| ANALYST_COUNT | integer | R | Analysts staffed on the queue |

## fraud-chargeback (key CHARGEBACK_ID; id `FCB-<...>`; business_date; every view audited)

A chargeback received against a fraud event, with its reason code, deadline and status. One row per chargeback per business date, keyed by CHARGEBACK_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CHARGEBACK_ID | id | R | Chargeback id: FCB- and a number |
| EVENT_ID | id | R | The disputed event (link to `fraud-event`) |
| REASON_CODE | text | R | The scheme's reason code |
| RECEIVED_ON | date | R | Date received |
| AMOUNT_USD | amount(USD) | R | Disputed amount in US dollars as supplied |
| STATUS | code | R | RECEIVED, REPRESENTED, WON or LOST (one of `RECEIVED`, `REPRESENTED`, `WON`, `LOST`) |
| DEADLINE_DATE | date | R | Date the response is due |

Rules checked by `verify`: the deadline is after the receipt.

## fraud-loss (key LOSS_ID; id `FLS-<...>`; business_date; every view audited)

A booked loss against a confirmed fraud event, as the finance system supplied it. One row per fraud loss per business date, keyed by LOSS_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LOSS_ID | id | R | Loss id: FLS- and a number |
| EVENT_ID | id | R | The event (link to `fraud-event`) |
| LOSS_TYPE | code | R | GROSS, RECOVERY or WRITE_OFF (one of `GROSS`, `RECOVERY`, `WRITE_OFF`) |
| AMOUNT_USD | amount(USD) | R | Amount in US dollars as booked |
| BOOKED_ON | date | R | Booking date |
| CATEGORY | code | R | The fraud type of the event (one of `CARD_NOT_PRESENT`, `ACCOUNT_TAKEOVER`, `APPLICATION`, `PAYMENT_SCAM`, `CHECK`) |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: SCORE, SEVERITY, DISPOSITION and rule WEIGHT and ACTION are the engines' and the analysts' own; the module never computes, adjusts or re-ranks them.

## Joins to other modules

- `fraud-event.LIST_ENTRY_REF` joins to `watchlist-entry` of `watchlists` by the supplied key (no name matching).
- `CUSTOMER_REF` is an opaque hash; a site that holds the mapping may join it to the `party` kind of `reference-data`.
- `COUNTRY_ISO2` joins to `geography.country`.

## Sources and refresh

No public source. A site loads the fraud engine's events and alerts, the rule engine's hits, its queue set-up, the chargeback system's items and the ledger's loss bookings, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/fraud/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/fraud/<kind>/`. `python tools/drishti.py fraud build --lake <folder>` loads the Delta tables `fraud.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `fraud-store` serves them. Tested with the demo connector off. Example line (`fraud-event`, from the shipped data):

```json
{"EVENT_ID":"FEV-20261123-00001","EVENT_TYPE":"CARD_NOT_PRESENT","CHANNEL":"ONLINE","REGION":"APAC","CUSTOMER_REF":"H-be558ffca9b7","CARD_LAST4":"5258","OCCURRED_AT":"2026-11-23T20:40:09Z","AMOUNT":161.86,"CURRENCY":"JPY","AMOUNT_USD":1.08,"MERCHANT_NAME":"Yarrow Ventures","COUNTRY_ISO2":"JP","DISPOSITION":"UNDER_REVIEW","SCORE":97.6,"ENGINE":"fraud-engine-b","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| fraud-event | 1,003 | 14 (2026-11-23 to 2026-12-06) |
| fraud-alert | 471 | 14 (2026-11-23 to 2026-12-06) |
| fraud-rule-hit | 956 | 14 (2026-11-23 to 2026-12-06) |
| fraud-queue | 12 | 2 (2026-11-23 to 2026-12-06) |
| fraud-chargeback | 31 | 12 (2026-11-25 to 2026-12-06) |
| fraud-loss | 104 | 14 (2026-11-23 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
