# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The treasury-liquidity module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/treasury-liquidity/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_treasury_liquidity_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

CCY = ["USD", "EUR", "GBP", "CAD", "CHF", "JPY"]
K_ = {
    "liquidity-account": K("TLQAC", "Treasury account", "A cash, nostro, collateral or central-bank account the treasury watches, with its bank, entity and currency.", "ACCOUNT_ID", "TAC", """
ACCOUNT_ID id R Account id: TAC- and a number
NAME text R Account name
LEGAL_ENTITY text R The legal entity that owns it
CURRENCY code R ISO 4217 currency
ACCOUNT_TYPE code R NOSTRO, VOSTRO, OPERATING, COLLATERAL or CENTRAL_BANK
BANK_NAME text R The bank that holds it (invented in the sample)
COUNTRY_ISO2 code R Country of the bank (joins to geography)
STATUS code R ACTIVE or CLOSED
""", dated="dated snapshot", enums={"CURRENCY": CCY, "ACCOUNT_TYPE": ["NOSTRO", "VOSTRO", "OPERATING", "COLLATERAL", "CENTRAL_BANK"], "STATUS": ["ACTIVE", "CLOSED"]}, see=["cash-position", "cash-flow"],
                          bi=["ACCOUNT_TYPE", "CURRENCY", "LEGAL_ENTITY", "COUNTRY_ISO2"], retention=40),
    "cash-position": K("TLQCP", "Cash position", "An account's opening and closing balance for a value date, and the projected balance the treasury system supplied.", "POSITION_ID", "TCP", """
POSITION_ID id R Position id: TCP-, the account number and the date
ACCOUNT_ID id R The account
VALUE_DATE date R The value date
CURRENCY code R ISO 4217 currency of the balances
OPENING_BALANCE amount R Opening balance in the account currency
CLOSING_BALANCE amount R Closing balance in the account currency (may be negative)
PROJECTED_BALANCE amount O Projected closing balance as supplied; never forecast here
CLOSING_USD amount(USD) R Closing balance in US dollars at the supplied rate
""", links={"ACCOUNT_ID": "liquidity-account"}, enums={"CURRENCY": CCY}, name="CURRENCY", see=["liquidity-account", "cash-flow"], bi=["CURRENCY", "VALUE_DATE", "CLOSING_USD"]),
    "cash-flow": K("TLQCF", "Cash flow", "A cash movement on an account for a value date, with its category and settlement status.", "FLOW_ID", "TCF", """
FLOW_ID id R Flow id: TCF-, the date and a number
ACCOUNT_ID id R The account
VALUE_DATE date R The value date
DIRECTION code R IN or OUT
CATEGORY code R CUSTOMER_PAYMENT, DERIVATIVE_SETTLEMENT, DEBT_SERVICE, TAX, PAYROLL, FX_SETTLEMENT or SECURITIES_SETTLEMENT
AMOUNT amount R Amount in the account currency
CURRENCY code R ISO 4217 currency
AMOUNT_USD amount(USD) R Amount in US dollars at the supplied rate
STATUS code R EXPECTED, CONFIRMED, SETTLED or FAILED
COUNTERPARTY_ID text O The counterparty (an id of reference-data)
""", links={"ACCOUNT_ID": "liquidity-account"}, enums={"DIRECTION": ["IN", "OUT"], "CATEGORY": gen.CATS, "CURRENCY": CCY, "STATUS": ["EXPECTED", "CONFIRMED", "SETTLED", "FAILED"]}, ranges={"AMOUNT": (0, None)},
                     name="CATEGORY", see=["liquidity-account", "cash-position"], bi=["DIRECTION", "CATEGORY", "STATUS", "CURRENCY", "AMOUNT_USD"]),
    "funding-instrument": K("TLQFN", "Funding instrument", "A deposit, repo, commercial paper, bond or central-bank facility with its notional, maturity and rate as supplied.", "FUNDING_ID", "TFN", """
FUNDING_ID id R Funding id: TFN- and a number
INSTRUMENT_TYPE code R DEPOSIT, REPO, COMMERCIAL_PAPER, BOND or CENTRAL_BANK_FACILITY
COUNTERPARTY_NAME text R The counterparty (invented in the sample)
CURRENCY code R ISO 4217 currency
NOTIONAL amount R Notional in the currency
START_DATE date R Start date
MATURITY_DATE date R Maturity date
RATE_PCT amount R Rate in percent as contracted; supplied
SECURED flag R Whether it is secured
""", dated="dated snapshot", enums={"INSTRUMENT_TYPE": ["DEPOSIT", "REPO", "COMMERCIAL_PAPER", "BOND", "CENTRAL_BANK_FACILITY"], "CURRENCY": CCY}, ranges={"NOTIONAL": (0, None)}, name="COUNTERPARTY_NAME",
                           rules=[{"type": "order", "a": "START_DATE", "b": "MATURITY_DATE", "text": "an instrument matures after it starts"}], see=["liquidity-ladder"], bi=["INSTRUMENT_TYPE", "CURRENCY", "NOTIONAL"], retention=40),
    "liquidity-ladder": K("TLQLD", "Liquidity ladder bucket", "One time bucket of the liquidity ladder: inflows, outflows and gaps in US dollars, as the treasury system supplied them.", "LADDER_ID", "TLD", """
LADDER_ID id R Ladder id: TLD-, the date and the bucket
AS_OF_DATE date R The business date
BUCKET code R OVERNIGHT, 2-7D, 8-30D, 31-90D, 91-180D, 181-365D or OVER-1Y
CURRENCY code R ALL, or a currency
INFLOWS_USD amount(USD) R Contractual inflows in the bucket as supplied
OUTFLOWS_USD amount(USD) R Contractual outflows in the bucket as supplied
NET_GAP_USD amount(USD) R Inflows minus outflows as supplied
CUMULATIVE_GAP_USD amount(USD) R Running total of the net gap as supplied
""", enums={"BUCKET": gen.BUCKETS}, name="BUCKET", see=["funding-instrument", "regulatory-ratio"], bi=["BUCKET", "AS_OF_DATE", "INFLOWS_USD", "OUTFLOWS_USD", "NET_GAP_USD", "CUMULATIVE_GAP_USD"]),
    "hqla-holding": K("TLQHQ", "HQLA holding", "A holding in the buffer of high-quality liquid assets, with its level, market value, haircut and encumbrance as supplied.", "HOLDING_ID", "THQ", """
HOLDING_ID id R Holding id: THQ- and a number
ASSET_CLASS code R CASH_CENTRAL_BANK, GOVERNMENT_BOND, COVERED_BOND or CORPORATE_BOND
LEVEL code R L1, L2A or L2B
CURRENCY code R ISO 4217 currency
MARKET_VALUE_USD amount(USD) R Market value in US dollars as supplied (never priced here)
HAIRCUT_PCT amount R Regulatory haircut in percent as supplied
ENCUMBERED flag R Whether the asset is pledged
""", dated="dated snapshot", enums={"LEVEL": ["L1", "L2A", "L2B"], "ASSET_CLASS": ["CASH_CENTRAL_BANK", "GOVERNMENT_BOND", "COVERED_BOND", "CORPORATE_BOND"]}, ranges={"HAIRCUT_PCT": (0, 100)}, name="ASSET_CLASS",
                         see=["regulatory-ratio"], bi=["LEVEL", "ASSET_CLASS", "CURRENCY", "MARKET_VALUE_USD"], retention=40),
    "regulatory-ratio": K("TLQRT", "Regulatory ratio", "A liquidity ratio (LCR or NSFR) with its numerator and denominator inputs and the ratio as the regulatory-reporting system supplied it.", "RATIO_ID", "TRT", """
RATIO_ID id R Ratio id: TRT-, the name and the date
AS_OF_DATE date R The business date
RATIO_NAME code R LCR or NSFR
NUMERATOR_USD amount(USD) R Numerator input (stock of liquid assets, or available funding) as supplied
DENOMINATOR_USD amount(USD) R Denominator input (net outflows, or required funding) as supplied
RATIO_PCT amount R The ratio in percent as supplied; recomputed nowhere here
MINIMUM_PCT amount R The minimum the regulation sets
STATUS code R ABOVE_MINIMUM or BELOW_MINIMUM as supplied
""", enums={"RATIO_NAME": ["LCR", "NSFR"], "STATUS": ["ABOVE_MINIMUM", "BELOW_MINIMUM"]}, ranges={"RATIO_PCT": (0, None)}, name="RATIO_NAME", see=["liquidity-ladder", "hqla-holding"],
                         bi=["RATIO_NAME", "AS_OF_DATE", "RATIO_PCT", "MINIMUM_PCT", "STATUS"]),
}
ALLK = list(K_)

S = {
    "id": "treasury-liquidity", "domain": "treasury", "code": "TLQ", "title": "Treasury and liquidity", "menu": "treasury", "icon": "cash-stack", "home": "treasury",
    "about": "Cash positions, flows, funding, the liquidity ladder, HQLA and LCR/NSFR inputs as supplied",
    "intro": "Cash positions and flows by account, funding instruments, the liquidity ladder, the buffer of high-quality liquid assets and the LCR and NSFR inputs of a treasury. "
             "**The module does not model liquidity.** Balances, gaps, haircuts and ratios are as the treasury and regulatory-reporting systems supplied them; the module shows, explains and routes.",
    "what": "A set of seven kinds with a lens, a Home and BI models. Accounts, positions and flows give the cash picture by value date; funding instruments and the ladder give the maturity profile; "
            "HQLA holdings and the regulatory ratios give the buffer and the supplied LCR and NSFR with their inputs, so a reader can see numerator and denominator beside the ratio. "
            "`liq_lcr_pct` and `liq_gap` (calc) reproduce a ratio or a gap as plain arithmetic for a check.",
    "lens_title": "Drishti Treasury", "lens_about": "Cash, funding, the liquidity ladder, the HQLA buffer and the LCR and NSFR as the treasury systems supply them. Nothing is modelled here",
    "home_about": "Cash by currency, the ladder by bucket, ratios against their minimum, failed flows: freshness by table and what needs you",
    "placeholder": "TLQAC <account id>, TLQCP <position id>, TLQRT <ratio id>  then <GO>",
    "optional": {"reference-data": ">=1.0 <2", "market-data": ">=1.0 <2", "geography": ">=0.1 <1"}, "optional_kinds": {"reference-data": ["party"], "geography": ["country"]},
    "dep_optional": "`reference-data` (counterparties of flows), `market-data` (the FX rates a site may reconcile the supplied USD amounts against), `geography` (country joins); without them those joins are off and say which data was not found.",
    "customer_source": "The treasury management, cash-management and regulatory-reporting systems (exports as JSONL)",
    "sources_text": "No public source. A site loads its account list, the day's balances and flows, the funding book, the ladder, the HQLA register and the ratios from the regulatory-reporting system, one JSONL file per table and business date.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; `COUNTERPARTY_ID` of a flow joins to the `party` kind of `reference-data`.\n- `*_USD` amounts are in US dollars at the rate the source supplied; a site may reconcile them against `market-data` FX.",
    "as_supplied": "CLOSING_USD, PROJECTED_BALANCE, the ladder's gaps, HAIRCUT_PCT, MARKET_VALUE_USD and the ratios are the supplying systems' own; the module never prices, projects or recomputes them.",
    "safety": ["**Everything is as supplied.** The module does not price, project, forecast or model liquidity; it shows the supplied figures with their inputs.", "**Synthetic data only** is committed."],
    "roles": [("treasury-viewer", ALLK, {}), ("treasury-dealer", ALLK, {})],
    "use_text": "**Reading the day.** `TLQCP <id>` shows an account's opening, closing and projected balance; `TLQCF` the flows with their status (failed flows are what the Home counts); `TLQLD <id>` one ladder bucket with inflows, outflows and gaps as supplied; "
                "`TLQHQ` an HQLA holding with its level and haircut; `TLQRT <id>` an LCR or NSFR with numerator, denominator, the ratio as supplied and its minimum. A ratio is never recomputed; `liq_lcr_pct` is there for a check.",
    "tutorial_goal": "read the cash picture, the ladder and the LCR with its inputs.",
    "scenarios": [
        ("Accounts and positions", "`TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.", "python tools/drishti.py treasury-liquidity tally cash-position --by CURRENCY --sum CLOSING_USD"),
        ("Flows", "`TLQCF <id>` shows a flow with category and status. Failed flows need attention.", "python tools/drishti.py treasury-liquidity tally cash-flow --by STATUS --sum AMOUNT_USD"),
        ("The ladder", "`TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.", "python tools/drishti.py treasury-liquidity tally liquidity-ladder --by BUCKET --sum NET_GAP_USD"),
        ("HQLA and ratios", "`TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.", "python tools/drishti.py treasury-liquidity tally regulatory-ratio --by RATIO_NAME"),
    ],
    "next_text": "Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting.",
    "tally": ("cash-flow", "STATUS", "AMOUNT_USD"),
    "rachana_text": "no function of its own; flows join to accounts: `join cash-flow to liquidity-account on ACCOUNT_ID`.",
    "genui": [("treasury_cash_view", "an account's position and flows", ["liquidity-account", "cash-position", "cash-flow"]), ("treasury_ladder", "the liquidity ladder by bucket as supplied", ["liquidity-ladder"]),
              ("treasury_ratios", "LCR and NSFR with inputs as supplied", ["regulatory-ratio", "hqla-holding"])],
    "calc": [("liq_lcr_pct", "liq_lcr_pct(hqla, net_outflows)", "stock of liquid assets over net outflows, in percent (a check on the supplied ratio)", "liq_lcr_pct(NUMERATOR_USD, DENOMINATOR_USD)"),
             ("liq_gap", "liq_gap(inflows, outflows)", "inflows minus outflows", "liq_gap(INFLOWS_USD, OUTFLOWS_USD)"), ("liq_after_haircut", "liq_after_haircut(value, haircut_pct)", "value after a supplied haircut", "liq_after_haircut(MARKET_VALUE_USD, HAIRCUT_PCT)")],
    "presets": [{"id": "ladder-by-bucket", "title": "Ladder by bucket", "word": "TLQLDP", "source": "bi.treasury_liquidity_ladder", "detail": "Ladder gaps by bucket", "rows": ["BUCKET"], "values": ["Net gap (USD)"]},
                {"id": "flows-by-category", "title": "Flows by category and status", "word": "TLQCFP", "source": "bi.treasury_cash_flow", "detail": "Flows by category and status", "rows": ["CATEGORY"], "columns": ["STATUS"], "values": ["Flow value (USD)"]},
                {"id": "hqla-by-level", "title": "HQLA by level", "word": "TLQHQP", "source": "bi.treasury_hqla_holding", "detail": "HQLA by level and asset class", "rows": ["LEVEL"], "columns": ["ASSET_CLASS"], "values": ["Market value (USD)"]}],
    "models": [
        {"name": "cash-picture", "title": "Cash picture", "description": "Closing balances by currency and account type; flows by category and status.", "tables": [("pos", "treasury_cash_position", "fact"), ("flows", "treasury_cash_flow", "fact")],
         "measures": [("Closing balance (USD)", "sum(pos.CLOSING_USD)", "amount0", "Sum of closing balances in US dollars as supplied."), ("Flow value (USD)", "sum(flows.AMOUNT_USD)", "amount0", "Sum of flow amounts in US dollars."), ("Flows", "count(flows)", None, "How many flows.")]},
        {"name": "ladder-review", "title": "Ladder review", "description": "The liquidity ladder by bucket.", "tables": [("lad", "treasury_liquidity_ladder", "fact")],
         "measures": [("Inflows (USD)", "sum(lad.INFLOWS_USD)", "amount0", "Contractual inflows as supplied."), ("Outflows (USD)", "sum(lad.OUTFLOWS_USD)", "amount0", "Contractual outflows as supplied."), ("Net gap (USD)", "sum(lad.NET_GAP_USD)", "amount0", "Net gap as supplied.")]},
        {"name": "buffer-and-ratios", "title": "Buffer and ratios", "description": "HQLA by level and the regulatory ratios.", "tables": [("hq", "treasury_hqla_holding", "fact"), ("rt", "treasury_regulatory_ratio", "fact")],
         "measures": [("Market value (USD)", "sum(hq.MARKET_VALUE_USD)", "amount0", "HQLA market value as supplied."), ("Average ratio (%)", "avg(rt.RATIO_PCT)", None, "Simple average of the supplied ratios.")]}],
    "glossary": [("LCR", "Liquidity coverage ratio: high-quality liquid assets over net cash outflows over 30 days, as the reporting system supplies it.", ["liquidity coverage ratio"], "TLQRT"),
                 ("NSFR", "Net stable funding ratio: available over required stable funding.", ["net stable funding ratio"], "TLQRT"), ("HQLA", "High-quality liquid assets.", [], "TLQHQ"),
                 ("Ladder", "Cash inflows and outflows by time bucket.", ["liquidity ladder", "maturity ladder"], "TLQLD"), ("Nostro", "An account a bank holds with another bank in a foreign currency.", [], "TLQAC"),
                 ("Haircut", "A reduction applied to an asset's market value for liquidity purposes, as supplied.", [], None), ("Value date", "The date a cash movement takes effect.", [], None)],
    "kinds": K_,
}

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
