<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# payments: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a payment to its cut-off, its exception and its fraud flag. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `payments`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add payments-0.1.0.dmod --reason "add payments"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py payments verify
python tools/drishti.py payments build --lake <lake folder>
```

```ini
[lake.payments]
root = <lake folder>
```

`verify` prints the rows per kind (16 payment-cutoff, 774 payment, 332 payment-exception, 108 payment-fraud-flag, 110 payment-flow, 110 payment-settlement). `build` writes Delta tables `payments.<kind>` partitioned by `business_date`.

## Step 3. Cut-offs

`PAYCT PCT-WIRE-USD` shows the cut-off time, time zone and settlement system of USD wires.

**CLI:**

```
python tools/drishti.py payments tally payment-cutoff --by RAIL
```

## Step 4. A payment and its status

`PAYPM <id>` shows the payment; the names are `•••` without `raw`. The status moves from INITIATED to SETTLED, REJECTED or RETURNED.

**CLI:**

```
python tools/drishti.py payments tally payment --by STATUS --sum AMOUNT_USD
```

## Step 5. Exceptions

`PAYEX <id>` shows why a payment needs attention and who owns it. A MISSED_CUTOFF exception is raised for a payment initiated after its cut-off.

**CLI:**

```
python tools/drishti.py payments tally payment-exception --by EXCEPTION_TYPE
```

## Step 6. Fraud flags, flows and settlement

`PAYFR <id>` shows the score and disposition as the fraud engine supplied them; `PAYFL` the day's STP rate; `PAYST` the net settlement position.

**CLI:**

```
python tools/drishti.py payments tally payment-fraud-flag --by DISPOSITION
python tools/drishti.py payments tally payment-settlement --by SYSTEM --sum NET_USD
```

## Step 7. Pivot and BI

Open a pivot preset: `PAYPMP` (payment value by rail and status); `PAYEXP` (exceptions by type and status); `PAYSTP` (net position by settlement system). The BI models are "Payment activity", "Exception queue", "Flow and settlement" (`bi/tables/payments/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/payments/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your payment hub's feed to `payment`; install `fraud` and open the alert behind a flag from its `FRAUD_ALERT_REF`.
