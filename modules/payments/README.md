---
module: payments
title: Payments
domain: payments
version: 0.1.3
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

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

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
| Lake | the named lake form `lakes/payments.yaml`; the delta connector `payments_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/payments/<kind>/<kind>.<date>.jsonl.gz`), 1,487 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/payments.yaml`; Home `payments` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/payments/`; models "Payment activity", "Exception queue", "Flow and settlement" | built |
| Pivot presets | `PAYPMP` payments by rail and status, `PAYEXP` exceptions by type and status, `PAYSTP` settlement by system | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `payments` (`cli/payments_cli.py`) | built |
| Calc functions | `pay_stp_rate`, `pay_net_position`, `pay_minutes_to_cutoff` (Java `FunctionProvider` in `java/payments/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `PAYCT`, `PAYPM`, `PAYEX`, `PAYFR`, `PAYFL`, `PAYST` |
| Pivot words | `PAYPMP`, `PAYEXP`, `PAYSTP` |
| CLI group | `python tools/drishti.py payments <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/payments/api/<kind>/{id}` |
| Calc functions | `pay_stp_rate`, `pay_net_position`, `pay_minutes_to_cutoff` |
| GenUI / MCP tools | `payment_status`, `payment_flows`, `payment_fraud_flags` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pay_stp_rate` | `total, exceptions` | payments without an exception over all payments, in percent: (total - exceptions) / total * 100; null when total is zero or either is missing | `pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)` | `pay_stp_rate(200, 10) = 95` |
| `pay_net_position` | `gross_in, gross_out` | inflows minus outflows; null when either is missing | `pay_net_position(GROSS_IN_USD, GROSS_OUT_USD)` | `pay_net_position(500, 650) = -150` |
| `pay_minutes_to_cutoff` | `now_local, cutoff_time` | minutes left before the cut-off (negative when missed); the cut-off is a time of day ('16:00') or a full timestamp; the clock times are local, no zone is applied; null when either is missing or not a time | `pay_minutes_to_cutoff(NOW, CUTOFF_TIME)` | `pay_minutes_to_cutoff('2026-03-02T14:30:00', '16:00') = 90` |

| Tool | What | Kinds |
|---|---|---|
| `payment_status` | a payment with its cut-off and exceptions (masked) | `payment`, `payment-cutoff`, `payment-exception` |
| `payment_flows` | daily flows and STP rates by rail | `payment-flow` |
| `payment_fraud_flags` | fraud flags with their supplied scores | `payment-fraud-flag` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `fraud` (the alert behind a flag), `geography` (country joins), `reference_data` (parties); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The payment hub, the rails' gateways, the operations repair queue and the fraud engine (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): payment-cutoff 16; payment 812; payment-exception 328; payment-fraud-flag 121; payment-flow 105; payment-settlement 105. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/payments/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:payments` (the Payments Home). `module payments` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
