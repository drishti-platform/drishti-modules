---
module: aml
title: Anti-money laundering
domain: aml
version: 0.1.0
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

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of AML data kinds with a lens, a Home and BI models: customers and accounts, transactions, alerts with their engine scores, cases, case decisions with four-eyes fields, and SAR/STR reports with their filing state. A site binds its monitoring engine's output and its case system to these kinds. The module links an alert to the watch-list entry the engine matched (kind `watchlist-entry` of the `watchlists` module, by supplied key) and a customer to the reference-data party; both are optional.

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
| Lake | the named lake form `lakes/aml.yaml`; the delta connector `aml-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/aml/<kind>/<kind>.<date>.jsonl.gz`), 1,627 rows, seeded generator `tools/gen_aml_sample.py` | built |
| Lens and Home | lens `lenses/aml.yaml`; Home `aml` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/aml/`; models "Alert review", "Case board", "Transaction mix", "Decision and report flow" | built |
| Pivot presets | `AMLSCN` alerts by scenario and severity, `AMLBRD` cases by status and region, `AMLFLW` transaction value by type and channel | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `aml` (`cli/aml_cli.py`) | built |
| Calc functions | `aml_alert_conversion`, `aml_case_age_days`, `aml_amount_usd` (Java `FunctionProvider` in `java/aml/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `AMLCU`, `AMLAC`, `AMLTX`, `AMLAL`, `AMLCS`, `AMLDC`, `AMLRP` | `AMLCU ACU-000001` |
| Pivot words | `AMLSCN`, `AMLBRD`, `AMLFLW` | `AMLSCN BY SCENARIO` |
| CLI group (`cli:` in `module.yaml`) | `aml kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py aml verify` |
| Calc functions | `aml_alert_conversion`, `aml_case_age_days`, `aml_amount_usd` | `aml_alert_conversion(CASES_FROM_ALERTS, ALERTS)` |
| API (console proxy) | `GET /m/aml/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/aml/api/aml-customer/ACU-000001` |
| GenUI / MCP tools | `aml_alert_review`, `aml_case_status`, `aml_customer_view` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `aml_alert_conversion` | `alerts_to_case, alerts` | the share of alerts that became a case, as a fraction (alerts_to_case / alerts); null when alerts is zero or either is missing | `aml_alert_conversion(CASES_FROM_ALERTS, ALERTS)` | `aml_alert_conversion(25, 100) = 0.25` |
| `aml_case_age_days` | `opened_date, as_of_date` | whole days a case has been open: as-of date minus opening date (negative when the as-of date is earlier); ISO dates or timestamps; null when either is missing or not a date | `aml_case_age_days(OPENED_AT, TODAY)` | `aml_case_age_days('2026-01-01', '2026-01-31') = 30` |
| `aml_amount_usd` | `amount, rate` | an amount at a supplied rate: amount times rate; null when either is missing | `aml_amount_usd(AMOUNT, RATE)` | `aml_amount_usd(1000, 1.25) = 1250` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference-data` (a customer's party), `watchlists` (the entry an alert matched), `geography` (country joins); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_aml_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The bank's monitoring engine, core banking and case system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): aml-customer 120; aml-account 236; aml-transaction 1,062; aml-alert 132; aml-case 24; aml-case-decision 52; aml-report 1. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/aml/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:aml` (the Anti-money laundering Home). `module aml` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
