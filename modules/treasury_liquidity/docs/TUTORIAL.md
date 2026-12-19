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
python tools/drishti.py module add treasury_liquidity-0.1.0.dmod --reason "add treasury_liquidity"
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

```ini
[lake.treasury]
root = <lake folder>
```

`verify` prints the rows per kind (20 liquidity-account, 100 cash-position, 187 cash-flow, 28 funding-instrument, 70 liquidity-ladder, 24 hqla-holding, 20 regulatory-ratio). `build` writes Delta tables `treasury.<kind>` partitioned by `business_date`.

## Step 3. Accounts and positions

`TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.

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

## Step 4. Flows

`TLQCF <id>` shows a flow with category and status. Failed flows need attention.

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

## Step 5. The ladder

`TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.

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

## Step 6. HQLA and ratios

`TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.

**From the command line:**

```
python tools/drishti.py treasury_liquidity tally regulatory-ratio --by RATIO_NAME
```

Printed:

```
LCR                               10
NSFR                              10
```

## Step 7. Pivot and BI

Open a pivot preset: `TLQLDP` (ladder gaps by bucket); `TLQCFP` (flows by category and status); `TLQHQP` (hqla by level and asset class). The BI models are "Cash picture", "Ladder review", "Buffer and ratios" (`tables/treasury/`).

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

```
python modules/treasury_liquidity/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting.
