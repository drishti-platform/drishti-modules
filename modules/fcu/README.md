---
module: fcu
title: Financial crime unit
domain: fcu
version: 0.1.3
summary: Investigations, subjects, evidence, link analysis, decisions and regulator reporting of a financial crime unit
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fcu

The case-management view of a financial crime unit: investigations that may start from an AML case or a fraud alert, their subjects, the supplied links between them (the link graph), evidence with hashes and custody, tasks, four-eyes decisions and regulator reports. **Drishti shows, explains and routes; it never scores or concludes.**

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of investigation data kinds with a lens, a Home and BI models. Subjects and the links between them form a graph the framework's entity-link view draws: each link is a row an analyst or a source supplied, with its type and strength as supplied. Evidence rows hold a hash and a storage reference, never the item. Decisions and reports carry maker and checker. A matter can point at an `aml` case or a `fraud` alert by id; subjects can point at a reference_data party or a watch-list entry (all optional).

## Safety rules

- **Links, strengths and loss estimates are as supplied.** The module shows the graph; it does not infer, score or conclude.
- **Decisions use four eyes** and **reports have a preparer and a different approver** (checked by `verify`).
- **Personal data is masked by default** and row rules limit a reader to their region.
- **Every view is audited** (`audit: every-view` on every contract of the unit's matters).
- **Evidence is a reference**: hash, custodian and storage reference; never the item.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `fcu`, domain `fcu`: `fcu-investigation`, `fcu-subject`, `fcu-entity-link`, `fcu-evidence`, `fcu-task`, `fcu-decision`, `fcu-regulator-report` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/fcu/contracts/`, `sutras/`); personal fields carry `mask:`; audited kinds carry `audit: every-view` | built |
| Mnemonics | `FCUIN`, `FCUSB`, `FCULK`, `FCUEV`, `FCUTK`, `FCUDC`, `FCURG` | built |
| Lake | the named lake form `lakes/fcu.yaml`; the delta connector `fcu_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/fcu/<kind>/<kind>.<date>.jsonl.gz`), 279 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/fcu.yaml`; Home `fcu` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/fcu/`; models "Matter board", "Subjects and links", "Workflow" | built |
| Pivot presets | `FCUTYP` matters by type and status, `FCULNK` links by type, `FCUREP` reports by type and status | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `fcu` (`cli/fcu_cli.py`) | built |
| Calc functions | `fcu_days_to_due`, `fcu_open_age_days`, `fcu_hash_matches` (Java `FunctionProvider` in `java/fcu/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `FCUIN`, `FCUSB`, `FCULK`, `FCUEV`, `FCUTK`, `FCUDC`, `FCURG` |
| Pivot words | `FCUTYP`, `FCULNK`, `FCUREP` |
| CLI group | `python tools/drishti.py fcu <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/fcu/api/<kind>/{id}` |
| Calc functions | `fcu_days_to_due`, `fcu_open_age_days`, `fcu_hash_matches` |
| GenUI / MCP tools | `fcu_matter_view`, `fcu_link_graph`, `fcu_report_status` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `fcu_days_to_due` | `due_date, as_of_date` | whole days until a due date: due date minus as-of date (negative when past); null when either is missing or not a date | `fcu_days_to_due(DUE_DATE, TODAY)` | `fcu_days_to_due('2026-03-31', '2026-03-01') = 30` |
| `fcu_open_age_days` | `opened_on, as_of_date` | whole days a matter has been open: as-of date minus opening date; null when either is missing or not a date | `fcu_open_age_days(OPENED_ON, TODAY)` | `fcu_open_age_days('2026-01-01', '2026-02-01') = 31` |
| `fcu_hash_matches` | `stored_sha256, supplied_sha256` | true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank | `fcu_hash_matches(SHA256, CHECK_SHA256)` | `fcu_hash_matches('ABCDEF0123', 'abcdef0123') = true` |

| Tool | What | Kinds |
|---|---|---|
| `fcu_matter_view` | a matter with its subjects, tasks and decisions (masked) | `fcu-investigation`, `fcu-subject`, `fcu-task`, `fcu-decision` |
| `fcu_link_graph` | the supplied links around a subject | `fcu-subject`, `fcu-entity-link` |
| `fcu_report_status` | regulator reports and their deadlines | `fcu-regulator-report` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `aml` (the case a matter came from), `fraud` (the alert), `reference_data` (a subject's party), `watchlists` (listed identifiers); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The unit's case-management and evidence systems, and the regulator-filing log (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): fcu-investigation 18; fcu-subject 62; fcu-entity-link 57; fcu-evidence 47; fcu-task 38; fcu-decision 42; fcu-regulator-report 15. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/fcu/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:fcu` (the Financial crime unit Home). `module fcu` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
