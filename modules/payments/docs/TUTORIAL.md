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
python tools/drishti.py module add payments-0.1.0.dmod --reason "add payments"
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

```ini
[lake.payments]
root = <lake folder>
```

`verify` prints the rows per kind (16 payment-cutoff, 774 payment, 332 payment-exception, 108 payment-fraud-flag, 110 payment-flow, 110 payment-settlement). `build` writes Delta tables `payments.<kind>` partitioned by `business_date`.

## Step 3. Cut-offs

`PAYCT PCT-WIRE-USD` shows the cut-off time, time zone and settlement system of USD wires.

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

## Step 4. A payment and its status

`PAYPM <id>` shows the payment; the names are `•••` without `raw`. The status moves from INITIATED to SETTLED, REJECTED or RETURNED.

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

## Step 5. Exceptions

`PAYEX <id>` shows why a payment needs attention and who owns it. A MISSED_CUTOFF exception is raised for a payment initiated after its cut-off.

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

## Step 6. Fraud flags, flows and settlement

`PAYFR <id>` shows the score and disposition as the fraud engine supplied them; `PAYFL` the day's STP rate; `PAYST` the net settlement position.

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

## Step 7. Pivot and BI

Open a pivot preset: `PAYPMP` (payment value by rail and status); `PAYEXP` (exceptions by type and status); `PAYSTP` (net position by settlement system). The BI models are "Payment activity", "Exception queue", "Flow and settlement" (`tables/payments/`).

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

```
python modules/payments/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your payment hub's feed to `payment`; install `fraud` and open the alert behind a flag from its `FRAUD_ALERT_REF`.
