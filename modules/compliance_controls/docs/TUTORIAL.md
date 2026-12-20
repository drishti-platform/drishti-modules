<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# compliance_controls: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow an obligation to its controls, tests, findings and evidence. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `compliance_controls`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add compliance_controls-<version>.dmod --reason "add compliance_controls"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: compliance_controls
landing: "home:compliance_controls"
requires:
  optional:
    aml: ">=0.1 <1"
    fcu: ">=0.1 <1"
provides:
  kinds:
    compliance_controls: [cc-obligation, cc-control, cc-test, cc-finding, cc-attestation, cc-evidence]
```

## Step 2. Check and load the sample

**In the UI:** Admin, Lakes lists the loaded `compliance_controls` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py compliance_controls verify
python tools/drishti.py compliance_controls build --lake <lake folder>
```

Printed:

```
cc-obligation: 30 rows checked
cc-control: 60 rows checked
cc-test: 53 rows checked
cc-finding: 14 rows checked
cc-attestation: 22 rows checked
cc-evidence: 38 rows checked
```

**YAML:** bind the lake in your `.ini`:

```ini
[lake.compliance]
root = <lake folder>
```

`verify` prints the rows per kind (30 cc-obligation, 60 cc-control, 53 cc-test, 14 cc-finding, 22 cc-attestation, 38 cc-evidence). `build` writes Delta tables `compliance.<kind>` partitioned by `business_date`.

## Step 3. Obligations and controls

**In the UI:** `CMPOB OBG-0001` shows an obligation; `CMPCT CTL-0001` a control that meets it.

The `cc-obligation` record page (example `CMPOB OBG-0001`) shows: Title, Source regulation, Jurisdiction, Category, Owner id. The `cc-control` record page (example `CMPCT CTL-0001`) shows: Title, Control type, Frequency, Owner id, Automation.

**From the command line:**

```
python tools/drishti.py compliance_controls tally cc-control --by CONTROL_TYPE
python tools/drishti.py compliance_controls tally cc-obligation --by CATEGORY
```

Printed:

```
$ python tools/drishti.py compliance_controls tally cc-control --by CONTROL_TYPE
PREVENTIVE                        28
DETECTIVE                         26
CORRECTIVE                         6

$ python tools/drishti.py compliance_controls tally cc-obligation --by CATEGORY
PRIVACY                            6
FINANCIAL_CRIME                    6
PRUDENTIAL                         6
REPORTING                          6
CONDUCT                            6
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: cc-obligation
mnemonic: CMPOB
key: [OBLIGATION_ID]
id-pattern: [^OBG-]
dated-by: business_date
fields:
  - {name: OBLIGATION_ID, type: id, presence: required}
  - {name: TITLE, type: text, presence: required}
  - {name: SOURCE_REGULATION, type: text, presence: required}
  - {name: JURISDICTION, type: text, presence: required, enum: [US, CA, GB, EU]}
---
kind: cc-control
mnemonic: CMPCT
key: [CONTROL_ID]
id-pattern: [^CTL-]
dated-by: business_date
fields:
  - {name: CONTROL_ID, type: id, presence: required}
  - {name: TITLE, type: text, presence: required}
  - {name: OBLIGATION_ID, type: id, presence: required, link: cc-obligation}
  - {name: CONTROL_TYPE, type: text, presence: required, enum: [PREVENTIVE, DETECTIVE, CORRECTIVE]}
```

## Step 4. Tests

**In the UI:** `CMPTS <id>` shows the result, the sample and the exceptions found, with the tester and a different reviewer.

The `cc-test` record page (example `CMPTS TST-00020`) shows: Test date, Tester id, Result, Sample size, Exceptions found.

**From the command line:**

```
python tools/drishti.py compliance_controls tally cc-test --by RESULT
python tools/drishti.py compliance_controls verify --only cc-test
```

Printed:

```
$ python tools/drishti.py compliance_controls tally cc-test --by RESULT
PASS                              34
FAIL                              11
PASS_WITH_EXCEPTIONS               6
NOT_TESTED                         2

$ python tools/drishti.py compliance_controls verify --only cc-test
cc-test: 53 rows checked
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: cc-test
mnemonic: CMPTS
key: [TEST_ID]
id-pattern: [^TST-]
dated-by: business_date
fields:
  - {name: TEST_ID, type: id, presence: required}
  - {name: CONTROL_ID, type: id, presence: required, link: cc-control}
  - {name: TEST_DATE, type: date, presence: required}
  - {name: TESTER_ID, type: text, presence: required}
```

## Step 5. Findings

**In the UI:** `CMPFN <id>` shows a finding from a failed test with its owner and due date. Open findings past their due date are what the Home counts.

The `cc-finding` record page (example `CMPFN FND-00005`) shows: Raised on, Severity, Status, Owner id, Due date.

**From the command line:**

```
python tools/drishti.py compliance_controls tally cc-finding --by STATUS
```

Printed:

```
REMEDIATING                        4
CLOSED                             4
OPEN                               4
RISK_ACCEPTED                      2
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: cc-finding
mnemonic: CMPFN
key: [FINDING_ID]
id-pattern: [^FND-]
dated-by: business_date
fields:
  - {name: FINDING_ID, type: id, presence: required}
  - {name: CONTROL_ID, type: id, presence: required, link: cc-control}
  - {name: TEST_ID, type: id, presence: required, link: cc-test}
  - {name: RAISED_ON, type: date, presence: required}
```

## Step 6. Attestations and evidence

**In the UI:** `CMPAT <id>` shows an owner's statement and who accepted it; `CMPEV <id>` an evidence reference with its SHA-256.

The `cc-attestation` record page (example `CMPAT ATT-00010`) shows: Attester id, Period, Attested on, Statement, Status. The `cc-evidence` record page (example `CMPEV EVD-00012`) shows: Evidence type, Storage ref, Sha256, Collected on.

**From the command line:**

```
python tools/drishti.py compliance_controls tally cc-attestation --by STATEMENT
```

Printed:

```
EFFECTIVE                         19
EFFECTIVE_WITH_EXCEPTIONS          3
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: cc-attestation
mnemonic: CMPAT
key: [ATTESTATION_ID]
id-pattern: [^ATT-]
dated-by: business_date
fields:
  - {name: ATTESTATION_ID, type: id, presence: required}
  - {name: CONTROL_ID, type: id, presence: required, link: cc-control}
  - {name: ATTESTER_ID, type: text, presence: required}
  - {name: PERIOD, type: text, presence: required}
---
kind: cc-evidence
mnemonic: CMPEV
key: [EVIDENCE_ID]
id-pattern: [^EVD-]
dated-by: business_date
fields:
  - {name: EVIDENCE_ID, type: id, presence: required}
  - {name: CONTROL_ID, type: id, presence: required, link: cc-control}
  - {name: TEST_ID, type: id, presence: required, link: cc-test}
  - {name: EVIDENCE_TYPE, type: text, presence: required, enum: [REPORT, SCREENSHOT, LOG_EXTRACT, SIGNED_FORM]}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `CMPTSP` (tests by result and tester); `CMPFNP` (findings by severity and status); `CMPCTP` (controls by type and risk). The BI models are "Control library", "Testing review", "Findings and attestations" (`tables/compliance/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py compliance_controls tally <kind> --by <FIELD>`, as in the earlier steps.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  tests-by-result:
    title: Tests by result
    word: CMPTSP
    source: bi.compliance_cc_test
    views:
    - id: tests-by-result-default
      rows: [RESULT]
      columns: [TESTER_ID]
      values:
      - {measure: Tests, as: Tests}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/compliance_controls/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your GRC tool's exports; once the issue lifecycle of the framework lands, findings become issues that are assigned and closed.
