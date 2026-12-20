<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fraud: guide

> Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.fraud]
root = ${site.dir}/lakes/fraud
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `fraud`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add fraud-0.1.0.dmod --reason "add fraud"
python tools/drishti.py module list
```

`reference_data`, `watchlists`, `geography` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, fraud, Roles); each entitled user switches the module on. The Drishti Fraud lens and Home then appear.

## 4. Load the data

The module ships synthetic data (fraud-event 1,003; fraud-alert 471; fraud-rule-hit 956; fraud-queue 12; fraud-chargeback 31; fraud-loss 104). Load it into the lake as Delta:

```
python tools/drishti.py fraud verify
python tools/drishti.py fraud build --lake <lake folder>
python tools/drishti.py fraud build --lake fraud --only fraud-event --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/fraud/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

Customer references are hashed and card numbers reduced to four digits already in the sample; masks still apply to every reader without the `raw` permission.

## 5. Use it

**In the UI.** Switch to the Drishti Fraud lens or type `module fraud`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Event review", "Alert workload", "Disputes and losses" (`tables/fraud/`); pivot presets `FRDTYP`, `FRDQST`, `FRDLOS`.

**Following an event.** `FRDEV <event id>` shows the event with the engine's score and disposition as supplied; its alert (`FRDAL`) shows the queue, the analyst and, for a confirmed fraud, the second reviewer; `FRDRH` lists the rules that fired and their actions; `FRDCB` and `FRDLS` show the chargeback and the booked loss. `FRDQU` shows a queue's service-level target; the module reports where work waits, it does not assign it.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `fraud-event` | `CUSTOMER_REF` (hash), `CARD_LAST4` (last4) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [CARD_LAST4, CUSTOMER_REF]
    roles:
      fraud-analyst:
        kinds: [fraud-event, fraud-alert, fraud-rule-hit, fraud-queue, fraud-chargeback, fraud-loss]
        rows:
          fraud-event: "REGION in $user.regions"
          fraud-alert: "REGION in $user.regions"
      fraud-manager:
        kinds: [fraud-event, fraud-alert, fraud-rule-hit, fraud-queue, fraud-chargeback, fraud-loss]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Audit of views.** The contracts of `fraud-event`, `fraud-alert`, `fraud-rule-hit`, `fraud-chargeback`, `fraud-loss` carry `audit: every-view`: a record page, a search hit or a pivot cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. The lines are written in the background; when the audit store falls far behind, reads wait for it instead of skipping the line. Only a crash, or a shutdown that cannot write the last lines within 10 seconds, can lose lines still queued. The module adds no audit store of its own.

**Four eyes.** An alert closed as fraud records its analyst (`ANALYST_ID`) and a different reviewer (`REVIEWER_ID`); `verify` rejects the same person twice. Enforcing the second approval at the moment of closing, through the framework's Approvals queue, is **planned**.

## 7. Screens it adds

| Screen | State |
|---|---|
| Fraud Home (`home:fraud`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"fraud.fraud-event not found for date ...": the lake is not bound or has no snapshot on or before that date: run `fraud verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `FRDEV <id>` | fraud event | `FRDEV FEV-20261123-00001` |
| `FRDAL <id>` | fraud alert | `FRDAL FAL-000001` |
| `FRDRH <id>` | rule hit | `FRDRH FRH-000001` |
| `FRDQU <id>` | investigator queue | `FRDQU FQU-001` |
| `FRDCB <id>` | chargeback | `FRDCB FCB-000005` |
| `FRDLS <id>` | fraud loss | `FRDLS FLS-000005` |
| `FRDTYP` | pivot preset: events by type and channel | `FRDTYP BY EVENT_TYPE` |
| `FRDQST` | pivot preset: alerts by queue and status | `FRDQST BY QUEUE_ID` |
| `FRDLOS` | pivot preset: losses by category and type | `FRDLOS BY CATEGORY` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd FRDEV --filter "EVENT_ID=FEV-20261123-00001"`; `python tools/drishti.py cmd FRDAL --filter "ALERT_ID=FAL-000001"`; `python tools/drishti.py cmd FRDRH --filter "HIT_ID=FRH-000001"`.

**CLI group `fraud`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py fraud kinds
python tools/drishti.py fraud lookup fraud-event FEV-20261123-00001 --json
python tools/drishti.py fraud build --lake <folder>
python tools/drishti.py fraud verify --only fraud-event
python tools/drishti.py fraud tally fraud-event --by EVENT_TYPE --sum AMOUNT_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/fraud/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `fraud_loss_rate_bps` | `loss, volume` | booked loss over transaction volume, in basis points (loss / volume * 10000); null when volume is zero or either is missing | `fraud_loss_rate_bps(LOSS_USD, VOLUME_USD)` | `fraud_loss_rate_bps(12.5, 100000) = 1.25` |
| `fraud_alert_precision` | `confirmed, alerts` | confirmed alerts over alerts, as a fraction; null when alerts is zero or either is missing | `fraud_alert_precision(CONFIRMED, ALERTS)` | `fraud_alert_precision(30, 120) = 0.25` |
| `fraud_minutes_to_sla` | `raised_ts, now_ts, sla_minutes` | minutes left before the queue's target: sla_minutes minus the minutes from raised_ts to now_ts (negative when past); timestamps without an offset are read as UTC; null when any is missing or not a timestamp | `fraud_minutes_to_sla(RAISED_AT, NOW, SLA_MINUTES)` | `fraud_minutes_to_sla('2026-03-01T10:00:00Z', '2026-03-01T10:20:00Z', 60) = 40` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; events join to watch-list entries when `watchlists` is installed: `join fraud-event to watchlists.watchlist-entry on LIST_ENTRY_REF`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/fraud/api/fraud-event/{id}      ->  /api/v1/views/fraud-event/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `fraud_event_review` | an event with its score as supplied, alert, rule hits | `fraud-event`, `fraud-alert`, `fraud-rule-hit` |
| `fraud_queue_status` | a queue and its alerts against the service level | `fraud-queue`, `fraud-alert` |
| `fraud_loss_view` | chargebacks and booked losses of an event | `fraud-chargeback`, `fraud-loss` |

## Landing page

`module.yaml` carries `landing: home:fraud`. UI: pick `fraud` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module fraud`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module fraud` says why. The framework reads `landing:` and checks it (conformance C17).
