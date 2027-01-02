---
module: workforce
title: Workforce
domain: workforce
version: 0.1.3
summary: "Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# workforce

Headcount, organisation, joiners and leavers, absence and pay bands, as **aggregations of what HR supplies**, with an organisation
hierarchy and row rules. Shell module. **Synthetic data only** until tag masks exist.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

An organisation tree and a monthly headcount snapshot, with movement events (join, leave, transfer) and absence records. Drishti adds
up and compares: headcount and FTE by unit, attrition (leavers over average headcount, a plain ratio of supplied counts), absence days per
head, pay-band distribution. It does not predict attrition, rate people or model pay.

**Privacy by design:** the module holds **no names, no dates of birth, no national ids, no addresses and no salary amounts per person**.
People are a pseudonymous `EMPLOYEE_KEY`; age is a band; pay is a band id. Until the framework's tag masks and per-column rules exist,
the repository and the demos contain only synthetic data and real data must not be loaded.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `workforce`, domain `workforce`: `org-unit`, `headcount`, `movement`, `absence`, `pay-band` |
| Mnemonics | `WFOU`, `WFHC`, `WFMV`, `WFAB`, `WFPB` |
| Hierarchy | the organisation tree (`org-unit.PARENT_UNIT_ID`) as the drill path of every table; level names from config |
| Row rules | planned: a manager sees only the units below their own (`ORG_UNIT_ID` rule) |
| Lens and home | lens `Workforce`; home `workforce` (landing): headcount by unit, joiners and leavers, absence, band mix |
| BI | model `workforce` in `tables/workforce/` |
| Console parts | menu, landing, knowledge pages and glossary (headcount, FTE, attrition, band, absence rate) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements grid, tree and charts. Row rules and tag masks are framework capabilities (the
  module uses them where present and says so where absent).
- **Required:** none. **Optional:** `geography` (work-location country and admin-1 for a map); `reference_data` (the legal entity of a unit).
- **Use:** **Shell** (alone).

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Seeded generator | synthetic organisation, people, movements, absence | synthetic |
| Customer HR export (later) | the same layout | **not allowed until masks exist**; customer data is never committed |

No public data; nothing internal-only. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `workforce-<version>.dmod`; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built** (packs into a .dmod) |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built** |
| Row rules and tag masks | wait for the framework (declared, not enforced) |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `WFOU`, `WFHC`, `WFMV`, `WFAB`, `WFPB` |
| CLI group | `python tools/drishti.py workforce <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page

`landing: home:workforce   # headcount and movement`. `module workforce` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.1 | The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
