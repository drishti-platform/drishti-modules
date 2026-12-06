---
module: limits
title: Limits
domain: limits
version: 0.1.0
summary: A limit on any measure at any scope: utilisation, headroom and breaches, with four-eyes limit requests
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# limits

A limit on any measure at any scope: the scope tree, the limit definitions, the daily utilisation and headroom, the breaches and the requests to change or exceed a limit. **The module does not measure anything.** The measured value, the utilisation and the status come from the system that measures; the module shows them against the limit, explains them and routes the follow-up.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of five kinds with a lens, a Home and BI models, for any domain with measures (market risk, credit exposure, liquidity, concentration). A limit names the measure as the measuring system names it, so the module is not tied to one risk type. Utilisation and headroom are shown as supplied; `lim_utilisation` and `lim_headroom` (calc) reproduce them as plain arithmetic for a check. A limit request has a requester and a different approver.

## Safety rules

- **Measures are as supplied.** The module compares a supplied value with a limit; it never measures.
- **Limit requests use four eyes:** requester and approver differ (checked by `verify`; the approval goes through the framework's Approvals queue).
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `limits`, domain `limits`: `limit-scope`, `limit-definition`, `limit-utilisation`, `limit-breach`, `limit-request` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/limits/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `LMTSC`, `LMTDF`, `LMTUT`, `LMTBR`, `LMTRQ` | built |
| Lake | the named lake form `lakes/limits.yaml`; the delta connector `limits-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/limits/<kind>/<kind>.<date>.jsonl.gz`), 334 rows, seeded generator `tools/gen_limits_sample.py` | built |
| Lens and Home | lens `lenses/limits.yaml`; Home `limits` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/limits/`; models "Limit usage", "Breach follow-up", "Limit set" | built |
| Pivot presets | `LMTUTP` utilisation by limit and status, `LMTBRP` breaches by owner and status, `LMTDFP` limits by scope type | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `limits` (`cli/limits_cli.py`) | built |
| Calc functions | `lim_utilisation`, `lim_headroom`, `lim_percent_over` (Java `FunctionProvider` in `java/limits/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `LMTSC`, `LMTDF`, `LMTUT`, `LMTBR`, `LMTRQ` | `LMTSC LSC-FIRM-ALL` |
| Pivot words | `LMTUTP`, `LMTBRP`, `LMTDFP` | `LMTUTP BY LIMIT_ID` |
| CLI group (`cli:` in `module.yaml`) | `limits kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py limits verify` |
| Calc functions | `lim_utilisation`, `lim_headroom`, `lim_percent_over` | `lim_utilisation(MEASURE_VALUE, LIMIT_VALUE)` |
| API (console proxy) | `GET /m/limits/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/limits/api/limit-scope/LSC-FIRM-ALL` |
| GenUI / MCP tools | `limit_status`, `limit_breaches`, `limit_requests` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `lim_utilisation` | `measure, limit` | measure over limit, as a fraction; null when the limit is zero or either is missing | `lim_utilisation(MEASURE_VALUE, LIMIT_VALUE)` | `lim_utilisation(75, 100) = 0.75` |
| `lim_headroom` | `measure, limit` | limit minus measure (negative when over); null when either is missing | `lim_headroom(MEASURE_VALUE, LIMIT_VALUE)` | `lim_headroom(75, 100) = 25` |
| `lim_percent_over` | `measure, limit` | excess of measure over limit in percent of the limit; 0 when not over; null when the limit is zero or either is missing | `lim_percent_over(MEASURE_VALUE, LIMIT_VALUE)` | `lim_percent_over(120, 100) = 20` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `geography` (the joins on shared keys; without it they are off and the rest works).

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_limits_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The measuring systems (risk, exposure, liquidity, concentration) and the limit-management system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): limit-scope 24; limit-definition 48; limit-utilisation 240; limit-breach 11; limit-request 11. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/limits/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:limits` (the Limits Home). `module limits` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
