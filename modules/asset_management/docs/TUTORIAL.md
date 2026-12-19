<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# asset_management: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a fund to its holdings, exposures, benchmark, NAV and performance. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `asset_management`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add asset_management-0.1.0.dmod --reason "add asset_management"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: asset_management
landing: "home:asset_management"
requires:
  optional:
    listed_companies: ">=1.0 <2"
    market_data: ">=1.0 <2"
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    asset_management:
      - am-benchmark
      - am-fund
      - am-holding
      - am-benchmark-constituent
      - am-exposure
      - am-lookthrough
      - am-nav
      - am-performance
```

## Step 2. Check and load the sample

```
python tools/drishti.py asset_management verify
python tools/drishti.py asset_management build --lake <lake folder>
```

Printed:

```
am-benchmark: 8 rows checked
am-fund: 12 rows checked
am-holding: 300 rows checked
am-benchmark-constituent: 240 rows checked
am-exposure: 190 rows checked
am-lookthrough: 4 rows checked
am-nav: 60 rows checked
am-performance: 48 rows checked
```

```ini
[lake.assets]
root = <lake folder>
```

`verify` prints the rows per kind (8 am-benchmark, 12 am-fund, 300 am-holding, 240 am-benchmark-constituent, 190 am-exposure, 4 am-lookthrough, 60 am-nav, 48 am-performance). `build` writes Delta tables `assets.<kind>` partitioned by `business_date`.

## Step 3. Funds and benchmarks

`AMGFD AFD-0001` shows a fund and its benchmark; `AMGBM ABM-001` the benchmark.

**From the command line:**

```
python tools/drishti.py asset_management tally am-fund --by STRATEGY
```

Printed:

```
EQUITY                             4
FIXED_INCOME                       4
MULTI_ASSET                        2
MONEY_MARKET                       2
```

## Step 4. Holdings and exposures

`AMGHD <id>` shows a position; the exposure kind `AMGEX` gives the sector and country breakdown as supplied, so a reader can compare it with the holdings.

**From the command line:**

```
python tools/drishti.py asset_management tally am-holding --by SECTOR --sum MARKET_VALUE
```

Printed:

```
GOVERNMENT                        50   2,776,765,311.19
FINANCIALS                        46   2,244,437,840.72
HEALTHCARE                        41   2,955,892,873.94
CONSUMER                          37   2,605,816,455.28
ENERGY                            35   2,566,071,272.33
TECHNOLOGY                        32   2,228,837,306.81
INDUSTRIALS                       22   1,561,397,926.31
MATERIALS                         19   1,481,317,978.86
UTILITIES                         18   1,237,043,034.56
```

## Step 5. Look-through

`AMGLT <id>` shows a fund that holds another fund and the weight; open the underlying fund from it.

**From the command line:**

```
python tools/drishti.py asset_management tally am-lookthrough --by UNDERLYING_FUND_ID
```

Printed:

```
AFD-0001                           2
AFD-0003                           2
```

## Step 6. NAV and performance

`AMGNV <id>` shows a NAV and its units; `AMGPF <id>` the fund's and benchmark's returns as supplied.

**From the command line:**

```
python tools/drishti.py asset_management tally am-performance --by PERIOD
python tools/drishti.py asset_management verify --only am-exposure
```

Printed:

```
$ python tools/drishti.py asset_management tally am-performance --by PERIOD
MTD                               12
QTD                               12
YTD                               12
1Y                                12

$ python tools/drishti.py asset_management verify --only am-exposure
am-exposure: 190 rows checked
```

## Step 7. Pivot and BI

Open a pivot preset: `AMGHDP` (market value by fund and sector); `AMGEXP` (weight by dimension and bucket); `AMGPFP` (returns as supplied by fund and period). The BI models are "Holdings review", "Exposure review", "NAV and performance" (`tables/assets/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  holdings-by-sector:
    title: Holdings by fund and sector
    word: AMGHDP
    source: bi.assets_am_holding
    views:
    - id: holdings-by-sector-default
      rows: [FUND_ID]
      columns: [SECTOR]
      values:
      - {measure: Market value, as: Market value}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/asset_management/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind fund accounting's holdings and NAV; load the index provider's constituents; join holdings to `listed_companies` issuers.
