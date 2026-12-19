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
python tools/drishti.py module add compliance_controls-0.1.0.dmod --reason "add compliance_controls"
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

```ini
[lake.compliance]
root = <lake folder>
```

`verify` prints the rows per kind (30 cc-obligation, 60 cc-control, 53 cc-test, 14 cc-finding, 22 cc-attestation, 38 cc-evidence). `build` writes Delta tables `compliance.<kind>` partitioned by `business_date`.

## Step 3. Obligations and controls

`CMPOB OBG-0001` shows an obligation; `CMPCT CTL-0001` a control that meets it.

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

## Step 4. Tests

`CMPTS <id>` shows the result, the sample and the exceptions found, with the tester and a different reviewer.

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

## Step 5. Findings

`CMPFN <id>` shows a finding from a failed test with its owner and due date. Open findings past their due date are what the Home counts.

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

## Step 6. Attestations and evidence

`CMPAT <id>` shows an owner's statement and who accepted it; `CMPEV <id>` an evidence reference with its SHA-256.

**From the command line:**

```
python tools/drishti.py compliance_controls tally cc-attestation --by STATEMENT
```

Printed:

```
EFFECTIVE                         19
EFFECTIVE_WITH_EXCEPTIONS          3
```

## Step 7. Pivot and BI

Open a pivot preset: `CMPTSP` (tests by result and tester); `CMPFNP` (findings by severity and status); `CMPCTP` (controls by type and risk). The BI models are "Control library", "Testing review", "Findings and attestations" (`tables/compliance/`).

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

```
python modules/compliance_controls/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your GRC tool's exports; once the issue lifecycle of the framework lands, findings become issues that are assigned and closed.
