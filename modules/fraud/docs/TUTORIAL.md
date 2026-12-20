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
python tools/drishti.py module add fraud-<version>.dmod --reason "add fraud"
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

**In the UI:** Admin, Lakes lists the loaded `fraud` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.fraud]
root = <lake folder>
```

`verify` prints the rows per kind (1,003 fraud-event, 471 fraud-alert, 956 fraud-rule-hit, 12 fraud-queue, 31 fraud-chargeback, 104 fraud-loss). `build` writes Delta tables `fraud.<kind>` partitioned by `business_date`.

## Step 3. Look at an event

**In the UI:** `FRDEV` with an event id opens it: type, channel, amount, the engine's score as supplied, the disposition. The customer shows as a hash.

The `fraud-event` record page (example `FRDEV FEV-20261123-00001`) shows: Event type, Channel, Region, Customer ref, Card last4.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fraud-event
mnemonic: FRDEV
key: [EVENT_ID]
id-pattern: [^FEV-]
dated-by: business_date
audit: every-view
fields:
  - {name: EVENT_ID, type: id, presence: required}
  - {name: EVENT_TYPE, type: text, presence: required, enum: [CARD_NOT_PRESENT, ACCOUNT_TAKEOVER, APPLICATION, PAYMENT_SCAM, CHECK]}
  - {name: CHANNEL, type: text, presence: required, enum: [ONLINE, MOBILE, POS, BRANCH, CALL_CENTRE]}
  - {name: REGION, type: text, presence: required, enum: [NA, EMEA, APAC, LATAM]}
  - {name: CUSTOMER_REF, type: text, presence: required, mask: hash}
  - {name: CARD_LAST4, type: text, presence: optional, mask: last4}
```

## Step 4. Its alert and rules

**In the UI:** Open the alert of an event (`FRDAL <alert id>`): queue, severity, analyst and reviewer. `FRDRH` shows each rule that fired with its action as the rule engine supplied.

The `fraud-alert` record page (example `FRDAL FAL-000001`) shows: Region, Score, Severity, Status, Rule hits. The `fraud-rule-hit` record page (example `FRDRH FRH-000001`) shows: Rule id, Rule name, Weight, Action.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fraud-alert
mnemonic: FRDAL
key: [ALERT_ID]
id-pattern: [^FAL-]
dated-by: business_date
audit: every-view
fields:
  - {name: ALERT_ID, type: id, presence: required}
  - {name: EVENT_ID, type: id, presence: required, link: fraud-event}
  - {name: REGION, type: text, presence: required, enum: [NA, EMEA, APAC, LATAM]}
  - {name: RAISED_AT, type: timestamp, presence: required}
---
kind: fraud-rule-hit
mnemonic: FRDRH
key: [HIT_ID]
id-pattern: [^FRH-]
dated-by: business_date
audit: every-view
fields:
  - {name: HIT_ID, type: id, presence: required}
  - {name: ALERT_ID, type: id, presence: required, link: fraud-alert}
  - {name: RULE_ID, type: text, presence: required}
  - {name: RULE_NAME, type: text, presence: required}
```

## Step 5. Queues and service levels

**In the UI:** `FRDQU FQU-001` shows the senior card queue with its target in minutes and its staffing. The Home counts open alerts by queue.

The `fraud-queue` record page (example `FRDQU FQU-001`) shows: Name, Team, Skill, Sla minutes, Analyst count.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fraud-queue
mnemonic: FRDQU
key: [QUEUE_ID]
id-pattern: [^FQU-]
dated-by: business_date
fields:
  - {name: QUEUE_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: TEAM, type: text, presence: required}
  - {name: SKILL, type: text, presence: required, enum: [senior, standard]}
```

## Step 6. Chargebacks and losses

**In the UI:** `FRDCB <id>` shows a chargeback with its reason code and deadline; `FRDLS <id>` the loss booked against the confirmed event.

The `fraud-chargeback` record page (example `FRDCB FCB-000005`) shows: Reason code, Received on, Amount usd, Status, Deadline date. The `fraud-loss` record page (example `FRDLS FLS-000005`) shows: Loss type, Amount usd, Booked on, Category.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fraud-chargeback
mnemonic: FRDCB
key: [CHARGEBACK_ID]
id-pattern: [^FCB-]
dated-by: business_date
audit: every-view
fields:
  - {name: CHARGEBACK_ID, type: id, presence: required}
  - {name: EVENT_ID, type: id, presence: required, link: fraud-event}
  - {name: REASON_CODE, type: text, presence: required}
  - {name: RECEIVED_ON, type: date, presence: required}
---
kind: fraud-loss
mnemonic: FRDLS
key: [LOSS_ID]
id-pattern: [^FLS-]
dated-by: business_date
audit: every-view
fields:
  - {name: LOSS_ID, type: id, presence: required}
  - {name: EVENT_ID, type: id, presence: required, link: fraud-event}
  - {name: LOSS_TYPE, type: text, presence: required, enum: [GROSS, RECOVERY, WRITE_OFF]}
  - {name: AMOUNT_USD, type: amount, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `FRDTYP` (events and value by type and channel); `FRDQST` (alerts by queue and status); `FRDLOS` (booked losses by category). The BI models are "Event review", "Alert workload", "Disputes and losses" (`tables/fraud/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py fraud tally <kind> --by <FIELD>`, as in the earlier steps.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/fraud/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your fraud engine's events and alerts to `fraud-event` and `fraud-alert`; install `watchlists` to join the matched entry.
