<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# aml: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow an alert to its case, its two-person decision and its report. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `aml`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add aml-0.1.0.dmod --reason "add aml"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py aml verify
python tools/drishti.py aml build --lake <lake folder>
```

```ini
[lake.aml]
root = <lake folder>
```

`verify` prints the rows per kind (120 aml-customer, 236 aml-account, 1,062 aml-transaction, 132 aml-alert, 24 aml-case, 52 aml-case-decision, 1 aml-report). `build` writes Delta tables `aml.<kind>` partitioned by `business_date`.

## Step 3. Open an alert

**UI:** `AMLAL` with an alert id from the pivot (for example the first alert of `AMLAL` search) opens the alert: scenario, score as supplied, severity, amount, engine, the linked case and the matched list entry. The customer's name is `•••` until your role has `raw`.

**CLI:**

```
python tools/drishti.py aml tally aml-alert --by SCENARIO
python tools/drishti.py aml tally aml-alert --by STATUS --sum TOTAL_AMOUNT_USD
```

## Step 4. From the alert to the case

From an alert with a `CASE_ID`, open the case (`AMLCS <case id>`): the owner, priority, due date, number of alerts and total amount. Cases follow your region row rule.

**CLI:**

```
python tools/drishti.py aml tally aml-case --by STATUS
python tools/drishti.py aml lookup aml-case <case id> --json
```

## Step 5. The four-eyes decision

Open a decision (`AMLDC <decision id>`): the maker, the checker and when each acted. A decision still `PENDING_CHECK` has no checker yet. The checker is never the maker: `verify` fails the data if it is.

**CLI:**

```
python tools/drishti.py aml verify --only aml-case-decision
```

## Step 6. Reports

`AMLRP <report id>` shows a SAR or STR with its jurisdiction, regulator, filing state and the regulator's reference. A report's approver differs from its preparer.

**CLI:**

```
python tools/drishti.py aml tally aml-report --by STATUS
```

## Step 7. Pivot and BI

Open a pivot preset: `AMLSCN` (alerts and amount by scenario and severity); `AMLBRD` (cases by status and region); `AMLFLW` (transaction value by type and channel). The BI models are "Alert review", "Case board", "Transaction mix", "Decision and report flow" (`bi/tables/aml/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/aml/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Install `watchlists` and `reference_data` and join an alert's `LIST_ENTRY_REF` to its watch-list entry and a customer to its party. Bind your monitoring engine's output to `aml-alert`.
