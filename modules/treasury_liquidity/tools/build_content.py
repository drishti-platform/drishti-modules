# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The treasury_liquidity module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/treasury_liquidity/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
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
COUNTERPARTY_ID text O The counterparty (an id of reference_data)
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
    "version": "0.1.4", "changes": [("0.1.4", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.3", 'Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "treasury_liquidity", "domain": "treasury", "code": "TLQ", "title": "Treasury and liquidity", "menu": "treasury", "icon": "cash-stack",     "about": "Cash positions, flows, funding, the liquidity ladder, HQLA and LCR/NSFR inputs as supplied",
    "intro": "Cash positions and flows by account, funding instruments, the liquidity ladder, the buffer of high-quality liquid assets and the LCR and NSFR inputs of a treasury. "
             "**The module does not model liquidity.** Balances, gaps, haircuts and ratios are as the treasury and regulatory-reporting systems supplied them; the module shows, explains and routes.",
    "what": "A set of seven kinds with a lens, a Home and BI models. Accounts, positions and flows give the cash picture by value date; funding instruments and the ladder give the maturity profile; "
            "HQLA holdings and the regulatory ratios give the buffer and the supplied LCR and NSFR with their inputs, so a reader can see numerator and denominator beside the ratio. "
            "`liq_lcr_pct` and `liq_gap` (calc) reproduce a ratio or a gap as plain arithmetic for a check.",
    "lens_title": "Drishti Treasury", "lens_about": "Cash, funding, the liquidity ladder, the HQLA buffer and the LCR and NSFR as the treasury systems supply them. Nothing is modelled here",
    "home_about": "Cash by currency, the ladder by bucket, ratios against their minimum, failed flows: freshness by table and what needs you",
    "placeholder": "TLQAC <account id>, TLQCP <position id>, TLQRT <ratio id>  then <GO>",
    "optional": {"reference_data": ">=1.0 <2", "market_data": ">=1.0 <2", "geography": ">=0.1 <1"}, "pack_fields": ["ACCOUNT_ID"],   # another module uses the name for its own kind: this pack's links only
    "optional_kinds": {"reference_data": ["party"], "geography": ["country"]},
    "dep_optional": "`reference_data` (counterparties of flows), `market_data` (the FX rates a site may reconcile the supplied USD amounts against), `geography` (country joins); without them those joins are off and say which data was not found.",
    "customer_source": "The treasury management, cash-management and regulatory-reporting systems (exports as JSONL)",
    "sources_text": "No public source. A site loads its account list, the day's balances and flows, the funding book, the ladder, the HQLA register and the ratios from the regulatory-reporting system, one JSONL file per table and business date.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; `COUNTERPARTY_ID` of a flow joins to the `party` kind of `reference_data`.\n- `*_USD` amounts are in US dollars at the rate the source supplied; a site may reconcile them against `market_data` FX.",
    "as_supplied": "CLOSING_USD, PROJECTED_BALANCE, the ladder's gaps, HAIRCUT_PCT, MARKET_VALUE_USD and the ratios are the supplying systems' own; the module never prices, projects or recomputes them.",
    "safety": ["**Everything is as supplied.** The module does not price, project, forecast or model liquidity; it shows the supplied figures with their inputs.", "**Synthetic data only** is committed."],
    "roles": [("treasury-viewer", ALLK, {}), ("treasury-dealer", ALLK, {})],
    "use_text": "**Reading the day.** `TLQCP <id>` shows an account's opening, closing and projected balance; `TLQCF` the flows with their status (failed flows are what the Home counts); `TLQLD <id>` one ladder bucket with inflows, outflows and gaps as supplied; "
                "`TLQHQ` an HQLA holding with its level and haircut; `TLQRT <id>` an LCR or NSFR with numerator, denominator, the ratio as supplied and its minimum. A ratio is never recomputed; `liq_lcr_pct` is there for a check.",
    "tutorial_goal": "read the cash picture, the ladder and the LCR with its inputs.",
    "scenarios": [
        ("Accounts and positions", "`TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.", "python tools/drishti.py treasury_liquidity tally cash-position --by CURRENCY --sum CLOSING_USD"),
        ("Flows", "`TLQCF <id>` shows a flow with category and status. Failed flows need attention.", "python tools/drishti.py treasury_liquidity tally cash-flow --by STATUS --sum AMOUNT_USD"),
        ("The ladder", "`TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.", "python tools/drishti.py treasury_liquidity tally liquidity-ladder --by BUCKET --sum NET_GAP_USD"),
        ("HQLA and ratios", "`TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.", "python tools/drishti.py treasury_liquidity tally regulatory-ratio --by RATIO_NAME"),
    ],
    "next_text": "Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting.",
    "tally": ("cash-flow", "STATUS", "AMOUNT_USD"),
    "rachana_text": "its functions are the calc functions above; flows join to accounts: `join cash-flow to liquidity-account on ACCOUNT_ID`.",
    "genui": [("treasury_cash_view", "an account's position and flows", ["liquidity-account", "cash-position", "cash-flow"]), ("treasury_ladder", "the liquidity ladder by bucket as supplied", ["liquidity-ladder"]),
              ("treasury_ratios", "LCR and NSFR with inputs as supplied", ["regulatory-ratio", "hqla-holding"])],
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

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `treasury_liquidity`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add treasury_liquidity-<version>.dmod --reason "add treasury_liquidity"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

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
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `treasury_liquidity` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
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
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.treasury]
root = <lake folder>
```

`verify` prints the rows per kind (20 liquidity-account, 100 cash-position, 187 cash-flow, 28 funding-instrument, 70 liquidity-ladder, 24 hqla-holding, 20 regulatory-ratio). `build` writes Delta tables `treasury.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Accounts and positions',
     "parts": [
         ('ui', """`TLQAC TAC-0001` shows an account; `TLQCP <id>` its balances for a date. The projected balance is the treasury system's, shown as supplied.

The `liquidity-account` record page (example `TLQAC TAC-0001`) shows: Name, Legal entity, Currency, Account type, Bank name. The `cash-position` record page (example `TLQCP TCP-0001-20261123`) shows: Value date, Currency, Opening balance, Closing balance, Projected balance."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Flows',
     "parts": [
         ('ui', """`TLQCF <id>` shows a flow with category and status. Failed flows need attention.

The `cash-flow` record page (example `TLQCF TCF-20261123-00001`) shows: Value date, Direction, Category, Amount, Currency."""),
         ('cli', """```
python tools/drishti.py treasury_liquidity tally cash-flow --by STATUS --sum AMOUNT_USD
```

Printed:

```
SETTLED                          124     994,628,923.00
CONFIRMED                         29     118,394,597.00
EXPECTED                          21     155,512,338.00
FAILED                            13     100,992,373.00
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'The ladder',
     "parts": [
         ('ui', """`TLQLD <id>` shows a bucket: inflows, outflows, the net gap and the cumulative gap as supplied. Use the pivot preset `TLQLDP` to see all buckets.

The `liquidity-ladder` record page (example `TLQLD TLD-20261123-OVERNIGHT`) shows: As of date, Bucket, Currency, Inflows usd, Outflows usd."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'HQLA and ratios',
     "parts": [
         ('ui', """`TLQHQ <id>` shows a holding with its level and haircut; `TLQRT <id>` shows the LCR or NSFR with its inputs beside the supplied ratio and the minimum.

The `hqla-holding` record page (example `TLQHQ THQ-0001`) shows: Asset class, Level, Currency, Market value usd, Haircut pct. The `regulatory-ratio` record page (example `TLQRT TRT-LCR-20261123`) shows: As of date, Ratio name, Numerator usd, Denominator usd, Ratio pct."""),
         ('cli', """```
python tools/drishti.py treasury_liquidity tally regulatory-ratio --by RATIO_NAME
```

Printed:

```
LCR                               10
NSFR                              10
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `TLQLDP` (ladder gaps by bucket); `TLQCFP` (flows by category and status); `TLQHQP` (hqla by level and asset class). The BI models are "Cash picture", "Ladder review", "Buffer and ratios" (`tables/treasury/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py treasury_liquidity tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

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
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/treasury_liquidity/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind your treasury system's daily balances and flows; load the HQLA register and the ratio feed from regulatory reporting."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
