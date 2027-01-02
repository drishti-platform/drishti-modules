---
module: compliance_controls
title: Compliance controls
domain: compliance
version: 0.1.3
summary: Obligations, controls, control tests, attestations, findings and evidence references
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# compliance_controls

Obligations and the controls that meet them, the tests of those controls, the owners' attestations, the findings that come out and the evidence they rest on. **The module does not assess compliance.** Test results, risk levels and attestation statements are as the testers and owners supplied them; the module shows, explains and routes.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models. A reader moves from an obligation to the controls that meet it, from a control to its tests, attestations and findings, and from a test to its evidence reference. Tests and attestations have a second person (reviewer, acceptor). Findings are the rows the framework's issue lifecycle (assign, due date, close) will manage; until that capability lands the module shows their status as supplied. The module works for the financial-crime modules too: an `aml` or `fcu` control can be an obligation's control here.

## Safety rules

- **Results and statements are as supplied.** The module does not assess or conclude.
- **A test is reviewed, and an attestation accepted, by a second person** (checked by `verify`).
- **Evidence is a reference:** type, storage reference and hash; never the item.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `compliance_controls`, domain `compliance`: `cc-obligation`, `cc-control`, `cc-test`, `cc-finding`, `cc-attestation`, `cc-evidence` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/compliance_controls/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `CMPOB`, `CMPCT`, `CMPTS`, `CMPFN`, `CMPAT`, `CMPEV` | built |
| Lake | the named lake form `lakes/compliance.yaml`; the delta connector `compliance_controls_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/compliance/<kind>/<kind>.<date>.jsonl.gz`), 217 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/compliance_controls.yaml`; Home `compliance_controls` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/compliance/`; models "Control library", "Testing review", "Findings and attestations" | built |
| Pivot presets | `CMPTSP` tests by result, `CMPFNP` findings by severity and status, `CMPCTP` controls by type and risk level | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `compliance_controls` (`cli/compliance_controls_cli.py`) | built |
| Calc functions | `cc_exception_rate`, `cc_days_overdue`, `cc_hash_matches` (Java `FunctionProvider` in `java/compliance_controls/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CMPOB`, `CMPCT`, `CMPTS`, `CMPFN`, `CMPAT`, `CMPEV` |
| Pivot words | `CMPTSP`, `CMPFNP`, `CMPCTP` |
| CLI group | `python tools/drishti.py compliance_controls <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/compliance_controls/api/<kind>/{id}` |
| Calc functions | `cc_exception_rate`, `cc_days_overdue`, `cc_hash_matches` |
| GenUI / MCP tools | `compliance_control_view`, `compliance_obligations`, `compliance_evidence` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `cc_exception_rate` | `exceptions, sample` | exceptions over sample, as a fraction; null when the sample is zero or either is missing | `cc_exception_rate(EXCEPTIONS_FOUND, SAMPLE_SIZE)` | `cc_exception_rate(3, 60) = 0.05` |
| `cc_days_overdue` | `due_date, as_of_date` | whole days past a due date: as-of date minus due date, 0 when not yet due; null when either is missing or not a date | `cc_days_overdue(DUE_DATE, TODAY)` | `cc_days_overdue('2026-03-01', '2026-03-11') = 10` |
| `cc_hash_matches` | `stored_sha256, supplied_sha256` | true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank | `cc_hash_matches(SHA256, CHECK_SHA256)` | `cc_hash_matches('ABCDEF0123', 'abcdef0123') = true` |

| Tool | What | Kinds |
|---|---|---|
| `compliance_control_view` | a control with its tests, findings and attestations | `cc-control`, `cc-test`, `cc-finding`, `cc-attestation` |
| `compliance_obligations` | obligations and the controls that meet them | `cc-obligation`, `cc-control` |
| `compliance_evidence` | evidence references of a test | `cc-evidence` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `aml`, `fcu` (their controls can be listed here as controls of obligations); without them nothing is lost.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The GRC (governance, risk and compliance) tool, the testing workbooks and the evidence vault (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): cc-obligation 30; cc-control 60; cc-test 53; cc-finding 14; cc-attestation 22; cc-evidence 38. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/compliance_controls/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:compliance_controls` (the Compliance controls Home). `module compliance_controls` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
