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
  modules: [public_finance]
  data: [pf-jurisdiction, budget-line, debt]
-->
# public_finance: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `public_finance`, Install; then your module list, switch `public_finance` on.

**From the command line:**

```
python tools/drishti.py module add public_finance-0.1.2.dmod --reason "add public_finance"
python tools/drishti.py module list
```

You should see `public_finance 0.1.2` listed as installed.

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: public_finance
landing: home:public_finance   # the Home that opens first for `module public_finance` and in the module switcher
requires:
  optional:
    economics: ">=1.0"
    geography: ">=0.1 <1"
provides:
  kinds:
    public_finance:
    - pf-jurisdiction
    - budget-line
    - spending
    - debt
    - award
```

## Step 2. Check and load the data

**In the UI:** Admin, Lakes lists the loaded `public_finance` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py public_finance verify
python tools/drishti.py public_finance build --lake <lake folder>
```

Printed:

```
pf-jurisdiction: 10 rows checked
budget-line: 660 rows checked
spending: 360 rows checked
debt: 100 rows checked
award: 3754 rows checked
```

`verify` prints one line per kind (pf-jurisdiction, budget-line, spending, debt, award) and returns 0 when every key is present and unique. `build` writes Delta tables
`public_finance.<kind>`, partitioned by `business_date`.

**YAML:** bind the lake in your `.ini`:

```ini
[lake.public_finance]
root = <lake folder>
```

## Step 3. Open a record

**In the UI:** type `PFJU` in the command box, then `<GO>`: the list of jurisdiction rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py public_finance kinds
python tools/drishti.py public_finance lookup pf-jurisdiction <id>
```

Printed:

```
PFJU     jurisdiction   key JURISDICTION_ID Jurisdiction
PFBL     budget-line    key BL_ID          Budget line
PFSP     spending       key SPEND_ID       Spending
PFDB     debt           key DEBT_ID        Debt
PFAW     award          key AWARD_KEY      Award
```

The `pf-jurisdiction` record page (example `PFJU <id>`) shows: Name, Level, Country Iso2, Admin1 Iso, Currency, Fiscal Year Start Mmdd.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: pf-jurisdiction
mnemonic: PFJU
key: [JURISDICTION_ID]
id-pattern: [^PF-J-]
dated-by: business_date
fields:
  - {name: JURISDICTION_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: LEVEL, type: code, presence: required}
  - {name: COUNTRY_ISO2, type: code, presence: required, link: country}
```

## Step 4. Walk the links

**In the UI:** `PFBL` opens budget line. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

The `budget-line` record page (example `PFBL <id>`) shows: Jurisdiction Id, Fiscal Year, Function Code, Function Name, Line Type, Version.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: budget-line
mnemonic: PFBL
key: [BL_ID]
id-pattern: [^PF-BL-]
dated-by: business_date
fields:
  - {name: BL_ID, type: id, presence: required}
  - {name: JURISDICTION_ID, type: id, presence: required, link: pf-jurisdiction}
  - {name: FISCAL_YEAR, type: integer, presence: required}
  - {name: FUNCTION_CODE, type: code, presence: required}
```

**From the command line:**

```
python tools/drishti.py public_finance kinds
```

## Step 5. Pivot and join

**In the UI:** Open the BI model `public_finance` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py public_finance verify`, as in step 2.

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.

**From the command line:**

```
python tools/drishti.py public_finance verify
python tools/drishti.py public_finance build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

