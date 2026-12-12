<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# compliance_controls: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow an obligation to its controls, tests, findings and evidence. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `compliance_controls`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add compliance_controls-0.1.0.dmod --reason "add compliance_controls"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py compliance_controls verify
python tools/drishti.py compliance_controls build --lake <lake folder>
```

```ini
[lake.compliance]
root = <lake folder>
```

`verify` prints the rows per kind (30 cc-obligation, 60 cc-control, 53 cc-test, 14 cc-finding, 22 cc-attestation, 38 cc-evidence). `build` writes Delta tables `compliance.<kind>` partitioned by `business_date`.

## Step 3. Obligations and controls

`CMPOB OBG-0001` shows an obligation; `CMPCT CTL-0001` a control that meets it.

**CLI:**

```
python tools/drishti.py compliance_controls tally cc-control --by CONTROL_TYPE
python tools/drishti.py compliance_controls tally cc-obligation --by CATEGORY
```

## Step 4. Tests

`CMPTS <id>` shows the result, the sample and the exceptions found, with the tester and a different reviewer.

**CLI:**

```
python tools/drishti.py compliance_controls tally cc-test --by RESULT
python tools/drishti.py compliance_controls verify --only cc-test
```

## Step 5. Findings

`CMPFN <id>` shows a finding from a failed test with its owner and due date. Open findings past their due date are what the Home counts.

**CLI:**

```
python tools/drishti.py compliance_controls tally cc-finding --by STATUS
```

## Step 6. Attestations and evidence

`CMPAT <id>` shows an owner's statement and who accepted it; `CMPEV <id>` an evidence reference with its SHA-256.

**CLI:**

```
python tools/drishti.py compliance_controls tally cc-attestation --by STATEMENT
```

## Step 7. Pivot and BI

Open a pivot preset: `CMPTSP` (tests by result and tester); `CMPFNP` (findings by severity and status); `CMPCTP` (controls by type and risk). The BI models are "Control library", "Testing review", "Findings and attestations" (`bi/tables/compliance/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/compliance_controls/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your GRC tool's exports; once the issue lifecycle of the framework lands, findings become issues that are assigned and closed.
