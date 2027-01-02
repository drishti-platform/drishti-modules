---
module: fraud
title: Fraud
domain: fraud
version: 0.1.3
summary: Fraud events, alerts, rule hits, investigator queues, chargebacks and losses for card, account, application and payment fraud; scores as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fraud

Card, account-takeover, application, payment-scam and cheque fraud: the events a fraud engine scored, the alerts and rule hits it raised, the investigator queues, chargebacks and booked losses. **Drishti shows, explains and routes; it never scores.** Scores, dispositions and rule actions are as the engine and the analysts supplied them.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of fraud data kinds with a lens, a Home and BI models. The event is the centre: an alert, its rule hits, a chargeback and a loss all point back to it. Queues show where work waits against its service-level target. Customers appear only as hashed references; card numbers only as their last four digits. An event or alert can carry a key into the `watchlists` module (optional); the module does no matching of its own.

## Safety rules

- **Scores and dispositions are as supplied.** The module shows, explains and routes; it does not score or decide.
- **Closing an alert as fraud uses four eyes:** the analyst and a different reviewer are both recorded (checked by `verify`).
- **Personal data is masked by default** (customer reference hashed, card number last four) and row rules limit a reader to their region.
- **Every view is audited** (`audit: every-view` on the event, alert, rule-hit, chargeback and loss contracts).
- **Synthetic data only** is committed.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `fraud`, domain `fraud`: `fraud-event`, `fraud-alert`, `fraud-rule-hit`, `fraud-queue`, `fraud-chargeback`, `fraud-loss` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/fraud/contracts/`, `sutras/`); personal fields carry `mask:`; audited kinds carry `audit: every-view` | built |
| Mnemonics | `FRDEV`, `FRDAL`, `FRDRH`, `FRDQU`, `FRDCB`, `FRDLS` | built |
| Lake | the named lake form `lakes/fraud.yaml`; the delta connector `fraud_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/fraud/<kind>/<kind>.<date>.jsonl.gz`), 2,577 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/fraud.yaml`; Home `fraud` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/fraud/`; models "Event review", "Alert workload", "Disputes and losses" | built |
| Pivot presets | `FRDTYP` events by type and channel, `FRDQST` alerts by queue and status, `FRDLOS` losses by category and type | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `fraud` (`cli/fraud_cli.py`) | built |
| Calc functions | `fraud_loss_rate_bps`, `fraud_alert_precision`, `fraud_minutes_to_sla` (Java `FunctionProvider` in `java/fraud/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `FRDEV`, `FRDAL`, `FRDRH`, `FRDQU`, `FRDCB`, `FRDLS` |
| Pivot words | `FRDTYP`, `FRDQST`, `FRDLOS` |
| CLI group | `python tools/drishti.py fraud <command>`: `kinds`, `lookup`, `build`, `verify`, `tally` |
| API | `GET /m/fraud/api/<kind>/{id}` |
| Calc functions | `fraud_loss_rate_bps`, `fraud_alert_precision`, `fraud_minutes_to_sla` |
| GenUI / MCP tools | `fraud_event_review`, `fraud_queue_status`, `fraud_loss_view` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `fraud_loss_rate_bps` | `loss, volume` | booked loss over transaction volume, in basis points (loss / volume * 10000); null when volume is zero or either is missing | `fraud_loss_rate_bps(LOSS_USD, VOLUME_USD)` | `fraud_loss_rate_bps(12.5, 100000) = 1.25` |
| `fraud_alert_precision` | `confirmed, alerts` | confirmed alerts over alerts, as a fraction; null when alerts is zero or either is missing | `fraud_alert_precision(CONFIRMED, ALERTS)` | `fraud_alert_precision(30, 120) = 0.25` |
| `fraud_minutes_to_sla` | `raised_ts, now_ts, sla_minutes` | minutes left before the queue's target: sla_minutes minus the minutes from raised_ts to now_ts (negative when past); timestamps without an offset are read as UTC; null when any is missing or not a timestamp | `fraud_minutes_to_sla(RAISED_AT, NOW, SLA_MINUTES)` | `fraud_minutes_to_sla('2026-03-01T10:00:00Z', '2026-03-01T10:20:00Z', 60) = 40` |

| Tool | What | Kinds |
|---|---|---|
| `fraud_event_review` | an event with its score as supplied, alert, rule hits | `fraud-event`, `fraud-alert`, `fraud-rule-hit` |
| `fraud_queue_status` | a queue and its alerts against the service level | `fraud-queue`, `fraud-alert` |
| `fraud_loss_view` | chargebacks and booked losses of an event | `fraud-chargeback`, `fraud-loss` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `watchlists` (the entry an event matched), `reference_data` (the party behind a customer reference), `geography` (country joins); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The bank's fraud engine, rule engine, case tool, chargeback and ledger systems (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): fraud-event 1,003; fraud-alert 471; fraud-rule-hit 956; fraud-queue 12; fraud-chargeback 31; fraud-loss 104. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/fraud/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:fraud` (the Fraud Home). `module fraud` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
