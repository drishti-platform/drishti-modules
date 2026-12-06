# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The asset-management module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/asset-management/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_asset_management_sample as gen  # noqa: E402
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
""", dated="dated snapshot", enums={"ASSET_CLASS": ["EQUITY", "FIXED_INCOME", "MONEY_MARKET"]}, see=["am-benchmark-constituent", "am-fund"], bi=["ASSET_CLASS", "CURRENCY"], retention=40),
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
""", links={"BENCHMARK_ID": "am-benchmark"}, ranges={"WEIGHT_PCT": (0, 100)}, name="SECURITY_ID", see=["am-benchmark"], bi=["BENCHMARK_ID", "WEIGHT_PCT"]),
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
    "id": "asset-management", "domain": "assets", "code": "AMG", "title": "Asset management", "menu": "assets", "icon": "pie-chart", "home": "assets",
    "about": "Funds, benchmarks, holdings, exposure breakdowns, look-through, NAV and performance as supplied",
    "intro": "Funds and benchmarks, their holdings and constituents, exposure breakdowns by sector, country and asset class, look-through from funds that hold funds, NAV and performance. "
             "**The module does not price, calculate performance or compute NAV.** Market values, NAVs and returns are as fund accounting, the index provider and the performance system supplied them.",
    "what": "A set of eight kinds with a lens, a Home and BI models. A reader moves from a fund to its holdings, its exposure breakdowns, its benchmark and constituents, its parent or underlying funds (look-through) and its NAV and performance history. "
            "`am_active_weight` and `am_active_return` (calc) are plain arithmetic for a comparison. Fund holdings from public filings can arrive through `listed-companies` later.",
    "lens_title": "Drishti Funds", "lens_about": "Funds, holdings, exposures, NAV and performance as fund accounting and the performance system supply them. Nothing is priced or computed here",
    "home_about": "Funds by strategy, the latest NAV and returns against benchmark, holdings freshness: freshness by table and what needs you",
    "placeholder": "AMGFD <fund id>, AMGHD <holding id>, AMGPF <performance id>  then <GO>",
    "optional": {"listed-companies": ">=1.0 <2", "market-data": ">=1.0 <2", "geography": ">=0.1 <1", "reference-data": ">=1.0 <2"}, "optional_kinds": {"geography": ["country"]},
    "dep_optional": "`listed-companies` (public fund holdings and issuers), `market-data` (FX), `geography` (country joins), `reference-data` (issuer parties); without them those joins are off and say which data was not found.",
    "customer_source": "Fund accounting, the performance system, the index provider's files and the portfolio system (exports as JSONL)",
    "sources_text": "No public source is built in. A site loads fund accounting's holdings and NAV, the index provider's constituents and the performance system's returns, one JSONL file per table and business date. Public fund holdings (for example regulatory filings) can come through `listed-companies` once that module exists.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; `SECURITY_ID` joins to a `listed-companies` issuer or a `market-data` instrument by the identifier a site supplies.\n- Look-through is data: `am-lookthrough` rows name the underlying fund; the module does not compute a look-through itself.",
    "as_supplied": "MARKET_VALUE, WEIGHT_PCT, NAV_TOTAL, NAV_PER_UNIT and the returns are the supplying systems' own; the module never prices, rebalances or computes performance.",
    "safety": ["**Everything is as supplied.** The module does not price, compute NAV or calculate performance.", "**Synthetic data only** is committed."],
    "roles": [("assets-viewer", list(K_), {}), ("assets-manager", list(K_), {"am-fund": "MANAGER_ID = $user.name"})],
    "use_text": "**From fund to holdings.** `AMGFD <id>` shows a fund with its strategy, benchmark and manager; `AMGHD <id>` a holding with its value and weight as supplied; `AMGEX <id>` an exposure bucket; `AMGLT <id>` a fund-in-fund link; `AMGNV <id>` the NAV of a day; "
                "`AMGPF <id>` a period's return beside the benchmark's. Exposures and weights are shown as the reporting system supplied them.",
    "tutorial_goal": "follow a fund to its holdings, exposures, benchmark, NAV and performance.",
    "scenarios": [
        ("Funds and benchmarks", "`AMGFD AFD-0001` shows a fund and its benchmark; `AMGBM ABM-001` the benchmark.", "python tools/drishti.py asset-management tally am-fund --by STRATEGY"),
        ("Holdings and exposures", "`AMGHD <id>` shows a position; the exposure kind `AMGEX` gives the sector and country breakdown as supplied, so a reader can compare it with the holdings.", "python tools/drishti.py asset-management tally am-holding --by SECTOR --sum MARKET_VALUE"),
        ("Look-through", "`AMGLT <id>` shows a fund that holds another fund and the weight; open the underlying fund from it.", "python tools/drishti.py asset-management tally am-lookthrough --by UNDERLYING_FUND_ID"),
        ("NAV and performance", "`AMGNV <id>` shows a NAV and its units; `AMGPF <id>` the fund's and benchmark's returns as supplied.", "python tools/drishti.py asset-management tally am-performance --by PERIOD\npython tools/drishti.py asset-management verify --only am-exposure"),
    ],
    "next_text": "Bind fund accounting's holdings and NAV; load the index provider's constituents; join holdings to `listed-companies` issuers.",
    "tally": ("am-holding", "SECTOR", "MARKET_VALUE"),
    "rachana_text": "no function of its own; holdings join to funds: `join am-holding to am-fund on FUND_ID`.",
    "genui": [("am_fund_view", "a fund with its benchmark, NAV and latest performance", ["am-fund", "am-benchmark", "am-nav", "am-performance"]), ("am_holdings", "a fund's holdings and exposure breakdowns", ["am-holding", "am-exposure"]),
              ("am_lookthrough", "funds held by funds", ["am-lookthrough"])],
    "calc": [("am_active_weight", "am_active_weight(fund_weight, benchmark_weight)", "fund weight minus benchmark weight, in percentage points", "am_active_weight(WEIGHT_PCT, BENCH_WEIGHT_PCT)"),
             ("am_active_return", "am_active_return(fund_return, benchmark_return)", "fund return minus benchmark return", "am_active_return(FUND_RETURN_PCT, BENCHMARK_RETURN_PCT)"), ("am_weight", "am_weight(value, total)", "a value as a share of a total, in percent", "am_weight(MARKET_VALUE, FUND_TOTAL)")],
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

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
