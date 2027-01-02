# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The aml module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/aml/tools/build_content.py [--regen]`` after changing it: it writes the documents, the sample data (when absent) and every generated file."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

REG = ["NA", "EMEA", "APAC", "LATAM"]
K_ = {
    "aml-customer": K("AMLCU", "AML customer", "A customer under monitoring with the risk rating the bank's own process supplied.", "CUSTOMER_ID", "ACU", """
CUSTOMER_ID id R Customer id: ACU- and a number
NAME text R:redact Customer name (fictitious in the sample)
CUSTOMER_TYPE code R PERSON or ENTITY
COUNTRY_ISO2 code R Country of residence or registration (ISO 3166-1 alpha-2; joins to geography)
REGION code R The bank's region of the customer (the row-rule field)
SEGMENT code R Business segment
ONBOARDED_ON date R Date the relationship started
RISK_RATING code R Customer risk rating as supplied by the bank's rating process; never recomputed here
RATING_DATE date R Date of that rating
PEP_FLAG flag R Politically exposed person, as supplied
PARTY_REF id O Link to the reference_data party (optional module)
DATE_OF_BIRTH date O:band Date of birth of a person (shown as a band)
""", dated="dated snapshot", freq="daily", audit=True, enums={"CUSTOMER_TYPE": ["PERSON", "ENTITY"], "REGION": REG, "SEGMENT": ["RETAIL", "SME", "CORPORATE", "PRIVATE"],
                                                                   "RISK_RATING": ["LOW", "MEDIUM", "HIGH"]}, see=["aml-account", "aml-alert"], bi=["COUNTRY_ISO2", "REGION", "SEGMENT", "RISK_RATING", "CUSTOMER_TYPE"], retention=40),
    "aml-account": K("AMLAC", "AML account", "An account of a customer, with its type, currency and status.", "ACCOUNT_ID", "AAC", """
ACCOUNT_ID id R Account id: AAC- and a number
CUSTOMER_ID id R Owner
ACCOUNT_TYPE code R CURRENT, SAVINGS, CARD, LOAN or TRADE
CURRENCY code R ISO 4217 currency of the account
OPENED_ON date R Opening date
STATUS code R ACTIVE, DORMANT or CLOSED
BRANCH_COUNTRY code R Country of the booking branch
ACCOUNT_NUMBER text R:last4 Account number (only the last four digits are shown)
""", dated="dated snapshot", audit=True, links={"CUSTOMER_ID": "aml-customer"},
                    enums={"ACCOUNT_TYPE": ["CURRENT", "SAVINGS", "CARD", "LOAN", "TRADE"], "STATUS": ["ACTIVE", "DORMANT", "CLOSED"]}, see=["aml-customer", "aml-transaction"], retention=40),
    "aml-transaction": K("AMLTX", "AML transaction", "One monetary transaction of an account, as the core system booked it.", "TXN_ID", "ATX", """
TXN_ID id R Transaction id: ATX-, the date and a number
ACCOUNT_ID id R Account
TXN_TS timestamp R When the transaction was booked (UTC)
TXN_TYPE code R CASH_IN, CASH_OUT, WIRE_IN, WIRE_OUT, CARD or TRANSFER
DIRECTION code R IN or OUT of the account
AMOUNT amount(account-currency) R Amount in the account currency
CURRENCY code R ISO 4217 currency of the amount
AMOUNT_USD amount(USD) R Amount in US dollars at the rate the source supplied
COUNTERPARTY_NAME text O:redact Name of the other party (fictitious in the sample)
COUNTERPARTY_COUNTRY code O Country of the other party for a wire
CHANNEL code R BRANCH, ONLINE, ATM, WIRE or CARD
""", audit=True, links={"ACCOUNT_ID": "aml-account"}, enums={"TXN_TYPE": ["CASH_IN", "CASH_OUT", "WIRE_IN", "WIRE_OUT", "CARD", "TRANSFER"], "DIRECTION": ["IN", "OUT"],
                                                             "CHANNEL": ["BRANCH", "ONLINE", "ATM", "WIRE", "CARD"]}, ranges={"AMOUNT": (0, None), "AMOUNT_USD": (0, None)},
                      name="TXN_TYPE", see=["aml-account", "aml-alert"], bi=["TXN_TYPE", "CHANNEL", "DIRECTION", "COUNTERPARTY_COUNTRY", "AMOUNT_USD"]),
    "aml-alert": K("AMLAL", "AML alert", "An alert raised by the monitoring engine, with its score as the engine supplied it and its state in the review.", "ALERT_ID", "AAL", """
ALERT_ID id R Alert id: AAL- and a number
CUSTOMER_ID id R Customer the alert is about
ACCOUNT_ID id O Account the alert is about
REGION code R Region of the customer (the row-rule field)
SCENARIO code R The monitoring scenario that fired, as the engine names it
SCORE amount R Score as supplied by the monitoring engine; never computed or adjusted here
SEVERITY code R LOW, MEDIUM, HIGH or CRITICAL as supplied
RAISED_AT timestamp R When the engine raised it (UTC)
STATUS code R State in the review
TXN_COUNT integer R Transactions the alert covers
TOTAL_AMOUNT_USD amount(USD) R Sum of the covered transactions as supplied
ENGINE text R Name of the monitoring engine that supplied it
CASE_ID id O Case the alert was linked to
LIST_ENTRY_REF id O Watch-list entry the engine matched (a supplied key into the watchlists module)
""", audit=True, links={"CUSTOMER_ID": "aml-customer", "ACCOUNT_ID": "aml-account", "CASE_ID": "aml-case"},
                    enums={"REGION": REG, "SEVERITY": ["LOW", "MEDIUM", "HIGH", "CRITICAL"], "STATUS": ["OPEN", "IN_REVIEW", "ESCALATED", "CLOSED_NO_ACTION", "LINKED_TO_CASE"],
                           "SCENARIO": gen.SCENARIOS}, ranges={"SCORE": (0, 100), "TXN_COUNT": (0, None)}, name="SCENARIO", see=["aml-case", "aml-transaction"],
                    bi=["SCENARIO", "SEVERITY", "STATUS", "REGION", "ENGINE", "SCORE", "TOTAL_AMOUNT_USD"]),
    "aml-case": K("AMLCS", "AML case", "An investigation of a customer, grouping alerts, with its owner, priority and outcome.", "CASE_ID", "ACS", """
CASE_ID id R Case id: ACS- and a number
CUSTOMER_ID id R Customer under investigation
REGION code R Region of the customer (the row-rule field)
OPENED_AT timestamp R When the case was opened (UTC)
OWNER_ID text R The investigator who owns the case
STATUS code R OPEN, UNDER_REVIEW, ESCALATED, PENDING_REPORT or CLOSED
PRIORITY code R LOW, MEDIUM, HIGH or URGENT
ALERT_COUNT integer R Alerts linked to the case
TOTAL_AMOUNT_USD amount(USD) R Sum of the linked alerts' amounts
DUE_DATE date R Date the review is due
CLOSED_AT timestamp O When the case was closed
OUTCOME code O NO_ACTION, REPORT_FILED or EXIT_RELATIONSHIP once closed
""", audit=True, links={"CUSTOMER_ID": "aml-customer"}, enums={"REGION": REG, "STATUS": ["OPEN", "UNDER_REVIEW", "ESCALATED", "PENDING_REPORT", "CLOSED"],
                                                              "PRIORITY": ["LOW", "MEDIUM", "HIGH", "URGENT"], "OUTCOME": ["NO_ACTION", "REPORT_FILED", "EXIT_RELATIONSHIP"]},
                    ranges={"ALERT_COUNT": (0, None)}, name="OWNER_ID", rules=[{"type": "order", "a": "OPENED_AT", "b": "CLOSED_AT", "text": "a case closes after it opens"}],
                    see=["aml-alert", "aml-case-decision", "aml-report"], bi=["STATUS", "PRIORITY", "REGION", "OWNER_ID", "OUTCOME", "ALERT_COUNT", "TOTAL_AMOUNT_USD"]),
    "aml-case-decision": K("AMLDC", "Case decision", "A decision on a case made by one person and checked by another (four eyes).", "DECISION_ID", "ADC", """
DECISION_ID id R Decision id: ADC- and a number
CASE_ID id R Case the decision is about
DECISION_TYPE code R REQUEST_INFO, ESCALATE, FILE_REPORT or CLOSE_NO_ACTION
MAKER_ID text R The person who made (proposed) the decision
MADE_AT timestamp R When it was made (UTC)
CHECKER_ID text O The second person who checked it
CHECKED_AT timestamp O When it was checked (UTC)
DECISION_STATUS code R PENDING_CHECK, APPROVED or REJECTED
RATIONALE text O:redact Free-text reason (fictitious in the sample)
""", audit=True, links={"CASE_ID": "aml-case"}, enums={"DECISION_TYPE": ["REQUEST_INFO", "ESCALATE", "FILE_REPORT", "CLOSE_NO_ACTION"],
                                                       "DECISION_STATUS": ["PENDING_CHECK", "APPROVED", "REJECTED"]}, name="DECISION_TYPE",
                         rules=[{"type": "differ", "a": "MAKER_ID", "b": "CHECKER_ID", "text": "four eyes: the checker must differ from the maker"},
                                {"type": "order", "a": "MADE_AT", "b": "CHECKED_AT", "text": "a decision is checked after it is made"},
                                {"type": "present", "a": "CHECKER_ID", "when": ["DECISION_STATUS", ["APPROVED", "REJECTED"]], "text": "an approved or rejected decision names its checker"}],
                         see=["aml-case", "aml-report"], bi=["DECISION_TYPE", "DECISION_STATUS", "MAKER_ID"]),
    "aml-report": K("AMLRP", "Suspicious activity report", "A suspicious activity or transaction report (SAR or STR) prepared for a regulator and its filing state.", "REPORT_ID", "ARP", """
REPORT_ID id R Report id: ARP- and a number
CASE_ID id R Case the report comes from
REPORT_TYPE code R SAR or STR
JURISDICTION code R Country whose regulator receives it
REGULATOR text R Name of the receiving unit
FILED_ON date O Date it was filed
STATUS code R DRAFT, PENDING_APPROVAL, FILED or ACKNOWLEDGED
PREPARER_ID text R Who prepared it
APPROVER_ID text O Who approved it (a different person)
REGULATOR_REF text O The reference the regulator returned
""", audit=True, links={"CASE_ID": "aml-case"}, enums={"REPORT_TYPE": ["SAR", "STR"], "STATUS": ["DRAFT", "PENDING_APPROVAL", "FILED", "ACKNOWLEDGED"]}, name="REGULATOR",
                       rules=[{"type": "differ", "a": "PREPARER_ID", "b": "APPROVER_ID", "text": "four eyes: the approver must differ from the preparer"}],
                       see=["aml-case"], bi=["REPORT_TYPE", "STATUS", "JURISDICTION"]),
}

S = {
    "version": "0.1.5", "changes": [("0.1.5", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.4", 'The report sample is dated on business days, so it opens as of the business day.'), ("0.1.3", 'Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "aml", "domain": "aml", "code": "AML", "title": "Anti-money laundering", "menu": "aml", "icon": "shield-check", "fincrime": True, "personal": True,
    "about": "Transaction monitoring data, alerts, cases, customer risk ratings and the SAR/STR workflow; scores and alerts are shown as supplied",
    "intro": "Transaction monitoring data, alerts, cases, customer risk ratings and the suspicious-activity reporting workflow of an anti-money-laundering function. "
             "**Drishti shows, explains and routes; it never scores.** Every score, alert and rating is as the monitoring engine or the bank's own rules over supplied data produced it.",
    "what": "A set of AML data kinds with a lens, a Home and BI models: customers and accounts, transactions, alerts with their engine scores, cases, case decisions "
            "with four-eyes fields, and SAR/STR reports with their filing state. A site binds its monitoring engine's output and its case system to these kinds. "
            "The module links an alert to the watch-list entry the engine matched (kind `watchlist-entry` of the `watchlists` module, by supplied key) and a customer to the "
            "reference_data party; both are optional.",
    "lens_title": "Drishti AML", "lens_about": "Alerts, cases and reports as the monitoring engine and the case system supply them. Nothing is scored here; personal data is masked and every view is audited",
    "home_about": "Alerts and cases by status and region, decisions waiting for a second pair of eyes, report filing: freshness by table and what needs you",
    "placeholder": "AMLAL <alert id>, AMLCS <case id>, AMLCU <customer id>  then <GO>",
    "optional": {"reference_data": ">=1.0 <2", "watchlists": ">=0.1 <1", "geography": ">=0.1 <1"},
    "pack_fields": ["ACCOUNT_ID", "CUSTOMER_ID"],   # another module uses the name for its own kind: this pack's links only
    "optional_kinds": {"reference_data": ["party"], "watchlists": ["watchlist-entry"], "geography": ["country"]},
    "dep_optional": "`reference_data` (a customer's party), `watchlists` (the entry an alert matched), `geography` (country joins); without them those joins are off and say which data was not found.",
    "customer_source": "The bank's monitoring engine, core banking and case system (exports as JSONL)",
    "sources_text": "No public source. A site loads the output of its monitoring engine (alerts with scores), core-banking customers, accounts and transactions, and its case system "
                    "(cases, decisions, reports), one JSONL file per table and business date. The module's generator makes the synthetic sample only.",
    "joins": "- `aml-customer.PARTY_REF` joins to the `party` kind of `reference_data` (optional).\n- `aml-alert.LIST_ENTRY_REF` joins to `watchlist-entry` of `watchlists` by the supplied key; the module does no name matching.\n"
             "- `COUNTRY_ISO2`, `COUNTERPARTY_COUNTRY` and `JURISDICTION` are ISO 3166-1 codes and join to `geography.country`.",
    "as_supplied": "SCORE, SEVERITY and RISK_RATING are the engine's and the bank's own; the module never computes, adjusts or re-ranks them. A figure that is not supplied is shown as missing.",
    "install_note": "`reference_data`, `watchlists` and `geography` are optional: with them installed the party, list-entry and country joins work; without them those features are off and say which data was not found.",
    "load_note": "Personal fields (names, counterparty names, date of birth, account number, free-text rationale) are fictitious in the sample and masked for every reader without the `raw` permission.",
    "safety": ["**Scores, alerts and ratings are as supplied.** The module shows, explains and routes them; it does not score, rate or decide.",
               "**Case decisions use four eyes:** a decision has a maker and a different checker; a report has a preparer and a different approver (contract fields, checked by `verify`; the approval itself goes through the framework's Approvals queue).",
               "**Personal data is masked by default** (`mask:` in the contracts, `drishti.security.redact` at the site) and row rules limit a reader to their region.",
               "**Every view is audited** (`audit: every-view` on the customer, account, transaction, alert, case, decision and report contracts).",
               "**Synthetic data only** is committed: fictitious names, invented amounts."],
    "four_eyes": "A decision on a case (`aml-case-decision`) records its maker and its checker; the checker must be a different person (`verify` rejects the same person twice), and a report's approver must differ from its preparer. "
                 "Routing a decision through the framework's Approvals queue, so the second approval is enforced at the moment of decision, is **planned**; today the module records and checks both people.",
    "roles": [("aml-investigator", ["aml-customer", "aml-account", "aml-transaction", "aml-alert", "aml-case", "aml-case-decision", "aml-report"],
               {"aml-customer": "REGION in $user.regions", "aml-alert": "REGION in $user.regions", "aml-case": "REGION in $user.regions"}),
              ("aml-supervisor", ["aml-customer", "aml-account", "aml-transaction", "aml-alert", "aml-case", "aml-case-decision", "aml-report"], {})],
    "use_text": "**Reading an alert.** `AMLAL <alert id>` shows the scenario that fired, the engine's score and severity as supplied, the covered amount, the matched list entry (if the engine "
                "supplied one) and the case it was linked to. **Reading a case** (`AMLCS`) shows its owner, priority, due date and linked alerts; `AMLDC` shows who made and who checked each decision; "
                "`AMLRP` shows a report's filing state and the reference the regulator returned. The module explains where each figure came from (its source and engine); it never re-scores.",
    "troubleshooting": "\"aml.aml-alert not found for date ...\": the lake is not bound or has no rows on or before that date: run `aml verify`, then `build`, and check the module's data binding in Admin. "
                       "A masked field shows `•••`: that is the default for a reader without the `raw` permission. A missing score says it was not supplied.",
    "tutorial_goal": "follow an alert to its case, its two-person decision and its report.",
    "scenarios": [
        ("Open an alert", "**UI:** `AMLAL` with an alert id from the pivot (for example the first alert of `AMLAL` search) opens the alert: scenario, score as supplied, severity, amount, "
                          "engine, the linked case and the matched list entry. The customer's name is `•••` until your role has `raw`.", "python tools/drishti.py aml tally aml-alert --by SCENARIO\npython tools/drishti.py aml tally aml-alert --by STATUS --sum TOTAL_AMOUNT_USD"),
        ("From the alert to the case", "From an alert with a `CASE_ID`, open the case (`AMLCS <case id>`): the owner, priority, due date, number of alerts and total amount. Cases follow your region row rule.",
         "python tools/drishti.py aml tally aml-case --by STATUS\npython tools/drishti.py aml lookup aml-case <case id> --json"),
        ("The four-eyes decision", "Open a decision (`AMLDC <decision id>`): the maker, the checker and when each acted. A decision still `PENDING_CHECK` has no checker yet. The checker is never the maker: "
                                   "`verify` fails the data if it is.", "python tools/drishti.py aml verify --only aml-case-decision"),
        ("Reports", "`AMLRP <report id>` shows a SAR or STR with its jurisdiction, regulator, filing state and the regulator's reference. A report's approver differs from its preparer.",
         "python tools/drishti.py aml tally aml-report --by STATUS"),
    ],
    "next_text": "Install `watchlists` and `reference_data` and join an alert's `LIST_ENTRY_REF` to its watch-list entry and a customer to its party. Bind your monitoring engine's output to `aml-alert`.",
    "tally": ("aml-alert", "SCENARIO", "TOTAL_AMOUNT_USD"),
    "rachana_text": "its functions are the calc functions above; alerts join to watch-list entries when `watchlists` is installed: `join aml-alert to watchlists.watchlist-entry on LIST_ENTRY_REF`.",
    "genui": [("aml_alert_review", "an alert with its score as supplied, its scenario and linked case", ["aml-alert", "aml-case"]),
              ("aml_case_status", "a case, its decisions and who made and checked them", ["aml-case", "aml-case-decision", "aml-report"]),
              ("aml_customer_view", "a customer's rating as supplied and their accounts (masked)", ["aml-customer", "aml-account"])],
    "presets": [{"id": "alerts-by-scenario", "title": "Alerts by scenario and severity", "word": "AMLSCN", "source": "bi.aml_aml_alert", "detail": "Alerts and amount by scenario and severity",
                 "rows": ["SCENARIO"], "columns": ["SEVERITY"], "values": ["Alerts"]},
                {"id": "cases-by-status", "title": "Cases by status and region", "word": "AMLBRD", "source": "bi.aml_aml_case", "detail": "Cases by status and region",
                 "rows": ["STATUS"], "columns": ["REGION"], "values": ["Cases"]},
                {"id": "txn-by-channel", "title": "Transaction value by type and channel", "word": "AMLFLW", "source": "bi.aml_aml_transaction", "detail": "Transaction value by type and channel",
                 "rows": ["TXN_TYPE"], "columns": ["CHANNEL"], "values": ["Transaction value (USD)"]}],
    "models": [
        {"name": "alert-review", "title": "Alert review", "description": "Alerts by scenario, severity, status and region, with the engine's scores as supplied.",
         "tables": [("alerts", "aml_aml_alert", "fact")],
         "measures": [("Alerts", "count(alerts)", None, "How many alerts."), ("Alert amount (USD)", "sum(alerts.TOTAL_AMOUNT_USD)", "amount0", "Sum of the covered amounts as supplied."),
                      ("Average score", "avg(alerts.SCORE)", None, "The simple average of the engine's scores, as supplied; not a new score.")]},
        {"name": "case-board", "title": "Case board", "description": "Cases by status, priority, region and owner.",
         "tables": [("cases", "aml_aml_case", "fact")],
         "measures": [("Cases", "count(cases)", None, "How many cases."), ("Case amount (USD)", "sum(cases.TOTAL_AMOUNT_USD)", "amount0", "Sum of the linked alerts' amounts."),
                      ("Linked alerts", "sum(cases.ALERT_COUNT)", None, "Alerts linked to the cases.")]},
        {"name": "transaction-mix", "title": "Transaction mix", "description": "Transaction value by type, channel and counterparty country.",
         "tables": [("txns", "aml_aml_transaction", "fact")],
         "measures": [("Transactions", "count(txns)", None, "How many transactions."), ("Transaction value (USD)", "sum(txns.AMOUNT_USD)", "amount0", "Sum in US dollars as supplied.")]},
        {"name": "decision-and-report-flow", "title": "Decision and report flow", "description": "Decisions by type and status; reports by type and filing state.",
         "tables": [("decisions", "aml_aml_case_decision", "fact"), ("reports", "aml_aml_report", "fact")],
         "measures": [("Decisions", "count(decisions)", None, "How many decisions."), ("Reports", "count(reports)", None, "How many reports.")]}],
    "glossary": [("AML", "Anti-money laundering: the controls that detect and report the movement of criminal proceeds.", ["anti-money laundering"], None),
                 ("Alert", "A flag the monitoring engine raised on a customer, account or set of transactions, with a score the engine supplied.", [], "AMLAL"),
                 ("Case", "An investigation that groups alerts about one customer.", [], "AMLCS"),
                 ("SAR", "Suspicious activity report, filed with a financial intelligence unit (US usage).", ["suspicious activity report"], "AMLRP"),
                 ("STR", "Suspicious transaction report: the same obligation in other jurisdictions.", ["suspicious transaction report"], "AMLRP"),
                 ("PEP", "Politically exposed person: a flag the bank supplies for a customer.", ["politically exposed person"], None),
                 ("Four eyes", "A decision made by one person and checked by a different one.", ["maker-checker"], "AMLDC"),
                 ("Structuring", "A monitoring scenario for amounts kept just under a reporting threshold.", [], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `aml`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add aml-<version>.dmod --reason "add aml"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: aml
landing: "home:aml"
requires:
  optional:
    reference_data: ">=1.0 <2"
    watchlists: ">=0.1 <1"
    geography: ">=0.1 <1"
provides:
  kinds:
    aml: [aml-customer, aml-account, aml-transaction, aml-alert, aml-case, aml-case-decision, aml-report]
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """switch to the Drishti AML lens or type `module aml`: the Home shows the freshness of each table and the loads once the data is in."""),
         ('cli', """```
python tools/drishti.py aml verify
python tools/drishti.py aml build --lake <lake folder>
```

`verify` checks keys, `business_date`, `source` and the module's rules, and prints the rows per kind:

```
aml-customer: 120 rows checked
aml-account: 236 rows checked
aml-transaction: 1062 rows checked
aml-alert: 132 rows checked
aml-case: 24 rows checked
aml-case-decision: 52 rows checked
aml-report: 1 rows checked
```

`build` writes Delta tables `aml.<kind>` partitioned by `business_date`."""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.aml]
root = <lake folder>
```"""),
     ]},
    {"title": 'Open an alert',
     "parts": [
         ('ui', """type `AMLAL <alert id>` (an id from `AMLSCN`, for example `AAL-000004`). The alert shows its scenario, the score as supplied, the severity, the amount, the engine, the linked case and the matched list entry. The customer's name is `•••` until your role has `raw`."""),
         ('cli', """```
python tools/drishti.py aml tally aml-alert --by SCENARIO
```

```
ROUND_AMOUNTS                     23
WATCHLIST_NAME_HIT                23
STRUCTURING                       19
DORMANT_REACTIVATION              19
HIGH_RISK_JURISDICTION            17
RAPID_MOVEMENT                    17
CASH_INTENSIVE                    14
```

```
python tools/drishti.py aml tally aml-alert --by STATUS --sum TOTAL_AMOUNT_USD
```

```
LINKED_TO_CASE                    62       4,524,536.59
CLOSED_NO_ACTION                  29         385,457.36
OPEN                              25         406,346.80
IN_REVIEW                         16         139,042.14
```"""),
         ('yaml', """the contract `packs/aml/contracts/aml-alert.contract.yaml` names the command word, the key and the audit; the score is declared as supplied:

```yaml
kind: aml-alert
mnemonic: AMLAL
key: [ALERT_ID]
audit: every-view
fields:
  - {name: SCORE, type: amount, presence: required, description: Score as supplied by the monitoring engine; never computed or adjusted here}
```"""),
     ]},
    {"title": 'From the alert to the case',
     "parts": [
         ('ui', """from an alert with a `CASE_ID`, open the case with `AMLCS <case id>`: the owner, priority, due date, number of alerts and total amount. Cases follow your region row rule."""),
         ('cli', """```
python tools/drishti.py aml tally aml-case --by STATUS
```

```
CLOSED                             9
UNDER_REVIEW                       9
OPEN                               2
PENDING_REPORT                     2
ESCALATED                          2
```

`python tools/drishti.py aml lookup aml-case <case id> --json` prints one case from a running server, as you."""),
         ('yaml', """the row rule that limits you to your region is a site setting (`config/application.yaml`):

```yaml
drishti:
  security:
    roles:
      aml-investigator:
        rows:
          aml-case: "REGION in $user.regions"
```"""),
     ]},
    {"title": 'The four-eyes decision',
     "parts": [
         ('ui', """open a decision with `AMLDC <decision id>`: the maker, the checker and when each acted. A decision still `PENDING_CHECK` has no checker yet. The checker is never the maker."""),
         ('cli', """```
python tools/drishti.py aml verify --only aml-case-decision
```

```
aml-case-decision: 52 rows checked
```

`verify` fails the data when a checker equals the maker. Routing the decision through the Approvals queue is **planned**; today the module records and checks both people."""),
         ('yaml', """the contract marks the rationale as personal and every view as audited (`aml-case-decision.contract.yaml`):

```yaml
kind: aml-case-decision
mnemonic: AMLDC
key: [DECISION_ID]
audit: every-view
fields:
  - name: RATIONALE
    mask: redact
    sensitivity: personal
```"""),
     ]},
    {"title": 'Reports',
     "parts": [
         ('ui', """`AMLRP <report id>` shows a SAR or STR with its jurisdiction, regulator, filing state and the regulator's reference. A report's approver differs from its preparer."""),
         ('cli', """```
python tools/drishti.py aml tally aml-report --by STATUS
```

```
FILED                              1
```"""),
         ('yaml', """the filing state is a closed list in the contract (`aml-report.contract.yaml`): `DRAFT`, `PENDING_APPROVAL`, `FILED`, `ACKNOWLEDGED`."""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """open a pivot preset: `AMLSCN` (alerts by scenario and severity), `AMLBRD` (cases by status and region), `AMLFLW` (transaction value by type and channel). The BI models are "Alert review", "Case board", "Transaction mix" and "Decision and report flow" (`tables/aml/`)."""),
         ('cli', """the presets are opened from the command box (`AMLSCN BY SCENARIO`); the same counts come from `aml tally` as in steps 3 and 4."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  cases-by-status:
    title: Cases by status and region
    word: AMLBRD
    source: bi.aml_aml_case
    views:
      - id: cases-by-status-default
        rows: [STATUS]
        columns: [REGION]
        values:
          - {measure: Cases, as: Cases}
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/aml/tools/generate_data.py --out <test-data folder> --end 2026-12-04 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/aml/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Install `watchlists` and `reference_data` and join an alert's `LIST_ENTRY_REF` to its watch-list entry and a customer to its party. Bind your monitoring engine's output to `aml-alert`."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
