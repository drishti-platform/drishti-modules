<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# payments: guide

> Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.payments]
root = ${site.dir}/lakes/payments
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `payments`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add payments-0.1.0.dmod --reason "add payments"
python tools/drishti.py module list
```

`fraud`, `geography`, `reference_data` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, payments, Roles); each entitled user switches the module on. The Drishti Payments lens and Home then appear.

## 4. Load the data

The module ships synthetic data (payment-cutoff 16; payment 774; payment-exception 332; payment-fraud-flag 108; payment-flow 110; payment-settlement 110). Load it into the lake as Delta:

```
python tools/drishti.py payments verify
python tools/drishti.py payments build --lake <lake folder>
python tools/drishti.py payments build --lake payments --only payment-cutoff --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/payments/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Payments lens or type `module payments`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Payment activity", "Exception queue", "Flow and settlement" (`tables/payments/`); pivot presets `PAYPMP`, `PAYEXP`, `PAYSTP`.

**Following a payment.** `PAYPM <id>` shows a payment with status, rail, amounts, cut-off and the fraud score as supplied; `PAYEX <id>` its exception with owner and age; `PAYFR <id>` its fraud flag; `PAYCT <id>` the cut-off that applies. `PAYFL <id>` is a day's flow of a rail and currency; `PAYST <id>` a settlement position. The Home counts open exceptions by age.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `payment` | `ORIGINATOR_NAME` (redact), `BENEFICIARY_NAME` (redact) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [BENEFICIARY_NAME, ORIGINATOR_NAME]
    roles:
      payments-operator:
        kinds: [payment-cutoff, payment, payment-exception, payment-fraud-flag, payment-flow, payment-settlement]
      payments-viewer:
        kinds: [payment-cutoff, payment, payment-exception, payment-fraud-flag, payment-flow, payment-settlement]
        rows:
          payment: "AMOUNT_USD < 1000000"
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Audit of views.** The contracts of `payment`, `payment-exception`, `payment-fraud-flag` carry `audit: every-view`: a record page, a search hit or a pivot cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. The lines are written in the background; when the audit store falls far behind, reads wait for it instead of skipping the line. Only a crash, or a shutdown that cannot write the last lines within 10 seconds, can lose lines still queued. The module adds no audit store of its own.

## 7. Screens it adds

| Screen | State |
|---|---|
| Payments Home (`home:payments`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"payments.payment-cutoff not found for date ...": the lake is not bound or has no snapshot on or before that date: run `payments verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `PAYCT <id>` | payment cut-off | `PAYCT PCT-WIRE-USD` |
| `PAYPM <id>` | payment | `PAYPM PMT-20261123-00001` |
| `PAYEX <id>` | payment exception | `PAYEX PEX-000001` |
| `PAYFR <id>` | payment fraud flag | `PAYFR PFF-000001` |
| `PAYFL <id>` | payment flow | `PAYFL PFL-ACH-USD-20261123` |
| `PAYST <id>` | payment settlement | `PAYST PST-ACH-USD-20261123` |
| `PAYPMP` | pivot preset: payments by rail and status | `PAYPMP BY RAIL` |
| `PAYEXP` | pivot preset: exceptions by type and status | `PAYEXP BY EXCEPTION_TYPE` |
| `PAYSTP` | pivot preset: settlement by system | `PAYSTP BY SYSTEM` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd PAYCT --filter "CUTOFF_ID=PCT-WIRE-USD"`; `python tools/drishti.py cmd PAYPM --filter "PAYMENT_ID=PMT-20261123-00001"`; `python tools/drishti.py cmd PAYEX --filter "EXCEPTION_ID=PEX-000001"`.

**CLI group `payments`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py payments kinds
python tools/drishti.py payments lookup payment-cutoff PCT-WIRE-USD --json
python tools/drishti.py payments build --lake <folder>
python tools/drishti.py payments verify --only payment-cutoff
python tools/drishti.py payments tally payment --by STATUS --sum AMOUNT_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/payments/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pay_stp_rate` | `total, exceptions` | payments without an exception over all payments, in percent: (total - exceptions) / total * 100; null when total is zero or either is missing | `pay_stp_rate(PAYMENT_COUNT, REJECT_COUNT)` | `pay_stp_rate(200, 10) = 95` |
| `pay_net_position` | `gross_in, gross_out` | inflows minus outflows; null when either is missing | `pay_net_position(GROSS_IN_USD, GROSS_OUT_USD)` | `pay_net_position(500, 650) = -150` |
| `pay_minutes_to_cutoff` | `now_local, cutoff_time` | minutes left before the cut-off (negative when missed); the cut-off is a time of day ('16:00') or a full timestamp; the clock times are local, no zone is applied; null when either is missing or not a time | `pay_minutes_to_cutoff(NOW, CUTOFF_TIME)` | `pay_minutes_to_cutoff('2026-03-02T14:30:00', '16:00') = 90` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; exceptions join to payments: `join payment-exception to payment on PAYMENT_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/payments/api/payment-cutoff/{id}      ->  /api/v1/views/payment-cutoff/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `payment_status` | a payment with its cut-off and exceptions (masked) | `payment`, `payment-cutoff`, `payment-exception` |
| `payment_flows` | daily flows and STP rates by rail | `payment-flow` |
| `payment_fraud_flags` | fraud flags with their supplied scores | `payment-fraud-flag` |

## Landing page

`module.yaml` carries `landing: home:payments`. UI: pick `payments` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module payments`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module payments` says why. The framework reads `landing:` and checks it (conformance C17).
