<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: bi
minutes: 15
level: beginner
needs:
  modules: [workforce]
  data: [org-unit, headcount, movement]
-->
# workforce: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `workforce`, Install; then your module list, switch `workforce` on.

**From the command line:**

```
python tools/drishti.py module add workforce-0.1.1.dmod --reason "add workforce"
python tools/drishti.py module list
```

You should see `workforce 0.1.1` listed as installed.

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: workforce
landing: home:workforce   # the Home that opens first for `module workforce` and in the module switcher
requires:
  optional:
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    workforce:
    - org-unit
    - headcount
    - movement
    - absence
    - pay-band
```

## Step 2. Check and load the data

**In the UI:** Admin, Lakes lists the loaded `workforce` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py workforce verify
python tools/drishti.py workforce build --lake <lake folder>
```

Printed:

```
org-unit: 26 rows checked
headcount: 500 rows checked
movement: 300 rows checked
absence: 1995 rows checked
pay-band: 24 rows checked
```

`verify` prints one line per kind (org-unit, headcount, movement, absence, pay-band) and returns 0 when every key is present and unique. `build` writes Delta tables
`workforce.<kind>`, partitioned by `business_date`.

**YAML:** bind the lake in your `.ini`:

```ini
[lake.workforce]
root = <lake folder>
```

## Step 3. Open a record

**In the UI:** type `WFOU` in the command box, then `<GO>`: the list of organisation unit rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py workforce kinds
python tools/drishti.py workforce lookup org-unit <id>
```

Printed:

```
WFOU     org-unit       key ORG_UNIT_ID    Organisation unit
WFHC     headcount      key HC_ID          Headcount
WFMV     movement       key MV_ID          Movement
WFAB     absence        key AB_ID          Absence
WFPB     pay-band       key PAY_BAND_ID    Pay band
```

The `org-unit` record page (example `WFOU <id>`) shows: Name, Parent Unit Id, Level No, Legal Entity Id, Country Iso2, Admin1 Iso.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: org-unit
mnemonic: WFOU
key: [ORG_UNIT_ID]
id-pattern: [^OU-]
dated-by: business_date
fields:
  - {name: ORG_UNIT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: PARENT_UNIT_ID, type: id, presence: optional, link: org-unit}
  - {name: LEVEL_NO, type: integer, presence: required}
```

## Step 4. Walk the links

**In the UI:** `WFHC` opens headcount. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

The `headcount` record page (example `WFHC <id>`) shows: Employee Key, Org Unit Id, Job Family, Grade, Pay Band Id, Employment Type.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: headcount
mnemonic: WFHC
key: [HC_ID]
id-pattern: [^WF-HC-]
dated-by: business_date
fields:
  - {name: HC_ID, type: id, presence: required}
  - {name: EMPLOYEE_KEY, type: id, presence: required}
  - {name: ORG_UNIT_ID, type: id, presence: required, link: org-unit}
  - {name: JOB_FAMILY, type: code, presence: required}
```

**From the command line:**

```
python tools/drishti.py workforce kinds
```

## Step 5. Pivot and join

**In the UI:** Open the BI model `workforce` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py workforce verify`, as in step 2.

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.

**From the command line:**

```
python tools/drishti.py workforce verify
python tools/drishti.py workforce build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

