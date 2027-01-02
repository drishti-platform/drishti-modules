---
module: aml
title: Anti-money laundering
domain: aml
version: 0.1.5
summary: Transaction monitoring data, alerts, cases, customer risk ratings and the SAR/STR workflow; scores and alerts are shown as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# aml

Transaction monitoring data, alerts, cases, customer risk ratings and the suspicious-activity reporting workflow of an anti-money-laundering function. **Drishti shows, explains and routes; it never scores.** Every score, alert and rating is as the monitoring engine or the bank's own rules over supplied data produced it.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of AML data kinds with a lens, a Home and BI models: customers and accounts, transactions, alerts with their engine scores, cases, case decisions with four-eyes fields, and SAR/STR reports with their filing state. A site binds its monitoring engine's output and its case system to these kinds. The module links an alert to the watch-list entry the engine matched (kind `watchlist-entry` of the `watchlists` module, by supplied key) and a customer to the reference_data party; both are optional.

## Safety rules

- **Scores, alerts and ratings are as supplied.** The module shows, explains and routes them; it does not score, rate or decide.
- **Case decisions use four eyes:** a decision has a maker and a different checker; a report has a preparer and a different approver (contract fields, checked by `verify`; the approval itself goes through the framework's Approvals queue).
- **Personal data is masked by default** (`mask:` in the contracts, `drishti.security.redact` at the site) and row rules limit a reader to their region.
- **Every view is audited** (`audit: every-view` on the customer, account, transaction, alert, case, decision and report contracts).
- **Synthetic data only** is committed: fictitious names, invented amounts.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `aml`, domain `aml`: `aml-customer`, `aml-account`, `aml-transaction`, `aml-alert`, `aml-case`, `aml-case-decision`, `aml-report` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/aml/contracts/`, `sutras/`); personal fields carry `mask:`; audited kinds carry `audit: every-view` | built |
| Mnemonics | `AMLCU`, `AMLAC`, `AMLTX`, `AMLAL`, `AMLCS`, `AMLDC`, `AMLRP` | built |
| Lake | the named lake form `lakes/aml.yaml`; the delta connector `aml_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/aml/<kind>/<kind>.<date>.jsonl.gz`), 1,568 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/aml.yaml`; Home `aml` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/aml/`; models "Alert review", "Case board", "Transaction mix", "Decision and report flow" | built |
| Pivot presets | `AMLSCN` alerts by scenario and severity, `AMLBRD` cases by status and region, `AMLFLW` transaction value by type and channel | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `aml` (`cli/aml_cli.py`) | built |
| Calc functions | `aml_alert_conversion`, `aml_case_age_days`, `aml_amount_usd` (Java `FunctionProvider` in `java/aml/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `AMLCU`, `AMLAC`, `AMLTX`, `AMLAL`, `AMLCS`, `AMLDC`, `AMLRP` |
| Pivot words | `AMLSCN`, `AMLBRD`, `AMLFLW` |
| CLI group | `python tools/drishti.py aml <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/aml/api/<kind>/{id}` |
| Calc functions | `aml_alert_conversion`, `aml_case_age_days`, `aml_amount_usd` |
| GenUI / MCP tools | `aml_alert_review`, `aml_case_status`, `aml_customer_view` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `aml_alert_conversion` | `alerts_to_case, alerts` | the share of alerts that became a case, as a fraction (alerts_to_case / alerts); null when alerts is zero or either is missing | `aml_alert_conversion(CASES_FROM_ALERTS, ALERTS)` | `aml_alert_conversion(25, 100) = 0.25` |
| `aml_case_age_days` | `opened_date, as_of_date` | whole days a case has been open: as-of date minus opening date (negative when the as-of date is earlier); ISO dates or timestamps; null when either is missing or not a date | `aml_case_age_days(OPENED_AT, TODAY)` | `aml_case_age_days('2026-01-01', '2026-01-31') = 30` |
| `aml_amount_usd` | `amount, rate` | an amount at a supplied rate: amount times rate; null when either is missing | `aml_amount_usd(AMOUNT, RATE)` | `aml_amount_usd(1000, 1.25) = 1250` |

| Tool | What | Kinds |
|---|---|---|
| `aml_alert_review` | an alert with its score as supplied, its scenario and linked case | `aml-alert`, `aml-case` |
| `aml_case_status` | a case, its decisions and who made and checked them | `aml-case`, `aml-case-decision`, `aml-report` |
| `aml_customer_view` | a customer's rating as supplied and their accounts (masked) | `aml-customer`, `aml-account` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference_data` (a customer's party), `watchlists` (the entry an alert matched), `geography` (country joins); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The bank's monitoring engine, core banking and case system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): aml-customer 120; aml-account 236; aml-transaction 988; aml-alert 136; aml-case 24; aml-case-decision 58; aml-report 6. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/aml/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:aml` (the Anti-money laundering Home). `module aml` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.5 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.4 | The report sample is dated on business days, so it opens as of the business day. |
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
