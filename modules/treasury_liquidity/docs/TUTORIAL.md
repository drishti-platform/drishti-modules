<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# treasury_liquidity: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and read the cash picture, the ladder and the LCR with its inputs. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `treasury_liquidity`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add treasury_liquidity-0.1.0.dmod --reason "add treasury_liquidity"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py treasury_liquidity verify
python tools/drishti.py treasury_liquidity build --lake <lake folder>
```

```ini
[lake.treasury]
root = <lake folder>
```

`verify` prints the rows per kind (20 liquidity-account, 100 cash-position, 187 cash-flow, 28 funding-instrument, 70 liquidity-ladder, 24 hqla-holding, 20 regulatory-ratio). `build` writes Delta tables `treasury.<kind>` partitioned by `business_date`.

## Step 3. Accounts and positions

`TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.

**CLI:**

```
python tools/drishti.py treasury_liquidity tally cash-position --by CURRENCY --sum CLOSING_USD
```

## Step 4. Flows

`TLQCF <id>` shows a flow with category and status. Failed flows need attention.

**CLI:**

```
python tools/drishti.py treasury_liquidity tally cash-flow --by STATUS --sum AMOUNT_USD
```

## Step 5. The ladder

`TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.

**CLI:**

```
python tools/drishti.py treasury_liquidity tally liquidity-ladder --by BUCKET --sum NET_GAP_USD
```

## Step 6. HQLA and ratios

`TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.

**CLI:**

```
python tools/drishti.py treasury_liquidity tally regulatory-ratio --by RATIO_NAME
```

## Step 7. Pivot and BI

Open a pivot preset: `TLQLDP` (ladder gaps by bucket); `TLQCFP` (flows by category and status); `TLQHQP` (hqla by level and asset class). The BI models are "Cash picture", "Ladder review", "Buffer and ratios" (`bi/tables/treasury/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/treasury_liquidity/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting.
