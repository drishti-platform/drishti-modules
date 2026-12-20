<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# aml: guide

> Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.aml]
root = ${site.dir}/lakes/aml
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `aml`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add aml-0.1.0.dmod --reason "add aml"
python tools/drishti.py module list
```

`reference_data`, `watchlists` and `geography` are optional: with them installed the party, list-entry and country joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, aml, Roles); each entitled user switches the module on. The Drishti AML lens and Home then appear.

## 4. Load the data

The module ships synthetic data (aml-customer 120; aml-account 236; aml-transaction 1,062; aml-alert 132; aml-case 24; aml-case-decision 52; aml-report 1). Load it into the lake as Delta:

```
python tools/drishti.py aml verify
python tools/drishti.py aml build --lake <lake folder>
python tools/drishti.py aml build --lake aml --only aml-customer --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/aml/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

Personal fields (names, counterparty names, date of birth, account number, free-text rationale) are fictitious in the sample and masked for every reader without the `raw` permission.

## 5. Use it

**In the UI.** Switch to the Drishti AML lens or type `module aml`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Alert review", "Case board", "Transaction mix", "Decision and report flow" (`tables/aml/`); pivot presets `AMLSCN`, `AMLBRD`, `AMLFLW`.

**Reading an alert.** `AMLAL <alert id>` shows the scenario that fired, the engine's score and severity as supplied, the covered amount, the matched list entry (if the engine supplied one) and the case it was linked to. **Reading a case** (`AMLCS`) shows its owner, priority, due date and linked alerts; `AMLDC` shows who made and who checked each decision; `AMLRP` shows a report's filing state and the reference the regulator returned. The module explains where each figure came from (its source and engine); it never re-scores.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `aml-customer` | `NAME` (redact), `DATE_OF_BIRTH` (band) |
| `aml-account` | `ACCOUNT_NUMBER` (last4) |
| `aml-transaction` | `COUNTERPARTY_NAME` (redact) |
| `aml-case-decision` | `RATIONALE` (redact) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [ACCOUNT_NUMBER, COUNTERPARTY_NAME, DATE_OF_BIRTH, NAME, RATIONALE]
    roles:
      aml-investigator:
        kinds: [aml-customer, aml-account, aml-transaction, aml-alert, aml-case, aml-case-decision, aml-report]
        rows:
          aml-customer: "REGION in $user.regions"
          aml-alert: "REGION in $user.regions"
          aml-case: "REGION in $user.regions"
      aml-supervisor:
        kinds: [aml-customer, aml-account, aml-transaction, aml-alert, aml-case, aml-case-decision, aml-report]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Audit of views.** The contracts of `aml-customer`, `aml-account`, `aml-transaction`, `aml-alert`, `aml-case`, `aml-case-decision`, `aml-report` carry `audit: every-view`: a record page, a search hit or a pivot cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. The lines are written in the background; when the audit store falls far behind, reads wait for it instead of skipping the line. Only a crash, or a shutdown that cannot write the last lines within 10 seconds, can lose lines still queued. The module adds no audit store of its own.

**Four eyes.** A decision on a case (`aml-case-decision`) records its maker and its checker; the checker must be a different person (`verify` rejects the same person twice), and a report's approver must differ from its preparer. Routing a decision through the framework's Approvals queue, so the second approval is enforced at the moment of decision, is **planned**; today the module records and checks both people.

## 7. Screens it adds

| Screen | State |
|---|---|
| Anti-money laundering Home (`home:aml`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"aml.aml-alert not found for date ...": the lake is not bound or has no rows on or before that date: run `aml verify`, then `build`, and check the module's data binding in Admin. A masked field shows `•••`: that is the default for a reader without the `raw` permission. A missing score says it was not supplied.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `AMLCU <id>` | aml customer | `AMLCU ACU-000001` |
| `AMLAC <id>` | aml account | `AMLAC AAC-0000001` |
| `AMLTX <id>` | aml transaction | `AMLTX ATX-20261123-00001` |
| `AMLAL <id>` | aml alert | `AMLAL AAL-000004` |
| `AMLCS <id>` | aml case | `AMLCS ACS-000002` |
| `AMLDC <id>` | case decision | `AMLDC ADC-000003` |
| `AMLRP <id>` | suspicious activity report | `AMLRP ARP-000001` |
| `AMLSCN` | pivot preset: alerts by scenario and severity | `AMLSCN BY SCENARIO` |
| `AMLBRD` | pivot preset: cases by status and region | `AMLBRD BY STATUS` |
| `AMLFLW` | pivot preset: transaction value by type and channel | `AMLFLW BY TXN_TYPE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd AMLCU --filter "CUSTOMER_ID=ACU-000001"`; `python tools/drishti.py cmd AMLAC --filter "ACCOUNT_ID=AAC-0000001"`; `python tools/drishti.py cmd AMLTX --filter "TXN_ID=ATX-20261123-00001"`.

**CLI group `aml`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py aml kinds
python tools/drishti.py aml lookup aml-customer ACU-000001 --json
python tools/drishti.py aml build --lake <folder>
python tools/drishti.py aml verify --only aml-customer
python tools/drishti.py aml tally aml-alert --by SCENARIO --sum TOTAL_AMOUNT_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/aml/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `aml_alert_conversion` | `alerts_to_case, alerts` | the share of alerts that became a case, as a fraction (alerts_to_case / alerts); null when alerts is zero or either is missing | `aml_alert_conversion(CASES_FROM_ALERTS, ALERTS)` | `aml_alert_conversion(25, 100) = 0.25` |
| `aml_case_age_days` | `opened_date, as_of_date` | whole days a case has been open: as-of date minus opening date (negative when the as-of date is earlier); ISO dates or timestamps; null when either is missing or not a date | `aml_case_age_days(OPENED_AT, TODAY)` | `aml_case_age_days('2026-01-01', '2026-01-31') = 30` |
| `aml_amount_usd` | `amount, rate` | an amount at a supplied rate: amount times rate; null when either is missing | `aml_amount_usd(AMOUNT, RATE)` | `aml_amount_usd(1000, 1.25) = 1250` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; alerts join to watch-list entries when `watchlists` is installed: `join aml-alert to watchlists.watchlist-entry on LIST_ENTRY_REF`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/aml/api/aml-customer/{id}      ->  /api/v1/views/aml-customer/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `aml_alert_review` | an alert with its score as supplied, its scenario and linked case | `aml-alert`, `aml-case` |
| `aml_case_status` | a case, its decisions and who made and checked them | `aml-case`, `aml-case-decision`, `aml-report` |
| `aml_customer_view` | a customer's rating as supplied and their accounts (masked) | `aml-customer`, `aml-account` |

## Landing page

`module.yaml` carries `landing: home:aml`. UI: pick `aml` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module aml`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module aml` says why. The framework reads `landing:` and checks it (conformance C17).
