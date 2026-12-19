<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fcu: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and walk a matter from its subjects and links to evidence, decisions and regulator report. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `fcu`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add fcu-0.1.0.dmod --reason "add fcu"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: fcu
landing: "home:fcu"
requires:
  optional:
    aml: ">=0.1 <1"
    fraud: ">=0.1 <1"
    reference_data: ">=1.0 <2"
    watchlists: ">=0.1 <1"
provides:
  kinds:
    fcu:
      - fcu-investigation
      - fcu-subject
      - fcu-entity-link
      - fcu-evidence
      - fcu-task
      - fcu-decision
      - fcu-regulator-report
```

## Step 2. Check and load the sample

```
python tools/drishti.py fcu verify
python tools/drishti.py fcu build --lake <lake folder>
```

Printed:

```
fcu-investigation: 18 rows checked
fcu-subject: 62 rows checked
fcu-entity-link: 57 rows checked
fcu-evidence: 47 rows checked
fcu-task: 38 rows checked
fcu-decision: 42 rows checked
fcu-regulator-report: 15 rows checked
```

```ini
[lake.fcu]
root = <lake folder>
```

`verify` prints the rows per kind (18 fcu-investigation, 62 fcu-subject, 57 fcu-entity-link, 47 fcu-evidence, 38 fcu-task, 42 fcu-decision, 15 fcu-regulator-report). `build` writes Delta tables `fcu.<kind>` partitioned by `business_date`.

## Step 3. Open a matter

**In the UI:** `FCUIN` with an investigation id shows type, status, priority, lead, source reference and the estimated loss as supplied.

**From the command line:**

```
python tools/drishti.py fcu tally fcu-investigation --by INVESTIGATION_TYPE --sum ESTIMATED_LOSS_USD
```

Printed:

```
INSIDER                            4       2,746,484.68
MONEY_LAUNDERING                   4          82,320.78
SANCTIONS_EVASION                  4         134,817.50
FRAUD                              4       5,177,453.90
BRIBERY                            2       1,778,983.73
```

## Step 4. Subjects and links

`FCUSB <subject id>` shows a subject (name masked) and its role; `FCULK <link id>` shows an edge: from, to, type and the strength as supplied. Open the entity-link view from a subject to see its neighbours.

**From the command line:**

```
python tools/drishti.py fcu tally fcu-entity-link --by LINK_TYPE
```

Printed:

```
PAID                              14
SHARES_ADDRESS                    12
SHARES_DEVICE                      9
OWNS                               8
RELATED_TO                         7
DIRECTOR_OF                        7
```

## Step 5. Evidence

`FCUEV <id>` shows the register line: type, who collected and holds it, the SHA-256 and the storage reference. The item stays in its vault.

**From the command line:**

```
python tools/drishti.py fcu tally fcu-evidence --by STATUS
```

Printed:

```
SEALED                            26
COLLECTED                         13
RELEASED                           8
```

## Step 6. Decision and report

`FCUDC <id>` shows maker and checker; `FCURG <id>` the report with its deadline and filing state. `verify` fails if a checker equals a maker.

**From the command line:**

```
python tools/drishti.py fcu verify --only fcu-decision
python tools/drishti.py fcu tally fcu-regulator-report --by STATUS
```

Printed:

```
$ python tools/drishti.py fcu verify --only fcu-decision
fcu-decision: 42 rows checked

$ python tools/drishti.py fcu tally fcu-regulator-report --by STATUS
FILED                              6
DRAFT                              5
ACKNOWLEDGED                       4
```

## Step 7. Pivot and BI

Open a pivot preset: `FCUTYP` (matters by type and status); `FCULNK` (links by type); `FCUREP` (regulator reports by type and status). The BI models are "Matter board", "Subjects and links", "Workflow" (`tables/fcu/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  matters-by-type:
    title: Matters by type and status
    word: FCUTYP
    source: bi.fcu_fcu_investigation
    views:
    - id: matters-by-type-default
      rows: [INVESTIGATION_TYPE]
      columns: [STATUS]
      values:
      - {measure: Matters, as: Matters}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/fcu/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Install `aml` and `fraud` and open the originating case or alert from a matter's `SOURCE_REF`; bind your case-management export to `fcu-investigation`.
