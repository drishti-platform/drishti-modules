<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public_finance: guide

> **Status.** The command words, the CLI group and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables.

## 1. Prepare your environment

A Drishti install, a running server, a lake section, and (for refresh) network access to the public portals:

```ini
[lake.pubfin]
root = ${site.dir}/lakes/pubfin
```

## 2. Install

**UI:** Admin, Modules, Available, `public_finance`, Install. **CLI:**

```
python tools/drishti.py module add public_finance-0.1.0.dmod --reason "add public_finance"
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, public_finance, Roles); users activate it. All data is public, so a broad role is fine.

## 4. Configure through the app's `.ini`

```ini
[module.public_finance]
enabled       = true
lake          = lake.pubfin
sources       = usaspending,fiscal-data,open-canada,ted   # which refresh sources are enabled
award-min-amount = 100000        # awards below this (in the award currency) are not loaded
award-years   = 2023-2026
```

## 5. Load the data

```
python tools/drishti.py public_finance verify                                  # keys present and unique, business_date and source set, against the contracts
python tools/drishti.py public_finance build --lake <name or folder>           # the module's test data -> Delta tables public_finance.<kind>
python tools/drishti.py public_finance build --lake <name or folder> --as-of 2026-12-01   # the date when a file name carries none
```

The test data is JSONL under `data/testdata/public_finance/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, written by `tools/generate_data.py` (seeded; the same seed gives the same files).
`build` writes the Delta tables partitioned by `business_date`. Your own data goes in the same layout (one JSONL file per kind and date). The lake is the
one you name (declared in your `.ini`, or a folder); the module names no folder.

## 6. Use it

**UI.** Open the Public finance home: pick a jurisdiction and fiscal year; see the budget by function, the spending trend, debt by instrument and
the awards on the map (by admin-1). Click an agency or an awardee for its records.

**CLI:**

```
python tools/drishti.py cmd PFAW --filter "JURISDICTION_ID=US-FED,AWARD_YEAR=2025,AMOUNT>10000000"
python tools/drishti.py cmd PFDB --filter "JURISDICTION_ID=US-FED" --date 2026-12-01
```

**Rachana (planned):** `join award to geography.admin1 on ADMIN1_ISO`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Public finance home (landing) | budget, spending, debt, awards map |
| Award explorer | pivot of awards by agency, awardee, class, place and year |
| Debt monitor | outstanding debt by instrument over time |

## 8. Troubleshooting

"No budget lines for jurisdiction X, year Y" means none were loaded: the message names the source that would supply them. Amounts in different
currencies are never added together silently; the grid groups by currency unless a supplied rate kind is bound (this module has none).

## COMMANDS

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
python tools/drishti.py public_finance kinds
python tools/drishti.py public_finance lookup jurisdiction <id>
python tools/drishti.py public_finance verify
python tools/drishti.py public_finance build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join jurisdiction to public_finance.budget-line on JURISDICTION_ID` where a link exists.
- Pivot: the BI model `public_finance` (`bi/tables/public_finance/`) gives sums and counts such as `Jurisdiction · Jurisdictions`, `Budget line · Budget amount`, `Spending · Obligated`, `Debt · Outstanding`, `Award · Awarded`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `public_finance`). Its data is read through the framework's `GET /api/v1/search?q=PFJU` and `GET /api/v1/views/jurisdiction/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:public_finance`. UI: module switcher. CLI: `module public_finance`. If not installed, not entitled or not activated, the reason is given.
