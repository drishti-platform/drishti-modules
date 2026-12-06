---
module: credit-portfolio
title: Credit portfolio
domain: credit
version: 0.1.0
summary: Loans, ratings, collateral, delinquency and provision inputs as supplied: obligors, facilities, balances, rating events, expected credit loss
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit-portfolio

The credit book as the credit systems supply it: obligors and their ratings, facilities, daily balances with arrears and stage, rating events, collateral, and the expected-credit-loss inputs and result. **The module does not rate, stage or model.** Ratings, stages, PD, LGD and ECL are as the rating and provisioning systems supplied them; the module shows, explains and routes.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models. A reader moves from an obligor to its facilities, from a facility to its balances, collateral and provision, and sees each figure with its source model. `ecl_check` and `credit_coverage` (calc) reproduce the product of EAD, PD and LGD or the coverage ratio as plain arithmetic for a check against the supplied figure. Names are masked for a reader without the `raw` permission.

## Safety rules

- **Ratings, stages, PD, LGD and ECL are as supplied.** The module shows them with the model that supplied them; it does not rate, stage or provision.
- **Names are masked by default** for readers without the `raw` permission.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `credit-portfolio`, domain `credit`: `credit-obligor`, `credit-facility`, `credit-balance`, `credit-rating-event`, `credit-provision`, `credit-collateral` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/credit-portfolio/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `CRPOB`, `CRPFC`, `CRPBL`, `CRPRT`, `CRPPV`, `CRPCL` | built |
| Lake | the named lake form `lakes/credit.yaml`; the delta connector `credit-portfolio-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/credit/<kind>/<kind>.<date>.jsonl.gz`), 1,222 rows, seeded generator `tools/gen_credit_portfolio_sample.py` | built |
| Lens and Home | lens `lenses/credit-portfolio.yaml`; Home `credit` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/credit/`; models "Portfolio balances", "Provision view", "Obligor mix" | built |
| Pivot presets | `CRPBLP` balances by bucket and stage, `CRPPVP` provision by stage and model, `CRPOBP` obligors by rating and segment | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `credit-portfolio` (`cli/credit_portfolio_cli.py`) | built |
| Calc functions | `ecl_check`, `credit_coverage`, `credit_ltv` (Java `FunctionProvider` in `java/credit-portfolio/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `CRPOB`, `CRPFC`, `CRPBL`, `CRPRT`, `CRPPV`, `CRPCL` | `CRPOB COB-00001` |
| Pivot words | `CRPBLP`, `CRPPVP`, `CRPOBP` | `CRPBLP BY DELINQUENCY_BUCKET` |
| CLI group (`cli:` in `module.yaml`) | `credit-portfolio kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py credit-portfolio verify` |
| Calc functions | `ecl_check`, `credit_coverage`, `credit_ltv` | `ecl_check(EAD_USD, PD_PCT, LGD_PCT)` |
| API (console proxy) | `GET /m/credit-portfolio/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/credit-portfolio/api/credit-obligor/COB-00001` |
| GenUI / MCP tools | `credit_obligor_view`, `credit_delinquency`, `credit_provision_view` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `ecl_check` | `ead, pd_pct, lgd_pct` | EAD times PD times LGD (both in percent), to compare with the supplied ECL; null when any is missing | `ecl_check(EAD_USD, PD_PCT, LGD_PCT)` | `ecl_check(1000000, 2, 45) = 9000` |
| `credit_coverage` | `ecl, exposure` | provision over exposure, as a fraction; null when exposure is zero or either is missing | `credit_coverage(ECL_USD, EAD_USD)` | `credit_coverage(9000, 1000000) = 0.009` |
| `credit_ltv` | `exposure, collateral_value` | exposure over collateral value, as a fraction; null when the collateral value is zero or either is missing | `credit_ltv(OUTSTANDING_USD, VALUE_USD)` | `credit_ltv(800, 1000) = 0.8` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference-data` (an obligor's party), `geography` (country joins), `market-data` (reconciling the supplied USD amounts with FX); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_credit_portfolio_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The loan, rating, collateral and provisioning systems (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): credit-obligor 80; credit-facility 140; credit-balance 700; credit-rating-event 16; credit-provision 140; credit-collateral 146. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/credit-portfolio/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:credit` (the Credit portfolio Home). `module credit-portfolio` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
