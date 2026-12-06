---
module: workforce
title: Workforce
domain: workforce
version: 0.1.0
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

> **Status: built as code, not released.** Version `0.1.0`: documents and code are written, packaged and checked by conformance C1 to C15 (all pass); nothing is tested against a running server and the Home panels are unverified. Items marked planned below are still to do.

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
| Mnemonics | `WFOU`, `WFHC`, `WFMV`, `WFAB`, `WFPB` (planned) |
| Hierarchy | the organisation tree (`org-unit.PARENT_UNIT_ID`) as the drill path of every table; level names from config |
| Row rules | planned: a manager sees only the units below their own (`ORG_UNIT_ID` rule) |
| Lens and home | lens `Workforce`; home `workforce-overview` (landing): headcount by unit, joiners and leavers, absence, band mix |
| BI | model `workforce` in `bi/tables/workforce/` |
| Console parts | menu, landing, knowledge pages and glossary (headcount, FTE, attrition, band, absence rate) |
| Engines | none |

## Dependencies

- **Framework:** the pinned SDK; the delta connector; Elements grid, tree and charts. Row rules and tag masks are framework capabilities (the
  module uses them where present and says so where absent).
- **Required:** none. **Optional:** `geography` (work-location country and admin-1 for a map); `reference-data` (the legal entity of a unit).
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
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Maven project, `module.yaml` (landing, commands), pack, contracts, Sutras, generator, sample JSONL, lake file | **built (packs into a .dmod; conformance C1-C15 pass)** |
| BI tables and model, lens, Home, console plugin, glossary and Knowledge page, CLI group | **built (declared; not run against a server)** |
| Row rules and tag masks | wait for the framework (declared, not enforced) |

<!-- commands:begin -->
## Commands

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `WFOU` | `org-unit` | Organisation unit: A unit of the organisation tree. |
| `WFHC` | `headcount` | Headcount: One person (pseudonymous) on one month end. |
| `WFMV` | `movement` | Movement: A join, leave, transfer or promotion. |
| `WFAB` | `absence` | Absence: A period of absence (coarse type only, no medical detail). |
| `WFPB` | `pay-band` | Pay band: A pay band limits table (policy, not a person pay). |
| `WRK` | pack | the pack overview |

Examples: `WFOU`, `WFHC where JOB_FAMILY = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py workforce kinds
python tools/drishti.py workforce lookup org-unit <id>
python tools/drishti.py workforce verify
python tools/drishti.py workforce build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join org-unit to workforce.headcount on ORG_UNIT_ID` where a link exists.
- Pivot: the BI model `workforce` (`bi/tables/workforce/`) gives sums and counts such as `Organisation unit · Units`, `Headcount · Headcount`, `Movement · Movements`, `Absence · Absence days`, `Pay band · Bands`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `workforce`). Its data is read through the framework's `GET /api/v1/search?q=WFOU` and `GET /api/v1/views/org-unit/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:workforce-overview   # headcount and movement`. `module workforce` and the UI switcher open it, respecting activation and entitlements.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it.
