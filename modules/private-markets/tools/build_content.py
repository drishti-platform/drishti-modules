# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The private-markets module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/private-markets/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_private_markets_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

K_ = {
    "pm-fund": K("PMKFD", "Private fund", "A private-markets fund with its strategy, vintage, general partner and size.", "FUND_ID", "PFD", """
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
    "id": "private-markets", "domain": "pmarkets", "code": "PMK", "title": "Private markets", "menu": "pmarkets", "icon": "building", "home": "pmarkets",
    "about": "Funds, commitments, capital calls, distributions and reported NAV and fair values of private-markets investments, as supplied",
    "intro": "Private funds and the commitments to them, capital calls and distributions, the NAVs and fair values general partners report, and fund multiples. "
             "**The module does not value anything.** Reported NAV, fair value, TVPI, DPI, RVPI and IRR are as the general partner or administrator reported them; the module shows, explains and routes.",
    "what": "A set of seven kinds with a lens, a Home and BI models. A reader moves from a fund to the commitments to it, from a commitment to its calls, distributions and reported NAVs (with how stale each is), and from a fund to its portfolio companies and reported multiples. "
            "`pm_unfunded` and `pm_dpi` (calc) reproduce a simple ratio for a check against the reported figure.",
    "lens_title": "Drishti Private markets", "lens_about": "Private funds, commitments, calls, distributions and reported NAVs as the general partners and administrators report them. Nothing is valued here",
    "home_about": "Calls due or overdue, unfunded commitments, reported NAVs by age: freshness by table and what needs you",
    "placeholder": "PMKFD <fund id>, PMKCM <commitment id>, PMKCC <call id>  then <GO>",
    "optional": {"geography": ">=0.1 <1", "reference-data": ">=1.0 <2", "market-data": ">=1.0 <2"}, "optional_kinds": {"geography": ["country"]},
    "dep_optional": "`geography` (country joins), `reference-data` (general partners and investors as parties), `market-data` (FX); without them those joins are off and say which data was not found.",
    "customer_source": "The administrator's and general partners' reports, the investor's commitment ledger (exports as JSONL)",
    "sources_text": "No public source. A site loads its commitment ledger, capital-call and distribution notices, general partners' quarterly NAV and performance reports and portfolio-company schedules, one JSONL file per table and business date.",
    "joins": "- `COUNTRY_ISO2` joins to `geography.country`; a general partner or investor can be joined to a `reference-data` party by a supplied key.",
    "as_supplied": "REPORTED_NAV_USD, FAIR_VALUE_USD, UNFUNDED_USD, TVPI, DPI, RVPI and NET_IRR_PCT are reported by the general partner or administrator; the module never values, marks or computes them. A report that has not arrived is shown as missing, with its age.",
    "safety": ["**Everything is as reported.** The module does not value, mark or compute NAV, multiples or IRR.", "**Stale means stale:** a NAV shows how many days after the quarter-end it arrived.", "**Synthetic data only** is committed."],
    "roles": [("pm-viewer", list(K_), {}), ("pm-analyst", list(K_), {})],
    "use_text": "**From fund to commitment.** `PMKFD <id>` shows a fund; `PMKCM <id>` a commitment with its unfunded amount as reported; `PMKCC <id>` a call with its due date and status; `PMKDS <id>` a distribution; "
                "`PMKNV <id>` a reported NAV and how old it is; `PMKPC <id>` a portfolio company with cost and reported fair value; `PMKPF <id>` the reported multiples.",
    "tutorial_goal": "follow a commitment to its calls, distributions and reported NAV.",
    "scenarios": [
        ("Funds and commitments", "`PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.", "python tools/drishti.py private-markets tally pm-fund --by STRATEGY\npython tools/drishti.py private-markets tally pm-commitment --by STATUS --sum UNFUNDED_USD"),
        ("Calls and distributions", "`PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.", "python tools/drishti.py private-markets tally pm-capital-call --by STATUS --sum CALL_AMOUNT_USD"),
        ("Reported NAV and staleness", "`PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.", "python tools/drishti.py private-markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD"),
        ("Portfolio companies and multiples", "`PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.", "python tools/drishti.py private-markets tally pm-portfolio-company --by SECTOR --sum FAIR_VALUE_USD"),
    ],
    "next_text": "Bind your administrator's ledger and the general partners' reports; join general partners to `reference-data` parties.",
    "tally": ("pm-commitment", "STATUS", "UNFUNDED_USD"),
    "rachana_text": "no function of its own; calls join to commitments: `join pm-capital-call to pm-commitment on COMMITMENT_ID`.",
    "genui": [("pm_commitment_view", "a commitment with its calls, distributions and reported NAVs", ["pm-commitment", "pm-capital-call", "pm-distribution", "pm-nav-report"]), ("pm_fund_view", "a fund with its companies and reported multiples", ["pm-fund", "pm-portfolio-company", "pm-performance"]),
              ("pm_calls_due", "capital calls due or overdue", ["pm-capital-call"])],
    "calc": [("pm_unfunded", "pm_unfunded(committed, called)", "committed minus called (a check on the reported unfunded amount)", "pm_unfunded(COMMITTED_USD, CALLED_USD)"), ("pm_dpi", "pm_dpi(distributions, paid_in)", "distributions over paid-in capital", "pm_dpi(DISTRIBUTED_USD, PAID_IN_USD)"),
             ("pm_days_stale", "pm_days_stale(report_date, received_on)", "days between the quarter-end and receipt", "pm_days_stale(REPORT_DATE, RECEIVED_ON)")],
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

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
