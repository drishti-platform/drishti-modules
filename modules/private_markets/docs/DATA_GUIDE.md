<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private_markets: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/private_markets/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `pmarkets`. **Lake tables:** `pmarkets.pm-fund`, `pmarkets.pm-commitment`, `pmarkets.pm-capital-call`, `pmarkets.pm-distribution`, `pmarkets.pm-nav-report`, `pmarkets.pm-portfolio-company`, `pmarkets.pm-performance`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## pm-fund (key FUND_ID; id `PFD-<...>`; dated snapshot)

A private markets fund with its strategy, vintage, general partner and size. One row per private fund per business date, keyed by FUND_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FUND_ID | id | R | Fund id: PFD- and a number |
| NAME | text | R | Fund name (invented in the sample) |
| STRATEGY | code | R | BUYOUT, VENTURE, GROWTH, REAL_ESTATE, INFRASTRUCTURE or PRIVATE_CREDIT (one of `BUYOUT`, `VENTURE`, `GROWTH`, `REAL_ESTATE`, `INFRASTRUCTURE`, `PRIVATE_CREDIT`) |
| VINTAGE_YEAR | integer | R | Year of the first close |
| CURRENCY | code | R | ISO 4217 currency of the fund |
| GP_NAME | text | R | The general partner (invented in the sample) |
| FUND_SIZE_USD | amount(USD) | R | Total commitments to the fund as reported |
| STATUS | code | R | FUNDRAISING, INVESTING, HARVESTING or CLOSED (one of `FUNDRAISING`, `INVESTING`, `HARVESTING`, `CLOSED`) |

## pm-commitment (key COMMITMENT_ID; id `PCM-<...>`; dated snapshot)

An investor's commitment to a fund, with the unfunded amount as the administrator reported it. One row per commitment per business date, keyed by COMMITMENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| COMMITMENT_ID | id | R | Commitment id: PCM- and a number |
| FUND_ID | id | R | The fund (link to `pm-fund`) |
| INVESTOR_NAME | text | R | The committing investor (invented in the sample) |
| COMMITTED_USD | amount(USD) | R | Amount committed |
| COMMITMENT_DATE | date | R | Date of the commitment |
| UNFUNDED_USD | amount(USD) | R | Unfunded commitment as reported; never computed here |
| STATUS | code | R | ACTIVE or TERMINATED (one of `ACTIVE`, `TERMINATED`) |

## pm-capital-call (key CALL_ID; id `PCC-<...>`; business_date)

A notice that calls part of a commitment, with its due date, purpose and funding status. One row per capital call per business date, keyed by CALL_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CALL_ID | id | R | Call id: PCC- and a number |
| COMMITMENT_ID | id | R | The commitment (link to `pm-commitment`) |
| NOTICE_DATE | date | R | Date of the notice |
| DUE_DATE | date | R | Date the money is due |
| CALL_AMOUNT_USD | amount(USD) | R | Amount called |
| PURPOSE | code | R | INVESTMENT, FEES or EXPENSES (one of `INVESTMENT`, `FEES`, `EXPENSES`) |
| STATUS | code | R | NOTIFIED, FUNDED or OVERDUE (one of `NOTIFIED`, `FUNDED`, `OVERDUE`) |

Rules checked by `verify`: a call is due after its notice.

## pm-distribution (key DISTRIBUTION_ID; id `PDS-<...>`; business_date)

A distribution paid to an investor from a commitment, with its type. One row per distribution per business date, keyed by DISTRIBUTION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| DISTRIBUTION_ID | id | R | Distribution id: PDS- and a number |
| COMMITMENT_ID | id | R | The commitment (link to `pm-commitment`) |
| PAYMENT_DATE | date | R | Date paid |
| AMOUNT_USD | amount(USD) | R | Amount paid |
| DISTRIBUTION_TYPE | code | R | RETURN_OF_CAPITAL, GAIN, INCOME or RECALLABLE (one of `RETURN_OF_CAPITAL`, `GAIN`, `INCOME`, `RECALLABLE`) |

## pm-nav-report (key NAV_REPORT_ID; id `PNV-<...>`; business_date)

The net asset value of a commitment as the general partner reported it for a quarter-end, with how old it is when received. One row per reported nav per business date, keyed by NAV_REPORT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| NAV_REPORT_ID | id | R | Report id: PNV-, the commitment number and the receipt date |
| COMMITMENT_ID | id | R | The commitment (link to `pm-commitment`) |
| REPORT_DATE | date | R | The quarter-end the NAV is for |
| RECEIVED_ON | date | R | Date the report arrived |
| REPORTED_NAV_USD | amount(USD) | R | NAV as reported by the general partner; never valued here |
| REPORT_STATUS | code | R | PRELIMINARY or FINAL (one of `PRELIMINARY`, `FINAL`) |
| STALE_DAYS | integer | R | Days between the quarter-end and receipt |

Rules checked by `verify`: a report is received after its quarter-end.

## pm-portfolio-company (key COMPANY_ID; id `PPC-<...>`; dated snapshot)

A company a fund invested in, with the cost and the fair value the general partner reported. One row per portfolio company per business date, keyed by COMPANY_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| COMPANY_ID | id | R | Company id: PPC- and a number |
| FUND_ID | id | R | The fund that holds it (link to `pm-fund`) |
| NAME | text | R | Company name (invented in the sample) |
| SECTOR | code | R | Sector (one of `SOFTWARE`, `HEALTHCARE`, `INDUSTRIALS`, `CONSUMER`, `ENERGY_TRANSITION`, `LOGISTICS`, `REAL_ASSETS`) |
| COUNTRY_ISO2 | code | R | Country (joins to geography) |
| INVESTMENT_DATE | date | R | Date of the first investment |
| INVESTED_USD | amount(USD) | R | Cost invested |
| FAIR_VALUE_USD | amount(USD) | R | Fair value as reported by the general partner; never valued here |
| STATUS | code | R | HELD, PARTIALLY_REALISED, REALISED or WRITTEN_OFF (one of `HELD`, `PARTIALLY_REALISED`, `REALISED`, `WRITTEN_OFF`) |

## pm-performance (key PERFORMANCE_ID; id `PMP-<...>`; business_date)

A fund's multiples and net IRR as the general partner or administrator reported them for a quarter-end. One row per fund performance per business date, keyed by PERFORMANCE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| PERFORMANCE_ID | id | R | Performance id: PMP- and a number |
| FUND_ID | id | R | The fund (link to `pm-fund`) |
| AS_OF_DATE | date | R | The quarter-end |
| TVPI | amount | R | Total value to paid-in as reported |
| DPI | amount | R | Distributions to paid-in as reported |
| RVPI | amount | R | Residual value to paid-in as reported |
| NET_IRR_PCT | amount | R | Net internal rate of return in percent as reported; never computed here |
| SOURCE | text | R | Who reported it |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: REPORTED_NAV_USD, FAIR_VALUE_USD, UNFUNDED_USD, TVPI, DPI, RVPI and NET_IRR_PCT are reported by the general partner or administrator; the module never values, marks or computes them. A report that has not arrived is shown as missing, with its age.

## Joins to other modules

- `COUNTRY_ISO2` joins to `geography.country`; a general partner or investor can be joined to a `reference_data` party by a supplied key.

## Sources and refresh

No public source. A site loads its commitment ledger, capital-call and distribution notices, general partners' quarterly NAV and performance reports and portfolio-company schedules, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/pmarkets/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/pmarkets/<kind>/`. `python tools/drishti.py private_markets build --lake <folder>` loads the Delta tables `pmarkets.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `private_markets_store` serves them. Tested with the demo connector off. Example line (`pm-fund`, from the shipped data):

```json
{"FUND_ID":"PFD-0001","NAME":"Thornbury Capital I (invented)","STRATEGY":"BUYOUT","VINTAGE_YEAR":2019,"CURRENCY":"USD","GP_NAME":"Synthetic GP 3","FUND_SIZE_USD":1792910000.0,"STATUS":"HARVESTING","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| pm-fund | 16 | 2 (2026-11-23 to 2026-12-06) |
| pm-commitment | 32 | 2 (2026-11-23 to 2026-12-06) |
| pm-capital-call | 37 | 13 (2026-11-23 to 2026-12-06) |
| pm-distribution | 10 | 7 (2026-11-25 to 2026-12-06) |
| pm-nav-report | 16 | 10 (2026-11-24 to 2026-12-06) |
| pm-portfolio-company | 80 | 2 (2026-11-23 to 2026-12-06) |
| pm-performance | 8 | 1 (2026-12-06 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
