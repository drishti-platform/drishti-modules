# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The limits module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/limits/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

SCOPE_T = ["FIRM", "DESK", "BOOK", "COUNTERPARTY", "COUNTRY", "SECTOR", "PORTFOLIO"]
K_ = {
    "limit-scope": K("LMTSC", "Limit scope", "A place a limit applies to (firm, desk, book, counterparty, country, sector) with its parent, so scopes form a tree.", "SCOPE_ID", "LSC", """
SCOPE_ID id R Scope id: LSC- and a code
SCOPE_TYPE code R FIRM, DESK, BOOK, COUNTERPARTY, COUNTRY, SECTOR or PORTFOLIO
NAME text R Scope name
PARENT_SCOPE_ID id O The scope above it in the tree
""", dated="dated snapshot", links={"PARENT_SCOPE_ID": "limit-scope"}, enums={"SCOPE_TYPE": SCOPE_T}, see=["limit-definition"], bi=["SCOPE_TYPE"], retention=40),
    "limit-definition": K("LMTDF", "Limit", "A limit on a named measure at a scope: its value, type, owner and validity.", "LIMIT_ID", "LDF", """
LIMIT_ID id R Limit id: LDF- and a number
NAME text R Limit name
MEASURE text R The measure the limit constrains, named as the measuring system names it
SCOPE_ID id R The scope it applies to
SCOPE_TYPE code R The scope's type
LIMIT_VALUE amount R The limit, in the measure's unit
UNIT code R USD, EUR or PERCENT
LIMIT_TYPE code R HARD, SOFT or EARLY_WARNING
OWNER_ID text R The person who owns the limit
EFFECTIVE_FROM date R First day it applies
EFFECTIVE_TO date O Last day it applies
STATUS code R ACTIVE or SUSPENDED
""", dated="dated snapshot", links={"SCOPE_ID": "limit-scope"}, enums={"SCOPE_TYPE": SCOPE_T, "UNIT": ["USD", "EUR", "PERCENT"], "LIMIT_TYPE": ["HARD", "SOFT", "EARLY_WARNING"], "STATUS": ["ACTIVE", "SUSPENDED"]},
                          ranges={"LIMIT_VALUE": (0, None)}, rules=[{"type": "order", "a": "EFFECTIVE_FROM", "b": "EFFECTIVE_TO", "text": "a limit ends after it starts"}],
                          see=["limit-utilisation", "limit-breach"], bi=["SCOPE_TYPE", "MEASURE", "LIMIT_TYPE", "STATUS", "LIMIT_VALUE"], retention=40),
    "limit-utilisation": K("LMTUT", "Limit utilisation", "A limit's daily usage: the measured value as supplied by the measuring system, the limit, the utilisation and the headroom.", "UTIL_ID", "LUT", """
UTIL_ID id R Utilisation id: LUT-, the limit number and the date
LIMIT_ID id R The limit
AS_OF_DATE date R The business date measured
MEASURE_VALUE amount R The measured value as supplied by the measuring system; never computed here
LIMIT_VALUE amount R The limit in force that day
UTILISATION_PCT amount R Measure over limit in percent, as the limit system supplied it
HEADROOM amount R Limit minus measure, as supplied (negative in a breach)
STATUS code R OK, WARNING or BREACH, as supplied
""", links={"LIMIT_ID": "limit-definition"}, enums={"STATUS": ["OK", "WARNING", "BREACH"]}, ranges={"UTILISATION_PCT": (0, None)}, name="LIMIT_ID", see=["limit-definition", "limit-breach"],
                           bi=["LIMIT_ID", "STATUS", "MEASURE_VALUE", "LIMIT_VALUE", "UTILISATION_PCT", "HEADROOM"]),
    "limit-breach": K("LMTBR", "Limit breach", "A day on which a limit was exceeded, with the excess, its owner and the state of the follow-up.", "BREACH_ID", "LBR", """
BREACH_ID id R Breach id: LBR- and a number
LIMIT_ID id R The limit
DETECTED_ON date R The business date of the excess
BREACH_AMOUNT amount R Excess over the limit, as supplied
PERCENT_OVER amount R Excess in percent of the limit, as supplied
SEVERITY code R MEDIUM or HIGH, as the limit system classes it
STATUS code R OPEN, ACKNOWLEDGED, EXCUSED or RESOLVED
OWNER_ID text R Who follows it up
DUE_DATE date R Date by which it is to be resolved
RESOLVED_ON date O Date resolved
""", links={"LIMIT_ID": "limit-definition"}, enums={"SEVERITY": ["MEDIUM", "HIGH"], "STATUS": ["OPEN", "ACKNOWLEDGED", "EXCUSED", "RESOLVED"]}, ranges={"BREACH_AMOUNT": (0, None)}, name="OWNER_ID",
                      rules=[{"type": "order", "a": "DETECTED_ON", "b": "RESOLVED_ON", "text": "a breach resolves after it is detected"}], see=["limit-definition", "limit-utilisation"],
                      bi=["SEVERITY", "STATUS", "OWNER_ID", "BREACH_AMOUNT", "PERCENT_OVER"]),
    "limit-request": K("LMTRQ", "Limit request", "A request to raise, lower or temporarily exceed a limit, made by one person and approved by another (four eyes).", "REQUEST_ID", "LAP", """
REQUEST_ID id R Request id: LAP- and a number
LIMIT_ID id R The limit
REQUEST_TYPE code R TEMPORARY_EXCESS, INCREASE or DECREASE
REQUESTED_VALUE amount R The value asked for
REQUESTER_ID text R Who asked
REQUESTED_ON date R Date asked
APPROVER_ID text O The second person who decided
STATUS code R PENDING, APPROVED or REJECTED
EXPIRES_ON date O When a temporary change ends
""", links={"LIMIT_ID": "limit-definition"}, enums={"REQUEST_TYPE": ["TEMPORARY_EXCESS", "INCREASE", "DECREASE"], "STATUS": ["PENDING", "APPROVED", "REJECTED"]}, name="REQUEST_TYPE",
                       rules=[{"type": "differ", "a": "REQUESTER_ID", "b": "APPROVER_ID", "text": "four eyes: the approver must differ from the requester"},
                              {"type": "present", "a": "APPROVER_ID", "when": ["STATUS", ["APPROVED", "REJECTED"]], "text": "a decided request names its approver"}],
                       see=["limit-definition"], bi=["REQUEST_TYPE", "STATUS"]),
}
ALLK = list(K_)

S = {
    "version": "0.1.3", "changes": [("0.1.3", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "limits", "domain": "limits", "code": "LMT", "title": "Limits", "menu": "limits", "icon": "speedometer2",     "about": "A limit on any measure at any scope: utilisation, headroom and breaches, with four-eyes limit requests",
    "intro": "A limit on any measure at any scope: the scope tree, the limit definitions, the daily utilisation and headroom, the breaches and the requests to change or exceed a limit. "
             "**The module does not measure anything.** The measured value, the utilisation and the status come from the system that measures; the module shows them against the limit, explains them and routes the follow-up.",
    "what": "A set of five kinds with a lens, a Home and BI models, for any domain with measures (market risk, credit exposure, liquidity, concentration). A limit names the measure as the measuring system names it, "
            "so the module is not tied to one risk type. Utilisation and headroom are shown as supplied; `lim_utilisation` and `lim_headroom` (calc) reproduce them as plain arithmetic for a check. "
            "A limit request has a requester and a different approver.",
    "lens_title": "Drishti Limits", "lens_about": "Limits, utilisation, headroom and breaches as the measuring systems supply them. Nothing is measured here",
    "home_about": "Limits near or over their value, open breaches and their owners, requests waiting for approval: freshness by table and what needs you",
    "placeholder": "LMTDF <limit id>, LMTUT <utilisation id>, LMTBR <breach id>  then <GO>",
    "optional": {"geography": ">=0.1 <1"}, "optional_kinds": {"geography": ["country"]},
    "customer_source": "The measuring systems (risk, exposure, liquidity, concentration) and the limit-management system (exports as JSONL)",
    "sources_text": "No public source. A site loads its limit set-up (scopes, limits, requests) and each measuring system's daily values and utilisations, one JSONL file per table and business date.",
    "joins": "- A scope of type COUNTRY can carry an ISO 3166-1 code in its id and join to `geography.country` (optional).\n- `MEASURE` is the measuring system's own measure name; a site may join it to the measure catalogue of its risk module.",
    "as_supplied": "MEASURE_VALUE, UTILISATION_PCT, HEADROOM, STATUS and SEVERITY are the measuring and limit systems' own; the module never measures, re-computes or re-classes them.",
    "safety": ["**Measures are as supplied.** The module compares a supplied value with a limit; it never measures.", "**Limit requests use four eyes:** requester and approver differ (checked by `verify`; the approval goes through the framework's Approvals queue).",
               "**Synthetic data only** is committed."],
    "four_eyes": "A limit request records its requester and a different approver; `verify` rejects the same person twice. Enforcing the second approval at the moment of decision through the framework's Approvals queue is **planned**; breach follow-up as framework issues (lifecycle) arrives with the issue-lifecycle capability.",
    "roles": [("limit-viewer", ALLK, {}), ("limit-owner", ALLK, {"limit-breach": "OWNER_ID = $user.name"})],
    "use_text": "**Reading a limit.** `LMTDF <id>` shows the limit, its scope, type and owner; `LMTUT <id>` the day's measured value, utilisation and headroom as supplied; `LMTBR <id>` a breach with the excess, its owner, due date and state; "
                "`LMTRQ <id>` a request with its requester and approver; `LMTSC <id>` a scope and its parent. Pivot presets show utilisation by scope and breaches by owner.",
    "tutorial_goal": "follow a limit from its definition to its utilisation, breach and request.",
    "scenarios": [
        ("Scopes and limits", "`LMTSC LSC-DESK-RATES` shows a scope and its parent; `LMTDF LDF-00001` a limit on a measure at a scope, with its type and owner.", "python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE\npython tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE"),
        ("Utilisation and headroom", "`LMTUT <id>` shows the measured value from the measuring system beside the limit, the utilisation and the headroom, all as supplied. `OK`, `WARNING` and `BREACH` are the supplying system's status.", "python tools/drishti.py limits tally limit-utilisation --by STATUS"),
        ("Breaches", "`LMTBR <id>` shows a day over the limit, the excess and who owns the follow-up. Open breaches are what the Home counts.", "python tools/drishti.py limits tally limit-breach --by STATUS --sum BREACH_AMOUNT"),
        ("Requests, four eyes", "`LMTRQ <id>` shows a request to raise, lower or temporarily exceed a limit; the approver is never the requester.", "python tools/drishti.py limits verify --only limit-request"),
    ],
    "next_text": "Bind your measuring systems' daily values to `limit-utilisation`; add scopes for your own books and counterparties.",
    "tally": ("limit-utilisation", "STATUS"),
    "rachana_text": "its functions are the calc functions above; a limit's utilisation joins to its definition: `join limit-utilisation to limit-definition on LIMIT_ID`.",
    "genui": [("limit_status", "a limit with its latest utilisation and headroom as supplied", ["limit-definition", "limit-utilisation"]), ("limit_breaches", "open breaches and their owners", ["limit-breach"]),
              ("limit_requests", "pending limit requests", ["limit-request"])],
    "presets": [{"id": "utilisation-by-status", "title": "Utilisation by limit and status", "word": "LMTUTP", "source": "bi.limits_limit_utilisation", "detail": "Utilisation records by status", "rows": ["LIMIT_ID"], "columns": ["STATUS"], "values": ["Utilisation records"]},
                {"id": "breaches-by-owner", "title": "Breaches by owner and status", "word": "LMTBRP", "source": "bi.limits_limit_breach", "detail": "Breaches and excess by owner", "rows": ["OWNER_ID"], "columns": ["STATUS"], "values": ["Breaches"]},
                {"id": "limits-by-scope", "title": "Limits by scope type", "word": "LMTDFP", "source": "bi.limits_limit_definition", "detail": "Limits by scope type and measure", "rows": ["SCOPE_TYPE"], "columns": ["LIMIT_TYPE"], "values": ["Limits"]}],
    "models": [
        {"name": "limit-usage", "title": "Limit usage", "description": "Utilisation records by status, with the supplied measure, limit and headroom.", "tables": [("util", "limits_limit_utilisation", "fact")],
         "measures": [("Utilisation records", "count(util)", None, "How many utilisation records."), ("Average utilisation (%)", "avg(util.UTILISATION_PCT)", None, "Simple average of the utilisation as supplied."),
                      ("Headroom", "sum(util.HEADROOM)", "amount0", "Sum of the headroom as supplied.")]},
        {"name": "breach-follow-up", "title": "Breach follow-up", "description": "Breaches by owner, status and severity.", "tables": [("breaches", "limits_limit_breach", "fact")],
         "measures": [("Breaches", "count(breaches)", None, "How many breaches."), ("Excess", "sum(breaches.BREACH_AMOUNT)", "amount0", "Sum of the excess as supplied.")]},
        {"name": "limit-set", "title": "Limit set", "description": "Limits by scope, measure and type; requests by type and status.", "tables": [("limits", "limits_limit_definition", "fact"), ("requests", "limits_limit_request", "fact")],
         "measures": [("Limits", "count(limits)", None, "How many limits."), ("Requests", "count(requests)", None, "How many requests.")]}],
    "glossary": [("Limit", "A bound on a measure at a scope.", [], "LMTDF"), ("Utilisation", "The measure as a share of its limit, as the measuring system supplies it.", [], "LMTUT"), ("Headroom", "What is left under the limit.", ["room"], None),
                 ("Breach", "A day on which the measure exceeded the limit.", ["excess"], "LMTBR"), ("Hard limit", "A limit that must not be exceeded; a soft limit may be, with approval.", ["soft limit"], None),
                 ("Early warning", "A trigger below the limit that asks for attention.", [], None), ("Scope", "Where a limit applies: firm, desk, book, counterparty, country, sector.", [], "LMTSC")],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `limits`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add limits-<version>.dmod --reason "add limits"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: limits
landing: "home:limits"
requires:
  optional:
    geography: ">=0.1 <1"
provides:
  kinds:
    limits: [limit-scope, limit-definition, limit-utilisation, limit-breach, limit-request]
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `limits` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
python tools/drishti.py limits verify
python tools/drishti.py limits build --lake <lake folder>
```

Printed:

```
limit-scope: 24 rows checked
limit-definition: 48 rows checked
limit-utilisation: 240 rows checked
limit-breach: 11 rows checked
limit-request: 11 rows checked
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.limits]
root = <lake folder>
```

`verify` prints the rows per kind (24 limit-scope, 48 limit-definition, 240 limit-utilisation, 11 limit-breach, 11 limit-request). `build` writes Delta tables `limits.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Scopes and limits',
     "parts": [
         ('ui', """`LMTSC LSC-DESK-RATES` shows a scope and its parent; `LMTDF LDF-00001` a limit on a measure at a scope, with its type and owner.

The `limit-scope` record page (example `LMTSC LSC-FIRM-ALL`) shows: Scope type, Name. The `limit-definition` record page (example `LMTDF LDF-00001`) shows: Name, Measure, Scope type, Limit value, Unit."""),
         ('cli', """```
python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE
python tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE
```

Printed:

```
$ python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE
HARD                              28
SOFT                              12
EARLY_WARNING                      8

$ python tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE
DESK                              12     116,200,020.00
COUNTRY                           10     307,600,000.00
SECTOR                            10     374,800,000.00
COUNTERPARTY                      10     121,200,020.00
BOOK                               6     187,200,000.00
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: limit-scope
mnemonic: LMTSC
key: [SCOPE_ID]
id-pattern: [^LSC-]
dated-by: business_date
fields:
  - {name: SCOPE_ID, type: id, presence: required}
  - {name: SCOPE_TYPE, type: text, presence: required, enum: [FIRM, DESK, BOOK, COUNTERPARTY, COUNTRY, SECTOR, PORTFOLIO]}
  - {name: NAME, type: text, presence: required}
  - {name: PARENT_SCOPE_ID, type: id, presence: optional, link: limit-scope}
---
kind: limit-definition
mnemonic: LMTDF
key: [LIMIT_ID]
id-pattern: [^LDF-]
dated-by: business_date
fields:
  - {name: LIMIT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: MEASURE, type: text, presence: required}
  - {name: SCOPE_ID, type: id, presence: required, link: limit-scope}
```"""),
     ]},
    {"title": 'Utilisation and headroom',
     "parts": [
         ('ui', """`LMTUT <id>` shows the measured value from the measuring system beside the limit, the utilisation and the headroom, all as supplied. `OK`, `WARNING` and `BREACH` are the supplying system's status.

The `limit-utilisation` record page (example `LMTUT LUT-00001-20261123`) shows: As of date, Measure value, Limit value, Utilisation pct, Headroom."""),
         ('cli', """```
python tools/drishti.py limits tally limit-utilisation --by STATUS
```

Printed:

```
OK                               191
WARNING                           38
BREACH                            11
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-utilisation
mnemonic: LMTUT
key: [UTIL_ID]
id-pattern: [^LUT-]
dated-by: business_date
fields:
  - {name: UTIL_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: MEASURE_VALUE, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Breaches',
     "parts": [
         ('ui', """`LMTBR <id>` shows a day over the limit, the excess and who owns the follow-up. Open breaches are what the Home counts.

The `limit-breach` record page (example `LMTBR LBR-000001`) shows: Detected on, Breach amount, Percent over, Severity, Status."""),
         ('cli', """```
python tools/drishti.py limits tally limit-breach --by STATUS --sum BREACH_AMOUNT
```

Printed:

```
ACKNOWLEDGED                       4         808,377.97
RESOLVED                           4       1,201,577.36
EXCUSED                            2         776,138.57
OPEN                               1          55,777.97
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-breach
mnemonic: LMTBR
key: [BREACH_ID]
id-pattern: [^LBR-]
dated-by: business_date
fields:
  - {name: BREACH_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: DETECTED_ON, type: date, presence: required}
  - {name: BREACH_AMOUNT, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Requests, four eyes',
     "parts": [
         ('ui', """`LMTRQ <id>` shows a request to raise, lower or temporarily exceed a limit; the approver is never the requester.

The `limit-request` record page (example `LMTRQ LAP-000001`) shows: Request type, Requested value, Requester id, Requested on, Approver id."""),
         ('cli', """```
python tools/drishti.py limits verify --only limit-request
```

Printed:

```
limit-request: 11 rows checked
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-request
mnemonic: LMTRQ
key: [REQUEST_ID]
id-pattern: [^LAP-]
dated-by: business_date
fields:
  - {name: REQUEST_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: REQUEST_TYPE, type: text, presence: required, enum: [TEMPORARY_EXCESS, INCREASE, DECREASE]}
  - {name: REQUESTED_VALUE, type: amount, presence: required}
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `LMTUTP` (utilisation records by status); `LMTBRP` (breaches and excess by owner); `LMTDFP` (limits by scope type and measure). The BI models are "Limit usage", "Breach follow-up", "Limit set" (`tables/limits/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py limits tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  utilisation-by-status:
    title: Utilisation by limit and status
    word: LMTUTP
    source: bi.limits_limit_utilisation
    views:
    - id: utilisation-by-status-default
      rows: [LIMIT_ID]
      columns: [STATUS]
      values:
      - {measure: Utilisation records, as: Utilisation records}
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/limits/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind your measuring systems' daily values to `limit-utilisation`; add scopes for your own books and counterparties."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
