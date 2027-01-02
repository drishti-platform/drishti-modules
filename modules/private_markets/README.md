---
module: private_markets
title: Private markets
domain: pmarkets
version: 0.1.5
summary: Funds, commitments, capital calls, distributions and reported NAV and fair values of private markets investments, as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private_markets

Private funds and the commitments to them, capital calls and distributions, the NAVs and fair values general partners report, and fund multiples. **The module does not value anything.** Reported NAV, fair value, TVPI, DPI, RVPI and IRR are as the general partner or administrator reported them; the module shows, explains and routes.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of seven kinds with a lens, a Home and BI models. A reader moves from a fund to the commitments to it, from a commitment to its calls, distributions and reported NAVs (with how stale each is), and from a fund to its portfolio companies and reported multiples. `pm_unfunded` and `pm_dpi` (calc) reproduce a simple ratio for a check against the reported figure.

## Safety rules

- **Everything is as reported.** The module does not value, mark or compute NAV, multiples or IRR.
- **Stale means stale:** a NAV shows how many days after the quarter-end it arrived.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `private_markets`, domain `pmarkets`: `pm-fund`, `pm-commitment`, `pm-capital-call`, `pm-distribution`, `pm-nav-report`, `pm-portfolio-company`, `pm-performance` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/private_markets/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `PMKFD`, `PMKCM`, `PMKCC`, `PMKDS`, `PMKNV`, `PMKPC`, `PMKPF` | built |
| Lake | the named lake form `lakes/pmarkets.yaml`; the delta connector `private_markets_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/pmarkets/<kind>/<kind>.<date>.jsonl.gz`), 215 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/private_markets.yaml`; Home `private_markets` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/pmarkets/`; models "Commitment review", "Calls and distributions", "Reported value" | built |
| Pivot presets | `PMKCCP` calls by purpose and status, `PMKPCP` companies by sector and status, `PMKNVP` reported navs by status | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `private_markets` (`cli/private_markets_cli.py`) | built |
| Calc functions | `pm_unfunded`, `pm_dpi`, `pm_days_stale` (Java `FunctionProvider` in `java/private_markets/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `PMKFD`, `PMKCM`, `PMKCC`, `PMKDS`, `PMKNV`, `PMKPC`, `PMKPF` |
| Pivot words | `PMKCCP`, `PMKPCP`, `PMKNVP` |
| CLI group | `python tools/drishti.py private_markets <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/private_markets/api/<kind>/{id}` |
| Calc functions | `pm_unfunded`, `pm_dpi`, `pm_days_stale` |
| GenUI / MCP tools | `pm_commitment_view`, `pm_fund_view`, `pm_calls_due` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pm_unfunded` | `committed, called` | committed minus called (a check on the reported unfunded amount); null when either is missing | `pm_unfunded(COMMITTED_USD, CALLED_USD)` | `pm_unfunded(100, 60) = 40` |
| `pm_dpi` | `distributions, paid_in` | distributions over paid-in capital; null when paid-in is zero or either is missing | `pm_dpi(DISTRIBUTED_USD, PAID_IN_USD)` | `pm_dpi(45, 60) = 0.75` |
| `pm_days_stale` | `report_date, received_on` | days between the quarter-end (report date) and receipt: received date minus report date; null when either is missing or not a date | `pm_days_stale(REPORT_DATE, RECEIVED_ON)` | `pm_days_stale('2025-12-31', '2026-02-14') = 45` |

| Tool | What | Kinds |
|---|---|---|
| `pm_commitment_view` | a commitment with its calls, distributions and reported NAVs | `pm-commitment`, `pm-capital-call`, `pm-distribution`, `pm-nav-report` |
| `pm_fund_view` | a fund with its companies and reported multiples | `pm-fund`, `pm-portfolio-company`, `pm-performance` |
| `pm_calls_due` | capital calls due or overdue | `pm-capital-call` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `geography` (country joins), `reference_data` (general partners and investors as parties), `market_data` (FX); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The administrator's and general partners' reports, the investor's commitment ledger (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): pm-fund 16; pm-commitment 32; pm-capital-call 37; pm-distribution 10; pm-nav-report 16; pm-portfolio-company 80; pm-performance 24. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/private_markets/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:private_markets` (the Private markets Home). `module private_markets` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.5 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.4 | The fund performance sample is dated on business days, so it opens as of the business day. |
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
