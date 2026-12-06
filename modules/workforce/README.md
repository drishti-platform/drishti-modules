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

> **Status: planned (documents only).** Version `0.1.0` is the target of the first build.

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
| Maven project, `module.yaml`, pack, contracts, generator, sample JSONL | planned (code step of batch 2) |
| BI, lens, home, console parts | planned (code step of batch 2) |
| Row rules and tag masks | wait for the framework (declared, not enforced) |

## Landing page (planned; framework support comes in i9f)

`landing: home:workforce-overview   # headcount and movement`. `module workforce` and the UI switcher open it, respecting activation and entitlements.
