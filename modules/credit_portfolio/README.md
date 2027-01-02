---
module: credit_portfolio
title: Credit portfolio
domain: credit
version: 0.1.4
summary: "Loans, ratings, collateral, delinquency and provision inputs as supplied: obligors, facilities, balances, rating events, expected credit loss"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit_portfolio

The credit book as the credit systems supply it: obligors and their ratings, facilities, daily balances with arrears and stage, rating events, collateral, and the expected-credit-loss inputs and result. **The module does not rate, stage or model.** Ratings, stages, PD, LGD and ECL are as the rating and provisioning systems supplied them; the module shows, explains and routes.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models. A reader moves from an obligor to its facilities, from a facility to its balances, collateral and provision, and sees each figure with its source model. `ecl_check` and `credit_coverage` (calc) reproduce the product of EAD, PD and LGD or the coverage ratio as plain arithmetic for a check against the supplied figure. Names are masked for a reader without the `raw` permission.

## Safety rules

- **Ratings, stages, PD, LGD and ECL are as supplied.** The module shows them with the model that supplied them; it does not rate, stage or provision.
- **Names are masked by default** for readers without the `raw` permission.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `credit_portfolio`, domain `credit`: `credit-obligor`, `credit-facility`, `credit-balance`, `credit-rating-event`, `credit-provision`, `credit-collateral` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/credit_portfolio/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `CRPOB`, `CRPFC`, `CRPBL`, `CRPRT`, `CRPPV`, `CRPCL` | built |
| Lake | the named lake form `lakes/credit.yaml`; the delta connector `credit_portfolio_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/credit/<kind>/<kind>.<date>.jsonl.gz`), 1,222 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/credit_portfolio.yaml`; Home `credit_portfolio` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/credit/`; models "Portfolio balances", "Provision view", "Obligor mix" | built |
| Pivot presets | `CRPBLP` balances by bucket and stage, `CRPPVP` provision by stage and model, `CRPOBP` obligors by rating and segment | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `credit_portfolio` (`cli/credit_portfolio_cli.py`) | built |
| Calc functions | `ecl_check`, `credit_coverage`, `credit_ltv` (Java `FunctionProvider` in `java/credit_portfolio/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CRPOB`, `CRPFC`, `CRPBL`, `CRPRT`, `CRPPV`, `CRPCL` |
| Pivot words | `CRPBLP`, `CRPPVP`, `CRPOBP` |
| CLI group | `python tools/drishti.py credit_portfolio <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/credit_portfolio/api/<kind>/{id}` |
| Calc functions | `ecl_check`, `credit_coverage`, `credit_ltv` |
| GenUI / MCP tools | `credit_obligor_view`, `credit_delinquency`, `credit_provision_view` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `ecl_check` | `ead, pd_pct, lgd_pct` | EAD times PD times LGD (both in percent), to compare with the supplied ECL; null when any is missing | `ecl_check(EAD_USD, PD_PCT, LGD_PCT)` | `ecl_check(1000000, 2, 45) = 9000` |
| `credit_coverage` | `ecl, exposure` | provision over exposure, as a fraction; null when exposure is zero or either is missing | `credit_coverage(ECL_USD, EAD_USD)` | `credit_coverage(9000, 1000000) = 0.009` |
| `credit_ltv` | `exposure, collateral_value` | exposure over collateral value, as a fraction; null when the collateral value is zero or either is missing | `credit_ltv(OUTSTANDING_USD, VALUE_USD)` | `credit_ltv(800, 1000) = 0.8` |

| Tool | What | Kinds |
|---|---|---|
| `credit_obligor_view` | an obligor with its facilities and ratings (masked) | `credit-obligor`, `credit-facility`, `credit-rating-event` |
| `credit_delinquency` | balances by delinquency bucket and stage as supplied | `credit-balance` |
| `credit_provision_view` | the supplied ECL and its inputs for a facility | `credit-provision`, `credit-collateral` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference_data` (an obligor's party), `geography` (country joins), `market_data` (reconciling the supplied USD amounts with FX); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The loan, rating, collateral and provisioning systems (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): credit-obligor 80; credit-facility 140; credit-balance 700; credit-rating-event 16; credit-provision 140; credit-collateral 146. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/credit_portfolio/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:credit_portfolio` (the Credit portfolio Home). `module credit_portfolio` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.4 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
