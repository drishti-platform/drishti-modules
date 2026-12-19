<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# limits: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a limit from its definition to its utilisation, breach and request. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `limits`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add limits-0.1.0.dmod --reason "add limits"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: limits
landing: "home:limits"
requires:
  optional:
    geography: ">=0.1 <1"
provides:
  kinds:
    limits: [limit-scope, limit-definition, limit-utilisation, limit-breach, limit-request]
```

## Step 2. Check and load the sample

```
python tools/drishti.py limits verify
python tools/drishti.py limits build --lake <lake folder>
```

Printed:

```
limit-scope: 24 rows checked
limit-definition: 48 rows checked
limit-utilisation: 240 rows checked
limit-breach: 11 rows checked
limit-request: 11 rows checked
```

```ini
[lake.limits]
root = <lake folder>
```

`verify` prints the rows per kind (24 limit-scope, 48 limit-definition, 240 limit-utilisation, 11 limit-breach, 11 limit-request). `build` writes Delta tables `limits.<kind>` partitioned by `business_date`.

## Step 3. Scopes and limits

`LMTSC LSC-DESK-RATES` shows a scope and its parent; `LMTDF LDF-00001` a limit on a measure at a scope, with its type and owner.

**From the command line:**

```
python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE
python tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE
```

Printed:

```
$ python tools/drishti.py limits tally limit-definition --by LIMIT_TYPE
HARD                              28
SOFT                              12
EARLY_WARNING                      8

$ python tools/drishti.py limits tally limit-definition --by SCOPE_TYPE --sum LIMIT_VALUE
DESK                              12     116,200,020.00
COUNTRY                           10     307,600,000.00
SECTOR                            10     374,800,000.00
COUNTERPARTY                      10     121,200,020.00
BOOK                               6     187,200,000.00
```

## Step 4. Utilisation and headroom

`LMTUT <id>` shows the measured value from the measuring system beside the limit, the utilisation and the headroom, all as supplied. `OK`, `WARNING` and `BREACH` are the supplying system's status.

**From the command line:**

```
python tools/drishti.py limits tally limit-utilisation --by STATUS
```

Printed:

```
OK                               191
WARNING                           38
BREACH                            11
```

## Step 5. Breaches

`LMTBR <id>` shows a day over the limit, the excess and who owns the follow-up. Open breaches are what the Home counts.

**From the command line:**

```
python tools/drishti.py limits tally limit-breach --by STATUS --sum BREACH_AMOUNT
```

Printed:

```
ACKNOWLEDGED                       4         808,377.97
RESOLVED                           4       1,201,577.36
EXCUSED                            2         776,138.57
OPEN                               1          55,777.97
```

## Step 6. Requests, four eyes

`LMTRQ <id>` shows a request to raise, lower or temporarily exceed a limit; the approver is never the requester.

**From the command line:**

```
python tools/drishti.py limits verify --only limit-request
```

Printed:

```
limit-request: 11 rows checked
```

## Step 7. Pivot and BI

Open a pivot preset: `LMTUTP` (utilisation records by status); `LMTBRP` (breaches and excess by owner); `LMTDFP` (limits by scope type and measure). The BI models are "Limit usage", "Breach follow-up", "Limit set" (`tables/limits/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  utilisation-by-status:
    title: Utilisation by limit and status
    word: LMTUTP
    source: bi.limits_limit_utilisation
    views:
    - id: utilisation-by-status-default
      rows: [LIMIT_ID]
      columns: [STATUS]
      values:
      - {measure: Utilisation records, as: Utilisation records}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/limits/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your measuring systems' daily values to `limit-utilisation`; add scopes for your own books and counterparties.
