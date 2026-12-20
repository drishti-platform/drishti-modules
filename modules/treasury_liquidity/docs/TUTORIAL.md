<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# treasury_liquidity: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and read the cash picture, the ladder and the LCR with its inputs. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `treasury_liquidity`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add treasury_liquidity-<version>.dmod --reason "add treasury_liquidity"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: treasury_liquidity
landing: "home:treasury_liquidity"
requires:
  optional:
    reference_data: ">=1.0 <2"
    market_data: ">=1.0 <2"
    geography: ">=0.1 <1"
provides:
  kinds:
    treasury_liquidity:
      - liquidity-account
      - cash-position
      - cash-flow
      - funding-instrument
      - liquidity-ladder
      - hqla-holding
      - regulatory-ratio
```

## Step 2. Check and load the sample

**In the UI:** Admin, Lakes lists the loaded `treasury_liquidity` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py treasury_liquidity verify
python tools/drishti.py treasury_liquidity build --lake <lake folder>
```

Printed:

```
liquidity-account: 20 rows checked
cash-position: 100 rows checked
cash-flow: 187 rows checked
funding-instrument: 28 rows checked
liquidity-ladder: 70 rows checked
hqla-holding: 24 rows checked
regulatory-ratio: 20 rows checked
```

**YAML:** bind the lake in your `.ini`:

```ini
[lake.treasury]
root = <lake folder>
```

`verify` prints the rows per kind (20 liquidity-account, 100 cash-position, 187 cash-flow, 28 funding-instrument, 70 liquidity-ladder, 24 hqla-holding, 20 regulatory-ratio). `build` writes Delta tables `treasury.<kind>` partitioned by `business_date`.

## Step 3. Accounts and positions

**In the UI:** `TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.

The `liquidity-account` record page (example `TLQAC TAC-0001`) shows: Name, Legal entity, Currency, Account type, Bank name. The `cash-position` record page (example `TLQCP TCP-0001-20261123`) shows: Value date, Currency, Opening balance, Closing balance, Projected balance.

**From the command line:**

```
python tools/drishti.py treasury_liquidity tally cash-position --by CURRENCY --sum CLOSING_USD
```

Printed:

```
USD                               30   1,539,870,000.00
EUR                               30   6,410,638,800.00
GBP                               10   4,006,913,500.00
CAD                               10   4,765,878,000.00
CHF                               10   1,326,360,100.00
JPY                               10       2,479,469.00
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: liquidity-account
mnemonic: TLQAC
key: [ACCOUNT_ID]
id-pattern: [^TAC-]
dated-by: business_date
fields:
  - {name: ACCOUNT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: LEGAL_ENTITY, type: text, presence: required}
  - {name: CURRENCY, type: text, presence: required, enum: [USD, EUR, GBP, CAD, CHF, JPY]}
---
kind: cash-position
mnemonic: TLQCP
key: [POSITION_ID]
id-pattern: [^TCP-]
dated-by: business_date
fields:
  - {name: POSITION_ID, type: id, presence: required}
  - {name: ACCOUNT_ID, type: id, presence: required, link: liquidity-account}
  - {name: VALUE_DATE, type: date, presence: required}
  - {name: CURRENCY, type: text, presence: required, enum: [USD, EUR, GBP, CAD, CHF, JPY]}
```

## Step 4. Flows

**In the UI:** `TLQCF <id>` shows a flow with category and status. Failed flows need attention.

The `cash-flow` record page (example `TLQCF TCF-20261123-00001`) shows: Value date, Direction, Category, Amount, Currency.

**From the command line:**

```
python tools/drishti.py treasury_liquidity tally cash-flow --by STATUS --sum AMOUNT_USD
```

Printed:

```
SETTLED                          124     994,628,923.00
CONFIRMED                         29     118,394,597.00
EXPECTED                          21     155,512,338.00
FAILED                            13     100,992,373.00
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: cash-flow
mnemonic: TLQCF
key: [FLOW_ID]
id-pattern: [^TCF-]
dated-by: business_date
fields:
  - {name: FLOW_ID, type: id, presence: required}
  - {name: ACCOUNT_ID, type: id, presence: required, link: liquidity-account}
  - {name: VALUE_DATE, type: date, presence: required}
  - {name: DIRECTION, type: text, presence: required, enum: [IN, OUT]}
```

## Step 5. The ladder

**In the UI:** `TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.

The `liquidity-ladder` record page (example `TLQLD TLD-20261123-OVERNIGHT`) shows: As of date, Bucket, Currency, Inflows usd, Outflows usd.

**From the command line:**

```
python tools/drishti.py treasury_liquidity tally liquidity-ladder --by BUCKET --sum NET_GAP_USD
```

Printed:

```
OVERNIGHT                         10   6,905,180,000.00
2-7D                              10   6,857,440,000.00
8-30D                             10  -5,215,570,000.00
31-90D                            10  -1,228,720,000.00
91-180D                           10  -2,081,680,000.00
181-365D                          10   2,230,190,000.00
OVER-1Y                           10  -5,657,200,000.00
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: liquidity-ladder
mnemonic: TLQLD
key: [LADDER_ID]
id-pattern: [^TLD-]
dated-by: business_date
fields:
  - {name: LADDER_ID, type: id, presence: required}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: BUCKET, type: text, presence: required, enum: [OVERNIGHT, 2-7D, 8-30D, 31-90D, 91-180D, 181-365D, OVER-1Y]}
  - {name: CURRENCY, type: text, presence: required}
```

## Step 6. HQLA and ratios

**In the UI:** `TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.

The `hqla-holding` record page (example `TLQHQ THQ-0001`) shows: Asset class, Level, Currency, Market value usd, Haircut pct. The `regulatory-ratio` record page (example `TLQRT TRT-LCR-20261123`) shows: As of date, Ratio name, Numerator usd, Denominator usd, Ratio pct.

**From the command line:**

```
python tools/drishti.py treasury_liquidity tally regulatory-ratio --by RATIO_NAME
```

Printed:

```
LCR                               10
NSFR                              10
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: hqla-holding
mnemonic: TLQHQ
key: [HOLDING_ID]
id-pattern: [^THQ-]
dated-by: business_date
fields:
  - {name: HOLDING_ID, type: id, presence: required}
  - {name: ASSET_CLASS, type: text, presence: required, enum: [CASH_CENTRAL_BANK, GOVERNMENT_BOND, COVERED_BOND, CORPORATE_BOND]}
  - {name: LEVEL, type: text, presence: required, enum: [L1, L2A, L2B]}
  - {name: CURRENCY, type: text, presence: required}
---
kind: regulatory-ratio
mnemonic: TLQRT
key: [RATIO_ID]
id-pattern: [^TRT-]
dated-by: business_date
fields:
  - {name: RATIO_ID, type: id, presence: required}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: RATIO_NAME, type: text, presence: required, enum: [LCR, NSFR]}
  - {name: NUMERATOR_USD, type: amount, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `TLQLDP` (ladder gaps by bucket); `TLQCFP` (flows by category and status); `TLQHQP` (hqla by level and asset class). The BI models are "Cash picture", "Ladder review", "Buffer and ratios" (`tables/treasury/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py treasury_liquidity tally <kind> --by <FIELD>`, as in the earlier steps.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  ladder-by-bucket:
    title: Ladder by bucket
    word: TLQLDP
    source: bi.treasury_liquidity_ladder
    views:
    - id: ladder-by-bucket-default
      rows: [BUCKET]
      columns: []
      values:
      - {measure: Net gap (USD), as: Net gap (USD)}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/treasury_liquidity/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting.
