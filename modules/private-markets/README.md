---
module: private-markets
title: Private markets
domain: pmarkets
version: 0.1.0
summary: Funds, commitments, capital calls, distributions and reported NAV and fair values of private-markets investments, as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private-markets

Private funds and the commitments to them, capital calls and distributions, the NAVs and fair values general partners report, and fund multiples. **The module does not value anything.** Reported NAV, fair value, TVPI, DPI, RVPI and IRR are as the general partner or administrator reported them; the module shows, explains and routes.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of seven kinds with a lens, a Home and BI models. A reader moves from a fund to the commitments to it, from a commitment to its calls, distributions and reported NAVs (with how stale each is), and from a fund to its portfolio companies and reported multiples. `pm_unfunded` and `pm_dpi` (calc) reproduce a simple ratio for a check against the reported figure.

## Safety rules

- **Everything is as reported.** The module does not value, mark or compute NAV, multiples or IRR.
- **Stale means stale:** a NAV shows how many days after the quarter-end it arrived.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `private-markets`, domain `pmarkets`: `pm-fund`, `pm-commitment`, `pm-capital-call`, `pm-distribution`, `pm-nav-report`, `pm-portfolio-company`, `pm-performance` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/private-markets/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `PMKFD`, `PMKCM`, `PMKCC`, `PMKDS`, `PMKNV`, `PMKPC`, `PMKPF` | built |
| Lake | the named lake form `lakes/pmarkets.yaml`; the delta connector `private-markets-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/pmarkets/<kind>/<kind>.<date>.jsonl.gz`), 199 rows, seeded generator `tools/gen_private_markets_sample.py` | built |
| Lens and Home | lens `lenses/private-markets.yaml`; Home `pmarkets` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/pmarkets/`; models "Commitment review", "Calls and distributions", "Reported value" | built |
| Pivot presets | `PMKCCP` calls by purpose and status, `PMKPCP` companies by sector and status, `PMKNVP` reported navs by status | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `private-markets` (`cli/private_markets_cli.py`) | built |
| Calc functions | `pm_unfunded`, `pm_dpi`, `pm_days_stale` (Java `FunctionProvider` in `java/private-markets/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `PMKFD`, `PMKCM`, `PMKCC`, `PMKDS`, `PMKNV`, `PMKPC`, `PMKPF` | `PMKFD PFD-0001` |
| Pivot words | `PMKCCP`, `PMKPCP`, `PMKNVP` | `PMKCCP BY PURPOSE` |
| CLI group (`cli:` in `module.yaml`) | `private-markets kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py private-markets verify` |
| Calc functions | `pm_unfunded`, `pm_dpi`, `pm_days_stale` | `pm_unfunded(COMMITTED_USD, CALLED_USD)` |
| API (console proxy) | `GET /m/private-markets/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/private-markets/api/pm-fund/PFD-0001` |
| GenUI / MCP tools | `pm_commitment_view`, `pm_fund_view`, `pm_calls_due` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pm_unfunded` | `committed, called` | committed minus called (a check on the reported unfunded amount); null when either is missing | `pm_unfunded(COMMITTED_USD, CALLED_USD)` | `pm_unfunded(100, 60) = 40` |
| `pm_dpi` | `distributions, paid_in` | distributions over paid-in capital; null when paid-in is zero or either is missing | `pm_dpi(DISTRIBUTED_USD, PAID_IN_USD)` | `pm_dpi(45, 60) = 0.75` |
| `pm_days_stale` | `report_date, received_on` | days between the quarter-end (report date) and receipt: received date minus report date; null when either is missing or not a date | `pm_days_stale(REPORT_DATE, RECEIVED_ON)` | `pm_days_stale('2025-12-31', '2026-02-14') = 45` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `geography` (country joins), `reference-data` (general partners and investors as parties), `market-data` (FX); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_private_markets_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The administrator's and general partners' reports, the investor's commitment ledger (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): pm-fund 16; pm-commitment 32; pm-capital-call 37; pm-distribution 10; pm-nav-report 16; pm-portfolio-company 80; pm-performance 8. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/private-markets/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:pmarkets` (the Private markets Home). `module private-markets` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
