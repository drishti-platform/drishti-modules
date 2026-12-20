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
python tools/drishti.py module add fcu-<version>.dmod --reason "add fcu"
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

**In the UI:** Admin, Lakes lists the loaded `fcu` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.fcu]
root = <lake folder>
```

`verify` prints the rows per kind (18 fcu-investigation, 62 fcu-subject, 57 fcu-entity-link, 47 fcu-evidence, 38 fcu-task, 42 fcu-decision, 15 fcu-regulator-report). `build` writes Delta tables `fcu.<kind>` partitioned by `business_date`.

## Step 3. Open a matter

**In the UI:** `FCUIN` with an investigation id shows type, status, priority, lead, source reference and the estimated loss as supplied.

The `fcu-investigation` record page (example `FCUIN FIV-00016`) shows: Title, Investigation type, Status, Priority, Region.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-investigation
mnemonic: FCUIN
key: [INVESTIGATION_ID]
id-pattern: [^FIV-]
dated-by: business_date
audit: every-view
fields:
  - {name: INVESTIGATION_ID, type: id, presence: required}
  - {name: TITLE, type: text, presence: required}
  - {name: INVESTIGATION_TYPE, type: text, presence: required, enum: [FRAUD, MONEY_LAUNDERING, SANCTIONS_EVASION, BRIBERY, INSIDER, CYBER_ENABLED]}
  - {name: STATUS, type: text, presence: required, enum: [INTAKE, ACTIVE, ON_HOLD, CLOSED]}
```

## Step 4. Subjects and links

**In the UI:** `FCUSB <subject id>` shows a subject (name masked) and its role; `FCULK <link id>` shows an edge: from, to, type and the strength as supplied. Open the entity-link view from a subject to see its neighbours.

The `fcu-subject` record page (example `FCUSB FSB-000050`) shows: Subject type, Display name, Role, Identifier type, Identifier value. The `fcu-entity-link` record page (example `FCULK FLK-000047`) shows: Link type, Strength, Basis.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-subject
mnemonic: FCUSB
key: [SUBJECT_ID]
id-pattern: [^FSB-]
dated-by: business_date
audit: every-view
fields:
  - {name: SUBJECT_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: SUBJECT_TYPE, type: text, presence: required, enum: [PERSON, ENTITY, ACCOUNT, DEVICE]}
  - {name: DISPLAY_NAME, type: text, presence: required, mask: redact}
  - {name: IDENTIFIER_VALUE, type: text, presence: required, mask: hash}
---
kind: fcu-entity-link
mnemonic: FCULK
key: [LINK_ID]
id-pattern: [^FLK-]
dated-by: business_date
audit: every-view
fields:
  - {name: LINK_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: FROM_SUBJECT_ID, type: id, presence: required, link: fcu-subject}
  - {name: TO_SUBJECT_ID, type: id, presence: required, link: fcu-subject}
```

## Step 5. Evidence

**In the UI:** `FCUEV <id>` shows the register line: type, who collected and holds it, the SHA-256 and the storage reference. The item stays in its vault.

The `fcu-evidence` record page (example `FCUEV FEX-000040`) shows: Evidence type, Description, Collected by, Custodian, Sha256.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-evidence
mnemonic: FCUEV
key: [EVIDENCE_ID]
id-pattern: [^FEX-]
dated-by: business_date
audit: every-view
fields:
  - {name: EVIDENCE_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: EVIDENCE_TYPE, type: text, presence: required, enum: [DOCUMENT, STATEMENT, TRANSACTION_EXTRACT, SCREENSHOT, DEVICE_IMAGE]}
  - {name: DESCRIPTION, type: text, presence: required, mask: redact}
```

## Step 6. Decision and report

**In the UI:** `FCUDC <id>` shows maker and checker; `FCURG <id>` the report with its deadline and filing state. `verify` fails if a checker equals a maker.

The `fcu-decision` record page (example `FCUDC FDC-000036`) shows: Decision type, Maker id, Checker id, Decision status, Rationale. The `fcu-regulator-report` record page (example `FCURG FRG-000013`) shows: Regulator, Report type, Jurisdiction, Due date, Filed on.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-decision
mnemonic: FCUDC
key: [DECISION_ID]
id-pattern: [^FDC-]
dated-by: business_date
audit: every-view
fields:
  - {name: DECISION_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: DECISION_TYPE, type: text, presence: required, enum: [ESCALATE, FILE_REGULATOR_REPORT, CLOSE]}
  - {name: MAKER_ID, type: text, presence: required}
  - {name: RATIONALE, type: text, presence: optional, mask: redact}
---
kind: fcu-regulator-report
mnemonic: FCURG
key: [REPORT_ID]
id-pattern: [^FRG-]
dated-by: business_date
audit: every-view
fields:
  - {name: REPORT_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: REGULATOR, type: text, presence: required}
  - {name: REPORT_TYPE, type: text, presence: required, enum: [SAR, STR, FRAUD_NOTICE, SANCTIONS_BREACH]}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `FCUTYP` (matters by type and status); `FCULNK` (links by type); `FCUREP` (regulator reports by type and status). The BI models are "Matter board", "Subjects and links", "Workflow" (`tables/fcu/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py fcu tally <kind> --by <FIELD>`, as in the earlier steps.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/fcu/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Install `aml` and `fraud` and open the originating case or alert from a matter's `SOURCE_REF`; bind your case-management export to `fcu-investigation`.
