# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The asset_management module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/asset_management/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

STRAT = ["EQUITY", "FIXED_INCOME", "MULTI_ASSET", "MONEY_MARKET"]
K_ = {
    "am-benchmark": K("AMGBM", "Benchmark", "A reference index a fund is measured against, with its provider and currency.", "BENCHMARK_ID", "ABM", """
BENCHMARK_ID id R Benchmark id: ABM- and a number
NAME text R Index name (invented in the sample)
PROVIDER text R The index provider
ASSET_CLASS code R EQUITY, FIXED_INCOME or MONEY_MARKET
CURRENCY code R ISO 4217 currency
""", dated="dated snapshot", enums={"ASSET_CLASS": ["EQUITY", "FIXED_INCOME", "MONEY_MARKET"]}, see=["am-benchmark-constituent", "am-fund"], bi=["ASSET_CLASS", "CURRENCY"], retention=40, rows_open=True),
    "am-fund": K("AMGFD", "Fund", "A fund or mandate with its strategy, base currency, domicile, benchmark and manager.", "FUND_ID", "AFD", """
FUND_ID id R Fund id: AFD- and a number
NAME text R Fund name (invented in the sample)
STRATEGY code R EQUITY, FIXED_INCOME, MULTI_ASSET or MONEY_MARKET
BASE_CURRENCY code R ISO 4217 base currency
DOMICILE code R Country of domicile
INCEPTION_DATE date R Launch date
BENCHMARK_ID id R The benchmark it is measured against
MANAGER_ID text R The portfolio manager
STATUS code R OPEN, CLOSED or LIQUIDATING
""", dated="dated snapshot", links={"BENCHMARK_ID": "am-benchmark"}, enums={"STRATEGY": STRAT, "STATUS": ["OPEN", "CLOSED", "LIQUIDATING"]}, see=["am-holding", "am-nav", "am-performance"],
              bi=["STRATEGY", "BASE_CURRENCY", "DOMICILE", "MANAGER_ID", "STATUS"], retention=40),
    "am-holding": K("AMGHD", "Holding", "A position of a fund at a business date with its market value and weight as the accounting system supplied them.", "HOLDING_ID", "AHD", """
HOLDING_ID id R Holding id: AHD- and a number
FUND_ID id R The fund
AS_OF_DATE date R The business date
SECURITY_ID text R A synthetic security identifier
SECURITY_NAME text R Security name (invented in the sample)
ASSET_CLASS code R EQUITY or BOND
SECTOR code R The sector as classified by the data supplier
COUNTRY_ISO2 code R Country of risk (joins to geography)
CURRENCY code R ISO 4217 currency of the value
MARKET_VALUE amount R Market value in the currency, as supplied by fund accounting; never priced here
WEIGHT_PCT amount R Weight in the fund in percent as supplied
""", links={"FUND_ID": "am-fund"}, enums={"ASSET_CLASS": ["EQUITY", "BOND"], "SECTOR": gen.SECTORS}, ranges={"WEIGHT_PCT": (0, 100), "MARKET_VALUE": (0, None)}, name="SECURITY_NAME",
                    see=["am-fund", "am-exposure"], bi=["FUND_ID", "ASSET_CLASS", "SECTOR", "COUNTRY_ISO2", "MARKET_VALUE", "WEIGHT_PCT"]),
    "am-benchmark-constituent": K("AMGBC", "Benchmark constituent", "A member of a benchmark with its weight as the index provider supplied it.", "CONSTITUENT_ID", "ABC", """
CONSTITUENT_ID id R Constituent id: ABC- and a number
BENCHMARK_ID id R The benchmark
AS_OF_DATE date R The business date
SECURITY_ID text R The security's identifier
WEIGHT_PCT amount R Weight in percent as supplied
""", links={"BENCHMARK_ID": "am-benchmark"}, ranges={"WEIGHT_PCT": (0, 100)}, name="SECURITY_ID", see=["am-benchmark"], bi=["BENCHMARK_ID", "WEIGHT_PCT"], rows_open=True),
    "am-exposure": K("AMGEX", "Exposure breakdown", "A fund's weight by sector, country, asset class or currency, as the reporting system supplied it.", "EXPOSURE_ID", "AEX", """
EXPOSURE_ID id R Exposure id: AEX- and a number
FUND_ID id R The fund
AS_OF_DATE date R The business date
DIMENSION code R SECTOR, COUNTRY, ASSET_CLASS or CURRENCY
BUCKET text R The value of the dimension (for example a sector name)
WEIGHT_PCT amount R Weight in percent as supplied
VALUE amount R Value in the fund's base currency as supplied
""", links={"FUND_ID": "am-fund"}, enums={"DIMENSION": ["SECTOR", "COUNTRY", "ASSET_CLASS", "CURRENCY"]}, ranges={"WEIGHT_PCT": (0, 100)}, name="BUCKET", see=["am-holding", "am-fund"],
                      bi=["FUND_ID", "DIMENSION", "BUCKET", "WEIGHT_PCT", "VALUE"]),
    "am-lookthrough": K("AMGLT", "Look-through link", "A fund that holds another fund, with the weight of the underlying fund in the parent.", "LOOKTHROUGH_ID", "ALT", """
LOOKTHROUGH_ID id R Look-through id: ALT- and a number
FUND_ID id R The parent fund
AS_OF_DATE date R The business date
UNDERLYING_FUND_ID id R The fund it holds
WEIGHT_PCT amount R Weight of the underlying fund in the parent, as supplied
""", links={"FUND_ID": "am-fund", "UNDERLYING_FUND_ID": "am-fund"}, ranges={"WEIGHT_PCT": (0, 100)}, name="UNDERLYING_FUND_ID",
                        rules=[{"type": "differ", "a": "FUND_ID", "b": "UNDERLYING_FUND_ID", "text": "a fund does not hold itself"}], see=["am-fund", "am-holding"], bi=["FUND_ID", "UNDERLYING_FUND_ID", "WEIGHT_PCT"]),
    "am-nav": K("AMGNV", "Net asset value", "A fund's NAV, units and NAV per unit for a business date, as fund accounting supplied them.", "NAV_ID", "ANV", """
NAV_ID id R NAV id: ANV-, the fund number and the date
FUND_ID id R The fund
AS_OF_DATE date R The business date
NAV_TOTAL amount R Net asset value in the fund currency as supplied; never computed here
UNITS amount R Units outstanding as supplied
NAV_PER_UNIT amount R NAV per unit as supplied
CURRENCY code R ISO 4217 currency
""", links={"FUND_ID": "am-fund"}, ranges={"NAV_TOTAL": (0, None)}, name="CURRENCY", see=["am-fund", "am-performance"], bi=["FUND_ID", "AS_OF_DATE", "NAV_TOTAL", "NAV_PER_UNIT"]),
    "am-performance": K("AMGPF", "Performance", "A fund's return over a period against its benchmark's, as the performance system supplied it.", "PERFORMANCE_ID", "APF", """
PERFORMANCE_ID id R Performance id: APF- and a number
FUND_ID id R The fund
AS_OF_DATE date R The business date
PERIOD code R MTD, QTD, YTD or 1Y
FUND_RETURN_PCT amount R Fund return in percent as supplied; never computed here
BENCHMARK_RETURN_PCT amount R Benchmark return in percent as supplied
ACTIVE_RETURN_PCT amount R Fund minus benchmark in percent as supplied
SOURCE_SYSTEM text R The performance system that supplied it
""", links={"FUND_ID": "am-fund"}, enums={"PERIOD": gen.PERIODS}, name="PERIOD", see=["am-fund", "am-nav"], bi=["FUND_ID", "PERIOD", "FUND_RETURN_PCT", "BENCHMARK_RETURN_PCT", "ACTIVE_RETURN_PCT"]),
}

S = {
    "version": "0.1.3", "changes": [("0.1.3", 'Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them.'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "asset_management", "domain": "assets", "code": "AMG", "title": "Asset management", "menu": "assets", "icon": "pie-chart",     "about": "Funds, benchmarks, holdings, exposure breakdowns, look-through, NAV and performance as supplied",
    "intro": "Funds and benchmarks, their holdings and constituents, exposure breakdowns by sector, country and asset class, look-through from funds that hold funds, NAV and performance. "
             "**The module does not price, calculate performance or compute NAV.** Market values, NAVs and returns are as fund accounting, the index provider and the performance system supplied them.",
    "what": "A set of eight kinds with a lens, a Home and BI models. A reader moves from a fund to its holdings, its exposure breakdowns, its benchmark and constituents, its parent or underlying funds (look-through) and its NAV and performance history. "
            "`am_active_weight` and `am_active_return` (calc) are plain arithmetic for a comparison. Fund holdings from public filings can arrive through `listed_companies` later.",
    "lens_title": "Drishti Funds", "lens_about": "Funds, holdings, exposures, NAV and performance as fund accounting and the performance system supply them. Nothing is priced or computed here",
    "home_about": "Funds by strategy, the latest NAV and returns against benchmark, holdings freshness: freshness by table and what needs you",
    "placeholder": "AMGFD <fund id>, AMGHD <holding id>, AMGPF <performance id>  then <GO>",
    "optional": {"listed_companies": ">=1.0 <2", "market_data": ">=1.0 <2", "geography": ">=0.1 <1", "reference_data": ">=1.0 <2"}, "pack_fields": ["FUND_ID"],   # another module uses the name for its own kind: this pack's links only
    "optional_kinds": {"geography": ["country"]},
    "dep_optional": "`listed_companies` (public fund holdings and issuers), `market_data` (FX), `geography` (country joins), `reference_data` (issuer parties); without them those joins are off and say which data was not found.",
    "customer_source": "Fund accounting, the performance system, the index provider's files and the portfolio system (exports as JSONL)",
    "sources_text": "No public source is built in. A site loads fund accounting's holdings and NAV, the index provider's constituents and the performance system's returns, one JSONL file per table and business date. Public fund holdings (for example regulatory filings) can come through `listed_companies` once that module exists.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; `SECURITY_ID` joins to a `listed_companies` issuer or a `market_data` instrument by the identifier a site supplies.\n- Look-through is data: `am-lookthrough` rows name the underlying fund; the module does not compute a look-through itself.",
    "as_supplied": "MARKET_VALUE, WEIGHT_PCT, NAV_TOTAL, NAV_PER_UNIT and the returns are the supplying systems' own; the module never prices, rebalances or computes performance.",
    "safety": ["**Everything is as supplied.** The module does not price, compute NAV or calculate performance.", "**Synthetic data only** is committed."],
    "roles": [("assets-viewer", list(K_), {}), ("assets-manager", list(K_), {"am-fund": "MANAGER_ID = $user.name"})],
    "use_text": "**From fund to holdings.** `AMGFD <id>` shows a fund with its strategy, benchmark and manager; `AMGHD <id>` a holding with its value and weight as supplied; `AMGEX <id>` an exposure bucket; `AMGLT <id>` a fund-in-fund link; `AMGNV <id>` the NAV of a day; "
                "`AMGPF <id>` a period's return beside the benchmark's. Exposures and weights are shown as the reporting system supplied them.",
    "tutorial_goal": "follow a fund to its holdings, exposures, benchmark, NAV and performance.",
    "scenarios": [
        ("Funds and benchmarks", "`AMGFD AFD-0001` shows a fund and its benchmark; `AMGBM ABM-001` the benchmark.", "python tools/drishti.py asset_management tally am-fund --by STRATEGY"),
        ("Holdings and exposures", "`AMGHD <id>` shows a position; the exposure kind `AMGEX` gives the sector and country breakdown as supplied, so a reader can compare it with the holdings.", "python tools/drishti.py asset_management tally am-holding --by SECTOR --sum MARKET_VALUE"),
        ("Look-through", "`AMGLT <id>` shows a fund that holds another fund and the weight; open the underlying fund from it.", "python tools/drishti.py asset_management tally am-lookthrough --by UNDERLYING_FUND_ID"),
        ("NAV and performance", "`AMGNV <id>` shows a NAV and its units; `AMGPF <id>` the fund's and benchmark's returns as supplied.", "python tools/drishti.py asset_management tally am-performance --by PERIOD\npython tools/drishti.py asset_management verify --only am-exposure"),
    ],
    "next_text": "Bind fund accounting's holdings and NAV; load the index provider's constituents; join holdings to `listed_companies` issuers.",
    "tally": ("am-holding", "SECTOR", "MARKET_VALUE"),
    "rachana_text": "its functions are the calc functions above; holdings join to funds: `join am-holding to am-fund on FUND_ID`.",
    "genui": [("am_fund_view", "a fund with its benchmark, NAV and latest performance", ["am-fund", "am-benchmark", "am-nav", "am-performance"]), ("am_holdings", "a fund's holdings and exposure breakdowns", ["am-holding", "am-exposure"]),
              ("am_lookthrough", "funds held by funds", ["am-lookthrough"])],
    "presets": [{"id": "holdings-by-sector", "title": "Holdings by fund and sector", "word": "AMGHDP", "source": "bi.assets_am_holding", "detail": "Market value by fund and sector", "rows": ["FUND_ID"], "columns": ["SECTOR"], "values": ["Market value"]},
                {"id": "exposure-by-bucket", "title": "Exposure by dimension", "word": "AMGEXP", "source": "bi.assets_am_exposure", "detail": "Weight by dimension and bucket", "rows": ["DIMENSION", "BUCKET"], "values": ["Average weight (%)"]},
                {"id": "performance-by-fund", "title": "Performance by fund and period", "word": "AMGPFP", "source": "bi.assets_am_performance", "detail": "Returns as supplied by fund and period", "rows": ["FUND_ID"], "columns": ["PERIOD"], "values": ["Fund return (%)"]}],
    "models": [
        {"name": "holdings-review", "title": "Holdings review", "description": "Holdings by fund, asset class, sector and country.", "tables": [("hold", "assets_am_holding", "fact")],
         "measures": [("Market value", "sum(hold.MARKET_VALUE)", "amount0", "Sum of the supplied market values."), ("Positions", "count(hold)", None, "How many positions."), ("Average weight (%)", "avg(hold.WEIGHT_PCT)", None, "Simple average of the supplied weights.")]},
        {"name": "exposure-review", "title": "Exposure review", "description": "Supplied exposure breakdowns and benchmark weights.", "tables": [("expo", "assets_am_exposure", "fact"), ("bm", "assets_am_benchmark_constituent", "fact")],
         "measures": [("Average weight (%)", "avg(expo.WEIGHT_PCT)", None, "Simple average of the supplied weights."), ("Exposure value", "sum(expo.VALUE)", "amount0", "Sum of the supplied values."), ("Benchmark constituents", "count(bm)", None, "How many constituents.")]},
        {"name": "nav-and-performance", "title": "NAV and performance", "description": "NAV by fund and day; returns as supplied.", "tables": [("nav", "assets_am_nav", "fact"), ("perf", "assets_am_performance", "fact")],
         "measures": [("NAV total", "sum(nav.NAV_TOTAL)", "amount0", "Sum of the supplied NAVs."), ("Fund return (%)", "avg(perf.FUND_RETURN_PCT)", None, "Simple average of the supplied fund returns."), ("Active return (%)", "avg(perf.ACTIVE_RETURN_PCT)", None, "Simple average of the supplied active returns.")]}],
    "glossary": [("NAV", "Net asset value of a fund, as fund accounting supplies it.", ["net asset value"], "AMGNV"), ("Benchmark", "The index a fund is measured against.", ["index"], "AMGBM"), ("Look-through", "Seeing the holdings of the funds a fund holds.", [], "AMGLT"),
                 ("Active return", "Fund return minus benchmark return, as supplied.", ["excess return"], "AMGPF"), ("Weight", "A holding's share of a fund, in percent.", [], None), ("Strategy", "A fund's investment style: equity, fixed income, multi-asset, money market.", [], None), ("Mandate", "A segregated account managed for a client.", [], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `asset_management`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add asset_management-<version>.dmod --reason "add asset_management"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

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
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `asset_management` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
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
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.assets]
root = <lake folder>
```

`verify` prints the rows per kind (8 am-benchmark, 12 am-fund, 300 am-holding, 240 am-benchmark-constituent, 190 am-exposure, 4 am-lookthrough, 60 am-nav, 48 am-performance). `build` writes Delta tables `assets.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Funds and benchmarks',
     "parts": [
         ('ui', """`AMGFD AFD-0001` shows a fund and its benchmark; `AMGBM ABM-001` the benchmark.

The `am-fund` record page (example `AMGFD AFD-0001`) shows: Name, Strategy, Base currency, Domicile, Inception date. The `am-benchmark` record page (example `AMGBM ABM-001`) shows: Name, Provider, Asset class, Currency."""),
         ('cli', """```
python tools/drishti.py asset_management tally am-fund --by STRATEGY
```

Printed:

```
EQUITY                             4
FIXED_INCOME                       4
MULTI_ASSET                        2
MONEY_MARKET                       2
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: am-fund
mnemonic: AMGFD
key: [FUND_ID]
id-pattern: [^AFD-]
dated-by: business_date
fields:
  - {name: FUND_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: STRATEGY, type: text, presence: required, enum: [EQUITY, FIXED_INCOME, MULTI_ASSET, MONEY_MARKET]}
  - {name: BASE_CURRENCY, type: text, presence: required}
---
kind: am-benchmark
mnemonic: AMGBM
key: [BENCHMARK_ID]
id-pattern: [^ABM-]
dated-by: business_date
fields:
  - {name: BENCHMARK_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: PROVIDER, type: text, presence: required}
  - {name: ASSET_CLASS, type: text, presence: required, enum: [EQUITY, FIXED_INCOME, MONEY_MARKET]}
```"""),
     ]},
    {"title": 'Holdings and exposures',
     "parts": [
         ('ui', """`AMGHD <id>` shows a position; the exposure kind `AMGEX` gives the sector and country breakdown as supplied, so a reader can compare it with the holdings.

The `am-holding` record page (example `AMGHD AHD-000001`) shows: As of date, Security id, Security name, Asset class, Sector. The `am-exposure` record page (example `AMGEX AEX-000001`) shows: As of date, Dimension, Bucket, Weight pct, Value."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: am-holding
mnemonic: AMGHD
key: [HOLDING_ID]
id-pattern: [^AHD-]
dated-by: business_date
fields:
  - {name: HOLDING_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: am-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: SECURITY_ID, type: text, presence: required}
---
kind: am-exposure
mnemonic: AMGEX
key: [EXPOSURE_ID]
id-pattern: [^AEX-]
dated-by: business_date
fields:
  - {name: EXPOSURE_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: am-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: DIMENSION, type: text, presence: required, enum: [SECTOR, COUNTRY, ASSET_CLASS, CURRENCY]}
```"""),
     ]},
    {"title": 'Look-through',
     "parts": [
         ('ui', """`AMGLT <id>` shows a fund that holds another fund and the weight; open the underlying fund from it.

The `am-lookthrough` record page (example `AMGLT ALT-00001`) shows: As of date, Weight pct."""),
         ('cli', """```
python tools/drishti.py asset_management tally am-lookthrough --by UNDERLYING_FUND_ID
```

Printed:

```
AFD-0001                           2
AFD-0003                           2
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: am-lookthrough
mnemonic: AMGLT
key: [LOOKTHROUGH_ID]
id-pattern: [^ALT-]
dated-by: business_date
fields:
  - {name: LOOKTHROUGH_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: am-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: UNDERLYING_FUND_ID, type: id, presence: required, link: am-fund}
```"""),
     ]},
    {"title": 'NAV and performance',
     "parts": [
         ('ui', """`AMGNV <id>` shows a NAV and its units; `AMGPF <id>` the fund's and benchmark's returns as supplied.

The `am-nav` record page (example `AMGNV ANV-0001-20261123`) shows: As of date, Nav total, Units, Nav per unit, Currency. The `am-performance` record page (example `AMGPF APF-000001`) shows: As of date, Period, Fund return pct, Benchmark return pct, Active return pct."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: am-nav
mnemonic: AMGNV
key: [NAV_ID]
id-pattern: [^ANV-]
dated-by: business_date
fields:
  - {name: NAV_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: am-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: NAV_TOTAL, type: amount, presence: required}
---
kind: am-performance
mnemonic: AMGPF
key: [PERFORMANCE_ID]
id-pattern: [^APF-]
dated-by: business_date
fields:
  - {name: PERFORMANCE_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: am-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: PERIOD, type: text, presence: required, enum: [MTD, QTD, YTD, 1Y]}
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `AMGHDP` (market value by fund and sector); `AMGEXP` (weight by dimension and bucket); `AMGPFP` (returns as supplied by fund and period). The BI models are "Holdings review", "Exposure review", "NAV and performance" (`tables/assets/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py asset_management tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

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
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/asset_management/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind fund accounting's holdings and NAV; load the index provider's constituents; join holdings to `listed_companies` issuers."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
