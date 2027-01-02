---
module: public_finance
title: Public finance
domain: public_finance
version: 0.1.3
summary: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public_finance

Government **budgets, spending, debt and procurement awards** from open-government sources, with maps and one lens beside the World lens.
Shell module. Public data.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

What governments publish: budget lines by function, spending and award records, and debt outstanding. Drishti adds up and compares
(spend by agency and year, awards by supplier and region, debt by instrument). It does not forecast budgets, model fiscal policy or
rate sovereigns: **every figure is as published**, with its source, period and currency. Awardee names are those published in the public record
and are organisations; the module does not match them to other parties by fuzzy logic.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `public_finance`, domain `public_finance`: `pf-jurisdiction`, `budget-line`, `spending`, `debt`, `award` |
| Mnemonics | `PFJU`, `PFBL`, `PFSP`, `PFDB`, `PFAW` |
| Lens and home | lens `Public finance`; home `public_finance` (landing): budget by function, spending trend, debt, awards map |
| BI | model `public_finance` in `tables/public_finance/` |
| Map boards | awards and spending by country, state or province (admin-1) |
| Refresh scripts | one per source (see the DATA_GUIDE) |
| Console parts | menu, landing, knowledge pages and glossary (appropriation, outlay, obligation, award, function code, debt held by the public) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps, grid and charts.
- **Required:** none. **Optional:** `economics` (GDP beside debt and spending: a link on `COUNTRY_ISO2` and year); `geography` (country, admin-1, city for maps and place of performance).
- **Use:** **Shell** (alone). Sits beside the World lens of `economics`.

## Data sources

| Source | Gives | Licence (check the source's current terms) |
|---|---|---|
| USAspending.gov | US federal awards and spending | US government data, open (re-check) |
| US Treasury Fiscal Data | US debt to the penny, outstanding by security type | US government data, open (re-check) |
| Open Canada proactive disclosure | Canadian federal contracts | Open Government Licence - Canada (re-check) |
| TED (EU tenders) | EU public procurement notices and awards | open reuse with attribution (re-check) |
| Seeded generator | synthetic budget lines for jurisdictions with no loaded source | synthetic |

IMF fiscal data is **not used** (it is internal-only elsewhere in Drishti). Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `public_finance-<version>.dmod`; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built** (packs into a .dmod) |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built** |
| Real refresh scripts | not started (audit first) |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `PFJU`, `PFBL`, `PFSP`, `PFDB`, `PFAW` |
| CLI group | `python tools/drishti.py public_finance <command>`: `kinds`, `lookup`, `build`, `verify` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Landing page

`landing: home:public_finance   # budget, spending, debt, awards map`. `module public_finance` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| Unreleased | The kind `jurisdiction` is now `pf-jurisdiction`, so the module loads beside the framework's world-economy pack, which keeps `jurisdiction`. The command `PFJU`, the field `JURISDICTION_ID`, the `PF-J-` ids and the lake table `public_finance.jurisdiction` are unchanged; a site setting, saved view or link that names the kind `jurisdiction` for this module must be changed to `pf-jurisdiction`. |
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
