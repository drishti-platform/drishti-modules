---
module: public-finance
title: Public finance
domain: public-finance
version: 0.1.0
summary: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public-finance

Government **budgets, spending, debt and procurement awards** from open-government sources, with maps and one lens beside the World lens.
Shell module. Public data.

> **Status: built as code, not released.** Version `0.1.0`: documents and code are written, packaged and checked by conformance C1 to C15 (all pass); nothing is tested against a running server and the Home panels are unverified. Items marked planned below are still to do.

## What it is

What governments publish: budget lines by function, spending and award records, and debt outstanding. Drishti adds up and compares
(spend by agency and year, awards by supplier and region, debt by instrument). It does not forecast budgets, model fiscal policy or
rate sovereigns: **every figure is as published**, with its source, period and currency. Awardee names are those published in the public record
and are organisations; the module does not match them to other parties by fuzzy logic.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `public-finance`, domain `public-finance`: `jurisdiction`, `budget-line`, `spending`, `debt`, `award` |
| Mnemonics | `PFJU`, `PFBL`, `PFSP`, `PFDB`, `PFAW` (planned) |
| Lens and home | lens `Public finance`; home `public-finance-overview` (landing): budget by function, spending trend, debt, awards map |
| BI | model `public-finance` in `bi/tables/public-finance/` |
| Map boards | awards and spending by country, state or province (admin-1) |
| Refresh scripts | one per source (see the DATA_GUIDE) |
| Console parts | menu, landing, knowledge pages and glossary (appropriation, outlay, obligation, award, function code, debt held by the public) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements maps, grid and charts.
- **Required:** none. **Optional:** `economics` (GDP beside debt and spending: a link on `COUNTRY_ISO2` and year); `geography` (country, admin-1, city for maps and place of performance).
- **Use:** **Shell** (alone). Sits beside the World lens of `economics`.

## Data sources

| Source | Gives | Licence (owner's understanding; re-check in the public-data audit) |
|---|---|---|
| USAspending.gov | US federal awards and spending | US government data, open (re-check) |
| US Treasury Fiscal Data | US debt to the penny, outstanding by security type | US government data, open (re-check) |
| Open Canada proactive disclosure | Canadian federal contracts | Open Government Licence - Canada (re-check) |
| TED (EU tenders) | EU public procurement notices and awards | open reuse with attribution (re-check) |
| Seeded generator | synthetic budget lines for jurisdictions with no loaded source | synthetic |

IMF fiscal data is **not used** (it is internal-only elsewhere in Drishti). Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `public-finance-<version>.dmod`; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Real refresh scripts | not started (audit first) |

<!-- commands:begin -->
## Commands

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `PFJU` | `jurisdiction` | Jurisdiction: A government whose finances are shown. |
| `PFBL` | `budget-line` | Budget line: A budget amount by function, year and type, as published. |
| `PFSP` | `spending` | Spending: Spending of an agency in a month, as published. |
| `PFDB` | `debt` | Debt: Debt outstanding of a jurisdiction by instrument at a date. |
| `PFAW` | `award` | Award: A procurement or grant award, one row per original and per modification. |
| `PFN` | pack | the pack overview |

Examples: `PFJU`, `PFBL where FISCAL_YEAR = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py public-finance kinds
python tools/drishti.py public-finance lookup jurisdiction <id>
python tools/drishti.py public-finance verify
python tools/drishti.py public-finance build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join jurisdiction to public-finance.budget-line on JURISDICTION_ID` where a link exists.
- Pivot: the BI model `public-finance` (`bi/tables/public-finance/`) gives sums and counts such as `Jurisdiction · Jurisdictions`, `Budget line · Budget amount`, `Spending · Obligated`, `Debt · Outstanding`, `Award · Awarded`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `public-finance`). Its data is read through the framework's `GET /api/v1/search?q=PFJU` and `GET /api/v1/views/jurisdiction/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:public-finance-overview   # budget, spending, debt, awards map`. `module public-finance` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it.
