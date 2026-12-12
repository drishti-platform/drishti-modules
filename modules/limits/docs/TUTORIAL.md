<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# limits: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a limit from its definition to its utilisation, breach and request. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `limits`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add limits-0.1.0.dmod --reason "add limits"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py limits verify
python tools/drishti.py limits build --lake <lake folder>
```

```ini
[lake.limits]
root = <lake folder>
```

`verify` prints the rows per kind (24 limit-scope, 48 limit-definition, 240 limit-utilisation, 11 limit-breach, 11 limit-request). `build` writes Delta tables `limits.<kind>` partitioned by `business_date`.

## Step 3. Scopes and limits

`LMTSC LSC-DESK-RATES` shows a scope and its parent; `LMTDF LDF-00001` a limit on a measure at a scope, with its type and owner.

**CLI:**

```
python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE
python tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE
```

## Step 4. Utilisation and headroom

`LMTUT <id>` shows the measured value from the measuring system beside the limit, the utilisation and the headroom, all as supplied. `OK`, `WARNING` and `BREACH` are the supplying system's status.

**CLI:**

```
python tools/drishti.py limits tally limit-utilisation --by STATUS
```

## Step 5. Breaches

`LMTBR <id>` shows a day over the limit, the excess and who owns the follow-up. Open breaches are what the Home counts.

**CLI:**

```
python tools/drishti.py limits tally limit-breach --by STATUS --sum BREACH_AMOUNT
```

## Step 6. Requests, four eyes

`LMTRQ <id>` shows a request to raise, lower or temporarily exceed a limit; the approver is never the requester.

**CLI:**

```
python tools/drishti.py limits verify --only limit-request
```

## Step 7. Pivot and BI

Open a pivot preset: `LMTUTP` (utilisation records by status); `LMTBRP` (breaches and excess by owner); `LMTDFP` (limits by scope type and measure). The BI models are "Limit usage", "Breach follow-up", "Limit set" (`bi/tables/limits/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/limits/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your measuring systems' daily values to `limit-utilisation`; add scopes for your own books and counterparties.
