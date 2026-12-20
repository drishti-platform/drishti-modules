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
python tools/drishti.py module add limits-<version>.dmod --reason "add limits"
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

**In the UI:** Admin, Lakes lists the loaded `limits` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.limits]
root = <lake folder>
```

`verify` prints the rows per kind (24 limit-scope, 48 limit-definition, 240 limit-utilisation, 11 limit-breach, 11 limit-request). `build` writes Delta tables `limits.<kind>` partitioned by `business_date`.

## Step 3. Scopes and limits

**In the UI:** `LMTSC LSC-DESK-RATES` shows a scope and its parent; `LMTDF LDF-00001` a limit on a measure at a scope, with its type and owner.

The `limit-scope` record page (example `LMTSC LSC-FIRM-ALL`) shows: Scope type, Name. The `limit-definition` record page (example `LMTDF LDF-00001`) shows: Name, Measure, Scope type, Limit value, Unit.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: limit-scope
mnemonic: LMTSC
key: [SCOPE_ID]
id-pattern: [^LSC-]
dated-by: business_date
fields:
  - {name: SCOPE_ID, type: id, presence: required}
  - {name: SCOPE_TYPE, type: text, presence: required, enum: [FIRM, DESK, BOOK, COUNTERPARTY, COUNTRY, SECTOR, PORTFOLIO]}
  - {name: NAME, type: text, presence: required}
  - {name: PARENT_SCOPE_ID, type: id, presence: optional, link: limit-scope}
---
kind: limit-definition
mnemonic: LMTDF
key: [LIMIT_ID]
id-pattern: [^LDF-]
dated-by: business_date
fields:
  - {name: LIMIT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: MEASURE, type: text, presence: required}
  - {name: SCOPE_ID, type: id, presence: required, link: limit-scope}
```

## Step 4. Utilisation and headroom

**In the UI:** `LMTUT <id>` shows the measured value from the measuring system beside the limit, the utilisation and the headroom, all as supplied. `OK`, `WARNING` and `BREACH` are the supplying system's status.

The `limit-utilisation` record page (example `LMTUT LUT-00001-20261123`) shows: As of date, Measure value, Limit value, Utilisation pct, Headroom.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-utilisation
mnemonic: LMTUT
key: [UTIL_ID]
id-pattern: [^LUT-]
dated-by: business_date
fields:
  - {name: UTIL_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: MEASURE_VALUE, type: amount, presence: required}
```

## Step 5. Breaches

**In the UI:** `LMTBR <id>` shows a day over the limit, the excess and who owns the follow-up. Open breaches are what the Home counts.

The `limit-breach` record page (example `LMTBR LBR-000001`) shows: Detected on, Breach amount, Percent over, Severity, Status.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-breach
mnemonic: LMTBR
key: [BREACH_ID]
id-pattern: [^LBR-]
dated-by: business_date
fields:
  - {name: BREACH_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: DETECTED_ON, type: date, presence: required}
  - {name: BREACH_AMOUNT, type: amount, presence: required}
```

## Step 6. Requests, four eyes

**In the UI:** `LMTRQ <id>` shows a request to raise, lower or temporarily exceed a limit; the approver is never the requester.

The `limit-request` record page (example `LMTRQ LAP-000001`) shows: Request type, Requested value, Requester id, Requested on, Approver id.

**From the command line:**

```
python tools/drishti.py limits verify --only limit-request
```

Printed:

```
limit-request: 11 rows checked
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: limit-request
mnemonic: LMTRQ
key: [REQUEST_ID]
id-pattern: [^LAP-]
dated-by: business_date
fields:
  - {name: REQUEST_ID, type: id, presence: required}
  - {name: LIMIT_ID, type: id, presence: required, link: limit-definition}
  - {name: REQUEST_TYPE, type: text, presence: required, enum: [TEMPORARY_EXCESS, INCREASE, DECREASE]}
  - {name: REQUESTED_VALUE, type: amount, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `LMTUTP` (utilisation records by status); `LMTBRP` (breaches and excess by owner); `LMTDFP` (limits by scope type and measure). The BI models are "Limit usage", "Breach follow-up", "Limit set" (`tables/limits/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py limits tally <kind> --by <FIELD>`, as in the earlier steps.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/limits/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your measuring systems' daily values to `limit-utilisation`; add scopes for your own books and counterparties.
