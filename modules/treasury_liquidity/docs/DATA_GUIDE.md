<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# treasury_liquidity: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/treasury_liquidity/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `treasury`. **Lake tables:** `treasury.liquidity-account`, `treasury.cash-position`, `treasury.cash-flow`, `treasury.funding-instrument`, `treasury.liquidity-ladder`, `treasury.hqla-holding`, `treasury.regulatory-ratio`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## liquidity-account (key ACCOUNT_ID; id `TAC-<...>`; dated snapshot)

A cash, nostro, collateral or central-bank account the treasury watches, with its bank, entity and currency. One row per treasury account per business date, keyed by ACCOUNT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ACCOUNT_ID | id | R | Account id: TAC- and a number |
| NAME | text | R | Account name |
| LEGAL_ENTITY | text | R | The legal entity that owns it |
| CURRENCY | code | R | ISO 4217 currency (one of `USD`, `EUR`, `GBP`, `CAD`, `CHF`, `JPY`) |
| ACCOUNT_TYPE | code | R | NOSTRO, VOSTRO, OPERATING, COLLATERAL or CENTRAL_BANK (one of `NOSTRO`, `VOSTRO`, `OPERATING`, `COLLATERAL`, `CENTRAL_BANK`) |
| BANK_NAME | text | R | The bank that holds it (invented in the sample) |
| COUNTRY_ISO2 | code | R | Country of the bank (joins to geography) |
| STATUS | code | R | ACTIVE or CLOSED (one of `ACTIVE`, `CLOSED`) |

## cash-position (key POSITION_ID; id `TCP-<...>`; business_date)

An account's opening and closing balance for a value date, and the projected balance the treasury system supplied. One row per cash position per business date, keyed by POSITION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| POSITION_ID | id | R | Position id: TCP-, the account number and the date |
| ACCOUNT_ID | id | R | The account (link to `liquidity-account`) |
| VALUE_DATE | date | R | The value date |
| CURRENCY | code | R | ISO 4217 currency of the balances (one of `USD`, `EUR`, `GBP`, `CAD`, `CHF`, `JPY`) |
| OPENING_BALANCE | amount | R | Opening balance in the account currency |
| CLOSING_BALANCE | amount | R | Closing balance in the account currency (may be negative) |
| PROJECTED_BALANCE | amount | O | Projected closing balance as supplied; never forecast here |
| CLOSING_USD | amount(USD) | R | Closing balance in US dollars at the supplied rate |

## cash-flow (key FLOW_ID; id `TCF-<...>`; business_date)

A cash movement on an account for a value date, with its category and settlement status. One row per cash flow per business date, keyed by FLOW_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FLOW_ID | id | R | Flow id: TCF-, the date and a number |
| ACCOUNT_ID | id | R | The account (link to `liquidity-account`) |
| VALUE_DATE | date | R | The value date |
| DIRECTION | code | R | IN or OUT (one of `IN`, `OUT`) |
| CATEGORY | code | R | CUSTOMER_PAYMENT, DERIVATIVE_SETTLEMENT, DEBT_SERVICE, TAX, PAYROLL, FX_SETTLEMENT or SECURITIES_SETTLEMENT (one of `CUSTOMER_PAYMENT`, `DERIVATIVE_SETTLEMENT`, `DEBT_SERVICE`, `TAX`, `PAYROLL`, `FX_SETTLEMENT`, `SECURITIES_SETTLEMENT`) |
| AMOUNT | amount | R | Amount in the account currency |
| CURRENCY | code | R | ISO 4217 currency (one of `USD`, `EUR`, `GBP`, `CAD`, `CHF`, `JPY`) |
| AMOUNT_USD | amount(USD) | R | Amount in US dollars at the supplied rate |
| STATUS | code | R | EXPECTED, CONFIRMED, SETTLED or FAILED (one of `EXPECTED`, `CONFIRMED`, `SETTLED`, `FAILED`) |
| COUNTERPARTY_ID | text | O | The counterparty (an id of reference_data) |

## funding-instrument (key FUNDING_ID; id `TFN-<...>`; dated snapshot)

A deposit, repo, commercial paper, bond or central-bank facility with its notional, maturity and rate as supplied. One row per funding instrument per business date, keyed by FUNDING_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FUNDING_ID | id | R | Funding id: TFN- and a number |
| INSTRUMENT_TYPE | code | R | DEPOSIT, REPO, COMMERCIAL_PAPER, BOND or CENTRAL_BANK_FACILITY (one of `DEPOSIT`, `REPO`, `COMMERCIAL_PAPER`, `BOND`, `CENTRAL_BANK_FACILITY`) |
| COUNTERPARTY_NAME | text | R | The counterparty (invented in the sample) |
| CURRENCY | code | R | ISO 4217 currency (one of `USD`, `EUR`, `GBP`, `CAD`, `CHF`, `JPY`) |
| NOTIONAL | amount | R | Notional in the currency |
| START_DATE | date | R | Start date |
| MATURITY_DATE | date | R | Maturity date |
| RATE_PCT | amount | R | Rate in percent as contracted; supplied |
| SECURED | flag | R | Whether it is secured |

Rules checked by `verify`: an instrument matures after it starts.

## liquidity-ladder (key LADDER_ID; id `TLD-<...>`; business_date)

One time bucket of the liquidity ladder: inflows, outflows and gaps in US dollars, as the treasury system supplied them. One row per liquidity ladder bucket per business date, keyed by LADDER_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LADDER_ID | id | R | Ladder id: TLD-, the date and the bucket |
| AS_OF_DATE | date | R | The business date |
| BUCKET | code | R | OVERNIGHT, 2-7D, 8-30D, 31-90D, 91-180D, 181-365D or OVER-1Y (one of `OVERNIGHT`, `2-7D`, `8-30D`, `31-90D`, `91-180D`, `181-365D`, `OVER-1Y`) |
| CURRENCY | code | R | ALL, or a currency |
| INFLOWS_USD | amount(USD) | R | Contractual inflows in the bucket as supplied |
| OUTFLOWS_USD | amount(USD) | R | Contractual outflows in the bucket as supplied |
| NET_GAP_USD | amount(USD) | R | Inflows minus outflows as supplied |
| CUMULATIVE_GAP_USD | amount(USD) | R | Running total of the net gap as supplied |

## hqla-holding (key HOLDING_ID; id `THQ-<...>`; dated snapshot)

A holding in the buffer of high-quality liquid assets, with its level, market value, haircut and encumbrance as supplied. One row per hqla holding per business date, keyed by HOLDING_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HOLDING_ID | id | R | Holding id: THQ- and a number |
| ASSET_CLASS | code | R | CASH_CENTRAL_BANK, GOVERNMENT_BOND, COVERED_BOND or CORPORATE_BOND (one of `CASH_CENTRAL_BANK`, `GOVERNMENT_BOND`, `COVERED_BOND`, `CORPORATE_BOND`) |
| LEVEL | code | R | L1, L2A or L2B (one of `L1`, `L2A`, `L2B`) |
| CURRENCY | code | R | ISO 4217 currency |
| MARKET_VALUE_USD | amount(USD) | R | Market value in US dollars as supplied (never priced here) |
| HAIRCUT_PCT | amount | R | Regulatory haircut in percent as supplied |
| ENCUMBERED | flag | R | Whether the asset is pledged |

## regulatory-ratio (key RATIO_ID; id `TRT-<...>`; business_date)

A liquidity ratio (LCR or NSFR) with its numerator and denominator inputs and the ratio as the regulatory-reporting system supplied it. One row per regulatory ratio per business date, keyed by RATIO_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| RATIO_ID | id | R | Ratio id: TRT-, the name and the date |
| AS_OF_DATE | date | R | The business date |
| RATIO_NAME | code | R | LCR or NSFR (one of `LCR`, `NSFR`) |
| NUMERATOR_USD | amount(USD) | R | Numerator input (stock of liquid assets, or available funding) as supplied |
| DENOMINATOR_USD | amount(USD) | R | Denominator input (net outflows, or required funding) as supplied |
| RATIO_PCT | amount | R | The ratio in percent as supplied; recomputed nowhere here |
| MINIMUM_PCT | amount | R | The minimum the regulation sets |
| STATUS | code | R | ABOVE_MINIMUM or BELOW_MINIMUM as supplied (one of `ABOVE_MINIMUM`, `BELOW_MINIMUM`) |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: CLOSING_USD, PROJECTED_BALANCE, the ladder's gaps, HAIRCUT_PCT, MARKET_VALUE_USD and the ratios are the supplying systems' own; the module never prices, projects or recomputes them.

## Joins to other modules

- `COUNTRY_ISO2` joins to `geography.country`; `COUNTERPARTY_ID` of a flow joins to the `party` kind of `reference_data`.
- `*_USD` amounts are in US dollars at the rate the source supplied; a site may reconcile them against `market_data` FX.

## Sources and refresh

No public source. A site loads its account list, the day's balances and flows, the funding book, the ladder, the HQLA register and the ratios from the regulatory-reporting system, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/treasury/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/treasury/<kind>/`. `python tools/drishti.py treasury_liquidity build --lake <folder>` loads the Delta tables `treasury.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `treasury_liquidity_store` serves them. Tested with the demo connector off. Example line (`liquidity-account`, from the shipped data):

```json
{"ACCOUNT_ID":"TAC-0001","NAME":"USD collateral 01","LEGAL_ENTITY":"Synthetic Bank Group Ltd","CURRENCY":"USD","ACCOUNT_TYPE":"CENTRAL_BANK","BANK_NAME":"Synthetic Central Bank","COUNTRY_ISO2":"US","STATUS":"ACTIVE","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| liquidity-account | 20 | 2 (2026-11-23 to 2026-12-06) |
| cash-position | 100 | 10 (2026-11-23 to 2026-12-04) |
| cash-flow | 187 | 10 (2026-11-23 to 2026-12-04) |
| funding-instrument | 28 | 2 (2026-11-23 to 2026-12-06) |
| liquidity-ladder | 70 | 10 (2026-11-23 to 2026-12-04) |
| hqla-holding | 24 | 2 (2026-11-23 to 2026-12-06) |
| regulatory-ratio | 20 | 10 (2026-11-23 to 2026-12-04) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
