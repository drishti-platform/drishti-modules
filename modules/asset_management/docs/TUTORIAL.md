<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset_management: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a fund to its holdings, exposures, benchmark, NAV and performance. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `asset_management`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add asset_management-0.1.0.dmod --reason "add asset_management"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py asset_management verify
python tools/drishti.py asset_management build --lake <lake folder>
```

```ini
[lake.assets]
root = <lake folder>
```

`verify` prints the rows per kind (8 am-benchmark, 12 am-fund, 300 am-holding, 240 am-benchmark-constituent, 190 am-exposure, 4 am-lookthrough, 60 am-nav, 48 am-performance). `build` writes Delta tables `assets.<kind>` partitioned by `business_date`.

## Step 3. Funds and benchmarks

`AMGFD AFD-0001` shows a fund and its benchmark; `AMGBM ABM-001` the benchmark.

**CLI:**

```
python tools/drishti.py asset_management tally am-fund --by STRATEGY
```

## Step 4. Holdings and exposures

`AMGHD <id>` shows a position; the exposure kind `AMGEX` gives the sector and country breakdown as supplied, so a reader can compare it with the holdings.

**CLI:**

```
python tools/drishti.py asset_management tally am-holding --by SECTOR --sum MARKET_VALUE
```

## Step 5. Look-through

`AMGLT <id>` shows a fund that holds another fund and the weight; open the underlying fund from it.

**CLI:**

```
python tools/drishti.py asset_management tally am-lookthrough --by UNDERLYING_FUND_ID
```

## Step 6. NAV and performance

`AMGNV <id>` shows a NAV and its units; `AMGPF <id>` the fund's and benchmark's returns as supplied.

**CLI:**

```
python tools/drishti.py asset_management tally am-performance --by PERIOD
python tools/drishti.py asset_management verify --only am-exposure
```

## Step 7. Pivot and BI

Open a pivot preset: `AMGHDP` (market value by fund and sector); `AMGEXP` (weight by dimension and bucket); `AMGPFP` (returns as supplied by fund and period). The BI models are "Holdings review", "Exposure review", "NAV and performance" (`bi/tables/assets/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/asset_management/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind fund accounting's holdings and NAV; load the index provider's constituents; join holdings to `listed_companies` issuers.
