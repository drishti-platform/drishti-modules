<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fraud: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a fraud event to its alert, rule hits, chargeback and loss. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `fraud`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add fraud-0.1.0.dmod --reason "add fraud"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py fraud verify
python tools/drishti.py fraud build --lake <lake folder>
```

```ini
[lake.fraud]
root = <lake folder>
```

`verify` prints the rows per kind (1,003 fraud-event, 471 fraud-alert, 956 fraud-rule-hit, 12 fraud-queue, 31 fraud-chargeback, 104 fraud-loss). `build` writes Delta tables `fraud.<kind>` partitioned by `business_date`.

## Step 3. Look at an event

**UI:** `FRDEV` with an event id opens it: type, channel, amount, the engine's score as supplied, the disposition. The customer shows as a hash.

**CLI:**

```
python tools/drishti.py fraud tally fraud-event --by EVENT_TYPE --sum AMOUNT_USD
```

## Step 4. Its alert and rules

Open the alert of an event (`FRDAL <alert id>`): queue, severity, analyst and reviewer. `FRDRH` shows each rule that fired with its action as the rule engine supplied.

**CLI:**

```
python tools/drishti.py fraud tally fraud-rule-hit --by RULE_ID
```

## Step 5. Queues and service levels

`FRDQU FQU-001` shows the senior card queue with its target in minutes and its staffing. The Home counts open alerts by queue.

**CLI:**

```
python tools/drishti.py fraud tally fraud-alert --by QUEUE_ID
```

## Step 6. Chargebacks and losses

`FRDCB <id>` shows a chargeback with its reason code and deadline; `FRDLS <id>` the loss booked against the confirmed event.

**CLI:**

```
python tools/drishti.py fraud tally fraud-chargeback --by STATUS --sum AMOUNT_USD
python tools/drishti.py fraud verify --only fraud-alert
```

## Step 7. Pivot and BI

Open a pivot preset: `FRDTYP` (events and value by type and channel); `FRDQST` (alerts by queue and status); `FRDLOS` (booked losses by category). The BI models are "Event review", "Alert workload", "Disputes and losses" (`bi/tables/fraud/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/fraud/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your fraud engine's events and alerts to `fraud-event` and `fraud-alert`; install `watchlists` to join the matched entry.
