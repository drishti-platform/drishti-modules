---
module: payments
title: Payments
domain: payments
version: 0.1.0
summary: Payment flows, cut-offs, exceptions, settlement positions and fraud flags as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# payments

Payments as the operations systems supply them: individual payments with their status and cut-off, the exceptions that need repair, the fraud flags with their scores, daily flows by rail and currency, and the settlement positions. **The module does not score, route or repair.** Fraud scores and dispositions are the fraud engine's; the module shows, explains and routes.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of six kinds with a lens, a Home and BI models. A payment is the centre: its cut-off says whether it was late, its exceptions and fraud flags point back to it, the flows aggregate by rail and currency and the settlement positions show what is due. A fraud flag can carry a key into the `fraud` module (optional). Originator and beneficiary names are masked for readers without the `raw` permission.

## Safety rules

- **Fraud scores and dispositions are as supplied.** The module shows, explains and routes; it does not score or decide.
- **Names are masked by default** and **every view of a payment, exception and flag is audited** (`audit: every-view`).
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `payments`, domain `payments`: `payment-cutoff`, `payment`, `payment-exception`, `payment-fraud-flag`, `payment-flow`, `payment-settlement` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/payments/contracts/`, `sutras/`); personal fields carry `mask:`; audited kinds carry `audit: every-view` | built |
| Mnemonics | `PAYCT`, `PAYPM`, `PAYEX`, `PAYFR`, `PAYFL`, `PAYST` | built |
| Lake | the named lake form `lakes/payments.yaml`; the delta connector `payments-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/payments/<kind>/<kind>.<date>.jsonl.gz`), 1,450 rows, seeded generator `tools/gen_payments_sample.py` | built |
| Lens and Home | lens `lenses/payments.yaml`; Home `payments` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/payments/`; models "Payment activity", "Exception queue", "Flow and settlement" | built |
| Pivot presets | `PAYPMP` payments by rail and status, `PAYEXP` exceptions by type and status, `PAYSTP` settlement by system | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `payments` (`cli/payments_cli.py`) | built |
| Calc functions | `pay_stp_rate`, `pay_net_position`, `pay_minutes_to_cutoff` (Java `FunctionProvider` in `java/payments/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `PAYCT`, `PAYPM`, `PAYEX`, `PAYFR`, `PAYFL`, `PAYST` | `PAYCT PCT-WIRE-USD` |
| Pivot words | `PAYPMP`, `PAYEXP`, `PAYSTP` | `PAYPMP BY RAIL` |
| CLI group (`cli:` in `module.yaml`) | `payments kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py payments verify` |
| Calc functions | `pay_stp_rate`, `pay_net_position`, `pay_minutes_to_cutoff` | `pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)` |
| API (console proxy) | `GET /m/payments/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/payments/api/payment-cutoff/PCT-WIRE-USD` |
| GenUI / MCP tools | `payment_status`, `payment_flows`, `payment_fraud_flags` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pay_stp_rate` | `total, exceptions` | payments without an exception over all payments, in percent: (total - exceptions) / total * 100; null when total is zero or either is missing | `pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)` | `pay_stp_rate(200, 10) = 95` |
| `pay_net_position` | `gross_in, gross_out` | inflows minus outflows; null when either is missing | `pay_net_position(GROSS_IN_USD, GROSS_OUT_USD)` | `pay_net_position(500, 650) = -150` |
| `pay_minutes_to_cutoff` | `now_local, cutoff_time` | minutes left before the cut-off (negative when missed); the cut-off is a time of day ('16:00') or a full timestamp; the clock times are local, no zone is applied; null when either is missing or not a time | `pay_minutes_to_cutoff(NOW, CUTOFF_TIME)` | `pay_minutes_to_cutoff('2026-03-02T14:30:00', '16:00') = 90` |

<!-- calc-functions:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `fraud` (the alert behind a flag), `geography` (country joins), `reference-data` (parties); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_payments_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The payment hub, the rails' gateways, the operations repair queue and the fraud engine (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): payment-cutoff 16; payment 774; payment-exception 332; payment-fraud-flag 108; payment-flow 110; payment-settlement 110. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/payments/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:payments` (the Payments Home). `module payments` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
