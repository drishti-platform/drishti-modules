---
module: treasury-liquidity
title: Treasury and liquidity
domain: treasury
version: 0.1.0
summary: Cash positions, flows, funding, the liquidity ladder, HQLA and LCR/NSFR inputs as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# treasury-liquidity

Cash positions and flows by account, funding instruments, the liquidity ladder, the buffer of high-quality liquid assets and the LCR and NSFR inputs of a treasury. **The module does not model liquidity.** Balances, gaps, haircuts and ratios are as the treasury and regulatory-reporting systems supplied them; the module shows, explains and routes.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of seven kinds with a lens, a Home and BI models. Accounts, positions and flows give the cash picture by value date; funding instruments and the ladder give the maturity profile; HQLA holdings and the regulatory ratios give the buffer and the supplied LCR and NSFR with their inputs, so a reader can see numerator and denominator beside the ratio. `liq_lcr_pct` and `liq_gap` (calc) reproduce a ratio or a gap as plain arithmetic for a check.

## Safety rules

- **Everything is as supplied.** The module does not price, project, forecast or model liquidity; it shows the supplied figures with their inputs.
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `treasury-liquidity`, domain `treasury`: `liquidity-account`, `cash-position`, `cash-flow`, `funding-instrument`, `liquidity-ladder`, `hqla-holding`, `regulatory-ratio` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/treasury-liquidity/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `TLQAC`, `TLQCP`, `TLQCF`, `TLQFN`, `TLQLD`, `TLQHQ`, `TLQRT` | built |
| Lake | the named lake form `lakes/treasury.yaml`; the delta connector `treasury-liquidity-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/treasury/<kind>/<kind>.<date>.jsonl.gz`), 449 rows, seeded generator `tools/gen_treasury_liquidity_sample.py` | built |
| Lens and Home | lens `lenses/treasury-liquidity.yaml`; Home `treasury` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/treasury/`; models "Cash picture", "Ladder review", "Buffer and ratios" | built |
| Pivot presets | `TLQLDP` ladder by bucket, `TLQCFP` flows by category and status, `TLQHQP` hqla by level | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `treasury-liquidity` (`cli/treasury_liquidity_cli.py`) | built |
| Calc functions | `liq_lcr_pct`, `liq_gap`, `liq_after_haircut` (Java `FunctionProvider` in `java/treasury-liquidity/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `TLQAC`, `TLQCP`, `TLQCF`, `TLQFN`, `TLQLD`, `TLQHQ`, `TLQRT` | `TLQAC TAC-0001` |
| Pivot words | `TLQLDP`, `TLQCFP`, `TLQHQP` | `TLQLDP BY BUCKET` |
| CLI group (`cli:` in `module.yaml`) | `treasury-liquidity kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py treasury-liquidity verify` |
| Calc functions | `liq_lcr_pct`, `liq_gap`, `liq_after_haircut` | `liq_lcr_pct(NUMERATOR_USD, DENOMINATOR_USD)` |
| API (console proxy) | `GET /m/treasury-liquidity/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/treasury-liquidity/api/liquidity-account/TAC-0001` |
| GenUI / MCP tools | `treasury_cash_view`, `treasury_ladder`, `treasury_ratios` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `liq_lcr_pct` | `hqla, net_outflows` | stock of liquid assets over net outflows, in percent (a check on the supplied ratio); null when net outflows is zero or either is missing | `liq_lcr_pct(NUMERATOR_USD, DENOMINATOR_USD)` | `liq_lcr_pct(120, 100) = 120` |
| `liq_gap` | `inflows, outflows` | inflows minus outflows; null when either is missing | `liq_gap(INFLOWS_USD, OUTFLOWS_USD)` | `liq_gap(80, 120) = -40` |
| `liq_after_haircut` | `value, haircut_pct` | value after a supplied haircut: value * (1 - haircut_pct / 100); null when either is missing | `liq_after_haircut(MARKET_VALUE_USD, HAIRCUT_PCT)` | `liq_after_haircut(1000, 15) = 850` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference-data` (counterparties of flows), `market-data` (the FX rates a site may reconcile the supplied USD amounts against), `geography` (country joins); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_treasury_liquidity_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The treasury management, cash-management and regulatory-reporting systems (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): liquidity-account 20; cash-position 100; cash-flow 187; funding-instrument 28; liquidity-ladder 70; hqla-holding 24; regulatory-ratio 20. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/treasury-liquidity/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:treasury` (the Treasury and liquidity Home). `module treasury-liquidity` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
