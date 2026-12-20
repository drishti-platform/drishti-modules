<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# payments: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a payment to its cut-off, its exception and its fraud flag. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `payments`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add payments-<version>.dmod --reason "add payments"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: payments
landing: "home:payments"
requires:
  optional:
    fraud: ">=0.1 <1"
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    payments: [payment-cutoff, payment, payment-exception, payment-fraud-flag, payment-flow, payment-settlement]
```

## Step 2. Check and load the sample

**In the UI:** Admin, Lakes lists the loaded `payments` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py payments verify
python tools/drishti.py payments build --lake <lake folder>
```

Printed:

```
payment-cutoff: 16 rows checked
payment: 774 rows checked
payment-exception: 332 rows checked
payment-fraud-flag: 108 rows checked
payment-flow: 110 rows checked
payment-settlement: 110 rows checked
```

**YAML:** bind the lake in your `.ini`:

```ini
[lake.payments]
root = <lake folder>
```

`verify` prints the rows per kind (16 payment-cutoff, 774 payment, 332 payment-exception, 108 payment-fraud-flag, 110 payment-flow, 110 payment-settlement). `build` writes Delta tables `payments.<kind>` partitioned by `business_date`.

## Step 3. Cut-offs

**In the UI:** `PAYCT PCT-WIRE-USD` shows the cut-off time, time zone and settlement system of USD wires.

The `payment-cutoff` record page (example `PAYCT PCT-WIRE-USD`) shows: Rail, Currency, Cutoff time, Time zone, Settlement system.

**From the command line:**

```
python tools/drishti.py payments tally payment-cutoff --by RAIL
```

Printed:

```
WIRE                               6
ACH                                2
SEPA                               2
CHEQUE                             2
INSTANT                            2
CARD                               2
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment-cutoff
mnemonic: PAYCT
key: [CUTOFF_ID]
id-pattern: [^PCT-]
dated-by: business_date
fields:
  - {name: CUTOFF_ID, type: id, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: CURRENCY, type: text, presence: required}
  - {name: CUTOFF_TIME, type: text, presence: required}
```

## Step 4. A payment and its status

**In the UI:** `PAYPM <id>` shows the payment; the names are `•••` without `raw`. The status moves from INITIATED to SETTLED, REJECTED or RETURNED.

The `payment` record page (example `PAYPM PMT-20261123-00001`) shows: Rail, Direction, Status, Amount, Currency.

**From the command line:**

```
python tools/drishti.py payments tally payment --by STATUS --sum AMOUNT_USD
```

Printed:

```
SETTLED                          609      62,311,596.60
REJECTED                          46       3,885,866.03
SENT                              45       4,460,840.85
VALIDATED                         40       3,612,247.61
RETURNED                          34       4,180,104.22
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment
mnemonic: PAYPM
key: [PAYMENT_ID]
id-pattern: [^PMT-]
dated-by: business_date
audit: every-view
fields:
  - {name: PAYMENT_ID, type: id, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: DIRECTION, type: text, presence: required, enum: [IN, OUT]}
  - {name: STATUS, type: text, presence: required, enum: [INITIATED, VALIDATED, SENT, SETTLED, REJECTED, RETURNED]}
  - {name: ORIGINATOR_NAME, type: text, presence: required, mask: redact}
  - {name: BENEFICIARY_NAME, type: text, presence: required, mask: redact}
```

## Step 5. Exceptions

**In the UI:** `PAYEX <id>` shows why a payment needs attention and who owns it. A MISSED_CUTOFF exception is raised for a payment initiated after its cut-off.

The `payment-exception` record page (example `PAYEX PEX-000001`) shows: Exception type, Status, Owner id, Age hours, Resolution.

**From the command line:**

```
python tools/drishti.py payments tally payment-exception --by EXCEPTION_TYPE
```

Printed:

```
MISSED_CUTOFF                    272
DUPLICATE                         17
SANCTIONS_HOLD                    13
INSUFFICIENT_FUNDS                11
REPAIR_NEEDED                     10
FORMAT_ERROR                       9
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: payment-exception
mnemonic: PAYEX
key: [EXCEPTION_ID]
id-pattern: [^PEX-]
dated-by: business_date
audit: every-view
fields:
  - {name: EXCEPTION_ID, type: id, presence: required}
  - {name: PAYMENT_ID, type: id, presence: required, link: payment}
  - {name: EXCEPTION_TYPE, type: text, presence: required, enum: [MISSED_CUTOFF, REPAIR_NEEDED, SANCTIONS_HOLD, INSUFFICIENT_FUNDS, DUPLICATE, FORMAT_ERROR]}
  - {name: RAISED_AT, type: timestamp, presence: required}
```

## Step 6. Fraud flags, flows and settlement

**In the UI:** `PAYFR <id>` shows the score and disposition as the fraud engine supplied them; `PAYFL` the day's STP rate; `PAYST` the net settlement position.

The `payment-fraud-flag` record page (example `PAYFR PFF-000001`) shows: Flag source, Score, Reason, Disposition. The `payment-flow` record page (example `PAYFL PFL-ACH-USD-20261123`) shows: Flow date, Rail, Currency, Payment count, Value usd.

**From the command line:**

```
python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION
python tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD
```

Printed:

```
$ python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION
RELEASED                          42
UNDER_REVIEW                      34
HELD                              22
REJECTED                          10

$ python tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD
synthetic-ach                     14        -889,440.74
synthetic-card-settlement         14      -2,653,839.13
synthetic-cheque-clearing         14        -850,851.83
synthetic-sepa                    14      -4,563,406.51
synthetic-gbp-rtgs                14        -706,168.82
synthetic-wire-rtgs               14      -1,675,497.74
synthetic-instant                 13      -3,244,595.11
synthetic-eur-rtgs                13        -226,123.79
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: payment-fraud-flag
mnemonic: PAYFR
key: [FLAG_ID]
id-pattern: [^PFF-]
dated-by: business_date
audit: every-view
fields:
  - {name: FLAG_ID, type: id, presence: required}
  - {name: PAYMENT_ID, type: id, presence: required, link: payment}
  - {name: FLAG_SOURCE, type: text, presence: required}
  - {name: SCORE, type: amount, presence: required}
---
kind: payment-flow
mnemonic: PAYFL
key: [FLOW_ID]
id-pattern: [^PFL-]
dated-by: business_date
fields:
  - {name: FLOW_ID, type: id, presence: required}
  - {name: FLOW_DATE, type: date, presence: required}
  - {name: RAIL, type: text, presence: required, enum: [WIRE, ACH, SEPA, CHEQUE, INSTANT, CARD]}
  - {name: CURRENCY, type: text, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `PAYPMP` (payment value by rail and status); `PAYEXP` (exceptions by type and status); `PAYSTP` (net position by settlement system). The BI models are "Payment activity", "Exception queue", "Flow and settlement" (`tables/payments/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py payments tally <kind> --by <FIELD>`, as in the earlier steps.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  payments-by-rail:
    title: Payments by rail and status
    word: PAYPMP
    source: bi.payments_payment
    views:
    - id: payments-by-rail-default
      rows: [RAIL]
      columns: [STATUS]
      values:
      - {measure: Payment value (USD), as: Payment value (USD)}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/payments/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your payment hub's feed to `payment`; install `fraud` and open the alert behind a flag from its `FRAUD_ALERT_REF`.
