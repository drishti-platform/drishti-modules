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

> **Status: planned (documents only).** Version `0.1.0` is the target of the first build.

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
| Maven project, `module.yaml`, pack, contracts, generator, sample JSONL | planned (code step of batch 2) |
| BI, lens, home, console parts | planned (code step of batch 2) |
| Real refresh scripts | not started (audit first) |

## Landing page (planned; framework support comes in i9f)

`landing: home:public-finance-overview   # budget, spending, debt, awards map`. `module public-finance` and the UI switcher open it, respecting activation and entitlements.
