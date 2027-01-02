# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The private_markets module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/private_markets/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

K_ = {
    "pm-fund": K("PMKFD", "Private fund", "A private markets fund with its strategy, vintage, general partner and size.", "FUND_ID", "PFD", """
FUND_ID id R Fund id: PFD- and a number
NAME text R Fund name (invented in the sample)
STRATEGY code R BUYOUT, VENTURE, GROWTH, REAL_ESTATE, INFRASTRUCTURE or PRIVATE_CREDIT
VINTAGE_YEAR integer R Year of the first close
CURRENCY code R ISO 4217 currency of the fund
GP_NAME text R The general partner (invented in the sample)
FUND_SIZE_USD amount(USD) R Total commitments to the fund as reported
STATUS code R FUNDRAISING, INVESTING, HARVESTING or CLOSED
""", dated="dated snapshot", enums={"STRATEGY": gen.STRAT, "STATUS": ["FUNDRAISING", "INVESTING", "HARVESTING", "CLOSED"]}, ranges={"VINTAGE_YEAR": (1980, 2100)}, see=["pm-commitment", "pm-portfolio-company", "pm-performance"],
                 bi=["STRATEGY", "VINTAGE_YEAR", "GP_NAME", "STATUS", "FUND_SIZE_USD"], retention=40),
    "pm-commitment": K("PMKCM", "Commitment", "An investor's commitment to a fund, with the unfunded amount as the administrator reported it.", "COMMITMENT_ID", "PCM", """
COMMITMENT_ID id R Commitment id: PCM- and a number
FUND_ID id R The fund
INVESTOR_NAME text R The committing investor (invented in the sample)
COMMITTED_USD amount(USD) R Amount committed
COMMITMENT_DATE date R Date of the commitment
UNFUNDED_USD amount(USD) R Unfunded commitment as reported; never computed here
STATUS code R ACTIVE or TERMINATED
""", dated="dated snapshot", links={"FUND_ID": "pm-fund"}, enums={"STATUS": ["ACTIVE", "TERMINATED"]}, ranges={"COMMITTED_USD": (0, None), "UNFUNDED_USD": (0, None)}, name="INVESTOR_NAME",
                      see=["pm-capital-call", "pm-distribution", "pm-nav-report"], bi=["FUND_ID", "INVESTOR_NAME", "STATUS", "COMMITTED_USD", "UNFUNDED_USD"], retention=40),
    "pm-capital-call": K("PMKCC", "Capital call", "A notice that calls part of a commitment, with its due date, purpose and funding status.", "CALL_ID", "PCC", """
CALL_ID id R Call id: PCC- and a number
COMMITMENT_ID id R The commitment
NOTICE_DATE date R Date of the notice
DUE_DATE date R Date the money is due
CALL_AMOUNT_USD amount(USD) R Amount called
PURPOSE code R INVESTMENT, FEES or EXPENSES
STATUS code R NOTIFIED, FUNDED or OVERDUE
""", links={"COMMITMENT_ID": "pm-commitment"}, enums={"PURPOSE": ["INVESTMENT", "FEES", "EXPENSES"], "STATUS": ["NOTIFIED", "FUNDED", "OVERDUE"]}, ranges={"CALL_AMOUNT_USD": (0, None)}, name="PURPOSE",
                       rules=[{"type": "order", "a": "NOTICE_DATE", "b": "DUE_DATE", "text": "a call is due after its notice"}], see=["pm-commitment"], bi=["PURPOSE", "STATUS", "CALL_AMOUNT_USD"]),
    "pm-distribution": K("PMKDS", "Distribution", "A distribution paid to an investor from a commitment, with its type.", "DISTRIBUTION_ID", "PDS", """
DISTRIBUTION_ID id R Distribution id: PDS- and a number
COMMITMENT_ID id R The commitment
PAYMENT_DATE date R Date paid
AMOUNT_USD amount(USD) R Amount paid
DISTRIBUTION_TYPE code R RETURN_OF_CAPITAL, GAIN, INCOME or RECALLABLE
""", links={"COMMITMENT_ID": "pm-commitment"}, enums={"DISTRIBUTION_TYPE": ["RETURN_OF_CAPITAL", "GAIN", "INCOME", "RECALLABLE"]}, ranges={"AMOUNT_USD": (0, None)}, name="DISTRIBUTION_TYPE",
                           see=["pm-commitment"], bi=["DISTRIBUTION_TYPE", "AMOUNT_USD"]),
    "pm-nav-report": K("PMKNV", "Reported NAV", "The net asset value of a commitment as the general partner reported it for a quarter-end, with how old it is when received.", "NAV_REPORT_ID", "PNV", """
NAV_REPORT_ID id R Report id: PNV-, the commitment number and the receipt date
COMMITMENT_ID id R The commitment
REPORT_DATE date R The quarter-end the NAV is for
RECEIVED_ON date R Date the report arrived
REPORTED_NAV_USD amount(USD) R NAV as reported by the general partner; never valued here
REPORT_STATUS code R PRELIMINARY or FINAL
STALE_DAYS integer R Days between the quarter-end and receipt
""", links={"COMMITMENT_ID": "pm-commitment"}, enums={"REPORT_STATUS": ["PRELIMINARY", "FINAL"]}, ranges={"REPORTED_NAV_USD": (0, None), "STALE_DAYS": (0, None)}, name="REPORT_STATUS",
                         rules=[{"type": "order", "a": "REPORT_DATE", "b": "RECEIVED_ON", "text": "a report is received after its quarter-end"}], see=["pm-commitment", "pm-performance"], bi=["REPORT_STATUS", "REPORTED_NAV_USD", "STALE_DAYS"]),
    "pm-portfolio-company": K("PMKPC", "Portfolio company", "A company a fund invested in, with the cost and the fair value the general partner reported.", "COMPANY_ID", "PPC", """
COMPANY_ID id R Company id: PPC- and a number
FUND_ID id R The fund that holds it
NAME text R Company name (invented in the sample)
SECTOR code R Sector
COUNTRY_ISO2 code R Country (joins to geography)
INVESTMENT_DATE date R Date of the first investment
INVESTED_USD amount(USD) R Cost invested
FAIR_VALUE_USD amount(USD) R Fair value as reported by the general partner; never valued here
STATUS code R HELD, PARTIALLY_REALISED, REALISED or WRITTEN_OFF
""", dated="dated snapshot", links={"FUND_ID": "pm-fund"}, enums={"SECTOR": gen.SECT, "STATUS": ["HELD", "PARTIALLY_REALISED", "REALISED", "WRITTEN_OFF"]}, ranges={"INVESTED_USD": (0, None), "FAIR_VALUE_USD": (0, None)},
                               see=["pm-fund"], bi=["SECTOR", "COUNTRY_ISO2", "STATUS", "INVESTED_USD", "FAIR_VALUE_USD"], retention=40),
    "pm-performance": K("PMKPF", "Fund performance", "A fund's multiples and net IRR as the general partner or administrator reported them for a quarter-end.", "PERFORMANCE_ID", "PMP", """
PERFORMANCE_ID id R Performance id: PMP- and a number
FUND_ID id R The fund
AS_OF_DATE date R The quarter-end
TVPI amount R Total value to paid-in as reported
DPI amount R Distributions to paid-in as reported
RVPI amount R Residual value to paid-in as reported
NET_IRR_PCT amount R Net internal rate of return in percent as reported; never computed here
SOURCE text R Who reported it
""", links={"FUND_ID": "pm-fund"}, ranges={"TVPI": (0, None), "DPI": (0, None), "RVPI": (0, None)}, name="SOURCE", see=["pm-fund", "pm-nav-report"], bi=["FUND_ID", "TVPI", "DPI", "RVPI", "NET_IRR_PCT"]),
}

S = {
    "version": "0.1.5", "changes": [("0.1.5", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.4", 'The fund performance sample is dated on business days, so it opens as of the business day.'), ("0.1.3", 'Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "private_markets", "domain": "pmarkets", "code": "PMK", "title": "Private markets", "menu": "pmarkets", "icon": "building",     "about": "Funds, commitments, capital calls, distributions and reported NAV and fair values of private markets investments, as supplied",
    "intro": "Private funds and the commitments to them, capital calls and distributions, the NAVs and fair values general partners report, and fund multiples. "
             "**The module does not value anything.** Reported NAV, fair value, TVPI, DPI, RVPI and IRR are as the general partner or administrator reported them; the module shows, explains and routes.",
    "what": "A set of seven kinds with a lens, a Home and BI models. A reader moves from a fund to the commitments to it, from a commitment to its calls, distributions and reported NAVs (with how stale each is), and from a fund to its portfolio companies and reported multiples. "
            "`pm_unfunded` and `pm_dpi` (calc) reproduce a simple ratio for a check against the reported figure.",
    "lens_title": "Drishti Private markets", "lens_about": "Private funds, commitments, calls, distributions and reported NAVs as the general partners and administrators report them. Nothing is valued here",
    "home_about": "Calls due or overdue, unfunded commitments, reported NAVs by age: freshness by table and what needs you",
    "placeholder": "PMKFD <fund id>, PMKCM <commitment id>, PMKCC <call id>  then <GO>",
    "optional": {"geography": ">=0.1 <1", "reference_data": ">=1.0 <2", "market_data": ">=1.0 <2"}, "pack_fields": ["FUND_ID"],   # another module uses the name for its own kind: this pack's links only
    "optional_kinds": {"geography": ["country"]},
    "dep_optional": "`geography` (country joins), `reference_data` (general partners and investors as parties), `market_data` (FX); without them those joins are off and say which data was not found.",
    "customer_source": "The administrator's and general partners' reports, the investor's commitment ledger (exports as JSONL)",
    "sources_text": "No public source. A site loads its commitment ledger, capital-call and distribution notices, general partners' quarterly NAV and performance reports and portfolio-company schedules, one JSONL file per table and business date.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; a general partner or investor can be joined to a `reference_data` party by a supplied key.",
    "as_supplied": "REPORTED_NAV_USD, FAIR_VALUE_USD, UNFUNDED_USD, TVPI, DPI, RVPI and NET_IRR_PCT are reported by the general partner or administrator; the module never values, marks or computes them. A report that has not arrived is shown as missing, with its age.",
    "safety": ["**Everything is as reported.** The module does not value, mark or compute NAV, multiples or IRR.", "**Stale means stale:** a NAV shows how many days after the quarter-end it arrived.", "**Synthetic data only** is committed."],
    "roles": [("pm-viewer", list(K_), {}), ("pm-analyst", list(K_), {})],
    "use_text": "**From fund to commitment.** `PMKFD <id>` shows a fund; `PMKCM <id>` a commitment with its unfunded amount as reported; `PMKCC <id>` a call with its due date and status; `PMKDS <id>` a distribution; "
                "`PMKNV <id>` a reported NAV and how old it is; `PMKPC <id>` a portfolio company with cost and reported fair value; `PMKPF <id>` the reported multiples.",
    "tutorial_goal": "follow a commitment to its calls, distributions and reported NAV.",
    "scenarios": [
        ("Funds and commitments", "`PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.", "python tools/drishti.py private_markets tally pm-fund --by STRATEGY\npython tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD"),
        ("Calls and distributions", "`PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.", "python tools/drishti.py private_markets tally pm-capital-call --by STATUS --sum CALL_AMOUNT_USD"),
        ("Reported NAV and staleness", "`PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.", "python tools/drishti.py private_markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD"),
        ("Portfolio companies and multiples", "`PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.", "python tools/drishti.py private_markets tally pm-portfolio-company --by SECTOR --sum FAIR_VALUE_USD"),
    ],
    "next_text": "Bind your administrator's ledger and the general partners' reports; join general partners to `reference_data` parties.",
    "tally": ("pm-commitment", "STATUS", "UNFUNDED_USD"),
    "rachana_text": "its functions are the calc functions above; calls join to commitments: `join pm-capital-call to pm-commitment on COMMITMENT_ID`.",
    "genui": [("pm_commitment_view", "a commitment with its calls, distributions and reported NAVs", ["pm-commitment", "pm-capital-call", "pm-distribution", "pm-nav-report"]), ("pm_fund_view", "a fund with its companies and reported multiples", ["pm-fund", "pm-portfolio-company", "pm-performance"]),
              ("pm_calls_due", "capital calls due or overdue", ["pm-capital-call"])],
    "presets": [{"id": "calls-by-status", "title": "Calls by purpose and status", "word": "PMKCCP", "source": "bi.pmarkets_pm_capital_call", "detail": "Called amount by purpose and status", "rows": ["PURPOSE"], "columns": ["STATUS"], "values": ["Called (USD)"]},
                {"id": "companies-by-sector", "title": "Companies by sector and status", "word": "PMKPCP", "source": "bi.pmarkets_pm_portfolio_company", "detail": "Reported fair value by sector and status", "rows": ["SECTOR"], "columns": ["STATUS"], "values": ["Fair value (USD)"]},
                {"id": "navs-by-status", "title": "Reported NAVs by status", "word": "PMKNVP", "source": "bi.pmarkets_pm_nav_report", "detail": "Reported NAV by status", "rows": ["REPORT_STATUS"], "values": ["Reported NAV (USD)"]}],
    "models": [
        {"name": "commitment-review", "title": "Commitment review", "description": "Commitments and unfunded amounts by fund and status.", "tables": [("com", "pmarkets_pm_commitment", "fact")],
         "measures": [("Committed (USD)", "sum(com.COMMITTED_USD)", "amount0", "Total committed."), ("Unfunded (USD)", "sum(com.UNFUNDED_USD)", "amount0", "Unfunded as reported."), ("Commitments", "count(com)", None, "How many commitments.")]},
        {"name": "cash-activity", "title": "Calls and distributions", "description": "Capital calls and distributions.", "tables": [("calls", "pmarkets_pm_capital_call", "fact"), ("dist", "pmarkets_pm_distribution", "fact")],
         "measures": [("Called (USD)", "sum(calls.CALL_AMOUNT_USD)", "amount0", "Total called."), ("Distributed (USD)", "sum(dist.AMOUNT_USD)", "amount0", "Total distributed.")]},
        {"name": "reported-value", "title": "Reported value", "description": "Reported NAVs, fair values and multiples.", "tables": [("nav", "pmarkets_pm_nav_report", "fact"), ("co", "pmarkets_pm_portfolio_company", "fact"), ("perf", "pmarkets_pm_performance", "fact")],
         "measures": [("Reported NAV (USD)", "sum(nav.REPORTED_NAV_USD)", "amount0", "Reported NAV."), ("Fair value (USD)", "sum(co.FAIR_VALUE_USD)", "amount0", "Reported fair value."), ("Average TVPI", "avg(perf.TVPI)", None, "Simple average of the reported TVPI.")]}],
    "glossary": [("Commitment", "An investor's promise to put capital into a fund when called.", [], "PMKCM"), ("Capital call", "A notice requiring part of a commitment to be paid in.", ["drawdown"], "PMKCC"), ("Unfunded", "The part of a commitment not yet called.", [], None),
                 ("TVPI", "Total value to paid-in: distributions plus remaining value over paid-in capital, as reported.", [], "PMKPF"), ("DPI", "Distributions to paid-in, as reported.", [], "PMKPF"), ("RVPI", "Residual value to paid-in, as reported.", [], "PMKPF"),
                 ("GP", "General partner: the manager of a private fund.", ["general partner"], None), ("NAV", "Net asset value as the general partner reports it.", [], "PMKNV")],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `private_markets`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add private_markets-<version>.dmod --reason "add private_markets"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: private_markets
landing: "home:private_markets"
requires:
  optional:
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
    market_data: ">=1.0 <2"
provides:
  kinds:
    private_markets:
      - pm-fund
      - pm-commitment
      - pm-capital-call
      - pm-distribution
      - pm-nav-report
      - pm-portfolio-company
      - pm-performance
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `private_markets` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
python tools/drishti.py private_markets verify
python tools/drishti.py private_markets build --lake <lake folder>
```

Printed:

```
pm-fund: 16 rows checked
pm-commitment: 32 rows checked
pm-capital-call: 37 rows checked
pm-distribution: 10 rows checked
pm-nav-report: 16 rows checked
pm-portfolio-company: 80 rows checked
pm-performance: 8 rows checked
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.pmarkets]
root = <lake folder>
```

`verify` prints the rows per kind (16 pm-fund, 32 pm-commitment, 37 pm-capital-call, 10 pm-distribution, 16 pm-nav-report, 80 pm-portfolio-company, 8 pm-performance). `build` writes Delta tables `pmarkets.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Funds and commitments',
     "parts": [
         ('ui', """`PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.

The `pm-fund` record page (example `PMKFD PFD-0001`) shows: Name, Strategy, Vintage year, Currency, Gp name. The `pm-commitment` record page (example `PMKCM PCM-00001`) shows: Investor name, Committed usd, Commitment date, Unfunded usd, Status."""),
         ('cli', """```
python tools/drishti.py private_markets tally pm-fund --by STRATEGY
python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
```

Printed:

```
$ python tools/drishti.py private_markets tally pm-fund --by STRATEGY
BUYOUT                             4
VENTURE                            4
GROWTH                             2
REAL_ESTATE                        2
INFRASTRUCTURE                     2
PRIVATE_CREDIT                     2

$ python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
ACTIVE                            32   1,152,447,112.22
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-fund
mnemonic: PMKFD
key: [FUND_ID]
id-pattern: [^PFD-]
dated-by: business_date
fields:
  - {name: FUND_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: STRATEGY, type: text, presence: required, enum: [BUYOUT, VENTURE, GROWTH, REAL_ESTATE, INFRASTRUCTURE, PRIVATE_CREDIT]}
  - {name: VINTAGE_YEAR, type: integer, presence: required}
---
kind: pm-commitment
mnemonic: PMKCM
key: [COMMITMENT_ID]
id-pattern: [^PCM-]
dated-by: business_date
fields:
  - {name: COMMITMENT_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: INVESTOR_NAME, type: text, presence: required}
  - {name: COMMITTED_USD, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Calls and distributions',
     "parts": [
         ('ui', """`PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.

The `pm-capital-call` record page (example `PMKCC PCC-00009`) shows: Notice date, Due date, Call amount usd, Purpose, Status. The `pm-distribution` record page (example `PMKDS PDS-00004`) shows: Payment date, Amount usd, Distribution type."""),
         ('cli', """```
python tools/drishti.py private_markets tally pm-capital-call --by STATUS --sum CALL_AMOUNT_USD
```

Printed:

```
NOTIFIED                          21      90,427,248.92
FUNDED                            12      66,629,481.51
OVERDUE                            4      24,703,511.66
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-capital-call
mnemonic: PMKCC
key: [CALL_ID]
id-pattern: [^PCC-]
dated-by: business_date
fields:
  - {name: CALL_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: NOTICE_DATE, type: date, presence: required}
  - {name: DUE_DATE, type: date, presence: required}
---
kind: pm-distribution
mnemonic: PMKDS
key: [DISTRIBUTION_ID]
id-pattern: [^PDS-]
dated-by: business_date
fields:
  - {name: DISTRIBUTION_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: PAYMENT_DATE, type: date, presence: required}
  - {name: AMOUNT_USD, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Reported NAV and staleness',
     "parts": [
         ('ui', """`PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.

The `pm-nav-report` record page (example `PMKNV PNV-00009-20261124`) shows: Report date, Received on, Reported nav usd, Report status, Stale days."""),
         ('cli', """```
python tools/drishti.py private_markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD
```

Printed:

```
FINAL                             10     514,199,519.46
PRELIMINARY                        6     554,650,211.40
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: pm-nav-report
mnemonic: PMKNV
key: [NAV_REPORT_ID]
id-pattern: [^PNV-]
dated-by: business_date
fields:
  - {name: NAV_REPORT_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: REPORT_DATE, type: date, presence: required}
  - {name: RECEIVED_ON, type: date, presence: required}
```"""),
     ]},
    {"title": 'Portfolio companies and multiples',
     "parts": [
         ('ui', """`PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.

The `pm-portfolio-company` record page (example `PMKPC PPC-00001`) shows: Name, Sector, Country iso2, Investment date, Invested usd. The `pm-performance` record page (example `PMKPF PMP-0001`) shows: As of date, Tvpi, Dpi, Rvpi, Net irr pct."""),
         ('cli', """```
python tools/drishti.py private_markets tally pm-portfolio-company --by SECTOR --sum FAIR_VALUE_USD
```

Printed:

```
LOGISTICS                         20     867,151,252.64
HEALTHCARE                        16   1,196,895,236.18
ENERGY_TRANSITION                 14     844,758,528.98
SOFTWARE                          10     498,977,156.82
CONSUMER                           8     546,794,632.88
REAL_ASSETS                        6     483,153,648.48
INDUSTRIALS                        6     636,025,802.52
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-portfolio-company
mnemonic: PMKPC
key: [COMPANY_ID]
id-pattern: [^PPC-]
dated-by: business_date
fields:
  - {name: COMPANY_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: NAME, type: text, presence: required}
  - {name: SECTOR, type: text, presence: required, enum: [SOFTWARE, HEALTHCARE, INDUSTRIALS, CONSUMER, ENERGY_TRANSITION, LOGISTICS, REAL_ASSETS]}
---
kind: pm-performance
mnemonic: PMKPF
key: [PERFORMANCE_ID]
id-pattern: [^PMP-]
dated-by: business_date
fields:
  - {name: PERFORMANCE_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: TVPI, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `PMKCCP` (called amount by purpose and status); `PMKPCP` (reported fair value by sector and status); `PMKNVP` (reported nav by status). The BI models are "Commitment review", "Calls and distributions", "Reported value" (`tables/pmarkets/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py private_markets tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  calls-by-status:
    title: Calls by purpose and status
    word: PMKCCP
    source: bi.pmarkets_pm_capital_call
    views:
    - id: calls-by-status-default
      rows: [PURPOSE]
      columns: [STATUS]
      values:
      - {measure: Called (USD), as: Called (USD)}
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/private_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind your administrator's ledger and the general partners' reports; join general partners to `reference_data` parties."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
