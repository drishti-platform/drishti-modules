<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fraud: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a fraud event to its alert, rule hits, chargeback and loss. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `fraud`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add fraud-0.1.0.dmod --reason "add fraud"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: fraud
landing: "home:fraud"
requires:
  optional:
    reference_data: ">=1.0 <2"
    watchlists: ">=0.1 <1"
    geography: ">=0.1 <1"
provides:
  kinds:
    fraud: [fraud-event, fraud-alert, fraud-rule-hit, fraud-queue, fraud-chargeback, fraud-loss]
```

## Step 2. Check and load the sample

```
python tools/drishti.py fraud verify
python tools/drishti.py fraud build --lake <lake folder>
```

Printed:

```
fraud-event: 1003 rows checked
fraud-alert: 471 rows checked
fraud-rule-hit: 956 rows checked
fraud-queue: 12 rows checked
fraud-chargeback: 31 rows checked
fraud-loss: 104 rows checked
```

```ini
[lake.fraud]
root = <lake folder>
```

`verify` prints the rows per kind (1,003 fraud-event, 471 fraud-alert, 956 fraud-rule-hit, 12 fraud-queue, 31 fraud-chargeback, 104 fraud-loss). `build` writes Delta tables `fraud.<kind>` partitioned by `business_date`.

## Step 3. Look at an event

**In the UI:** `FRDEV` with an event id opens it: type, channel, amount, the engine's score as supplied, the disposition. The customer shows as a hash.

**From the command line:**

```
python tools/drishti.py fraud tally fraud-event --by EVENT_TYPE --sum AMOUNT_USD
```

Printed:

```
CARD_NOT_PRESENT                 566         377,879.45
ACCOUNT_TAKEOVER                 152          78,931.07
PAYMENT_SCAM                     125          71,634.75
APPLICATION                      104          51,405.61
CHECK                             56          25,322.34
```

## Step 4. Its alert and rules

Open the alert of an event (`FRDAL <alert id>`): queue, severity, analyst and reviewer. `FRDRH` shows each rule that fired with its action as the rule engine supplied.

**From the command line:**

```
python tools/drishti.py fraud tally fraud-rule-hit --by RULE_ID
```

Printed:

```
R-BIN-06                         172
R-GEO-02                         163
R-MER-05                         158
R-AMT-04                         158
R-DEV-03                         154
R-VEL-01                         151
```

## Step 5. Queues and service levels

`FRDQU FQU-001` shows the senior card queue with its target in minutes and its staffing. The Home counts open alerts by queue.

**From the command line:**

```
python tools/drishti.py fraud tally fraud-alert --by QUEUE_ID
```

Printed:

```
FQU-002                          212
FQU-003                           70
FQU-001                           65
FQU-005                           53
FQU-004                           48
FQU-006                           23
```

## Step 6. Chargebacks and losses

`FRDCB <id>` shows a chargeback with its reason code and deadline; `FRDLS <id>` the loss booked against the confirmed event.

**From the command line:**

```
python tools/drishti.py fraud tally fraud-chargeback --by STATUS --sum AMOUNT_USD
python tools/drishti.py fraud verify --only fraud-alert
```

Printed:

```
$ python tools/drishti.py fraud tally fraud-chargeback --by STATUS --sum AMOUNT_USD
WON                               10           6,077.79
RECEIVED                           8           2,624.48
LOST                               8           5,294.47
REPRESENTED                        5           4,605.13

$ python tools/drishti.py fraud verify --only fraud-alert
fraud-alert: 471 rows checked
```

## Step 7. Pivot and BI

Open a pivot preset: `FRDTYP` (events and value by type and channel); `FRDQST` (alerts by queue and status); `FRDLOS` (booked losses by category). The BI models are "Event review", "Alert workload", "Disputes and losses" (`tables/fraud/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  events-by-type:
    title: Events by type and channel
    word: FRDTYP
    source: bi.fraud_fraud_event
    views:
    - id: events-by-type-default
      rows: [EVENT_TYPE]
      columns: [CHANNEL]
      values:
      - {measure: Events, as: Events}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/fraud/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your fraud engine's events and alerts to `fraud-event` and `fraud-alert`; install `watchlists` to join the matched entry.
