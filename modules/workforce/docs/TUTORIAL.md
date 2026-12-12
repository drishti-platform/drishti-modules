<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# workforce: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
Built in 0.1.0 (compiled, not yet run on a server); the data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `workforce`, Install; then your module list, switch `workforce` on.

**CLI:**

```
python tools/drishti.py module add workforce-0.1.0.dmod --reason "add workforce"
python tools/drishti.py module list
```

You should see `workforce 0.1.0` listed as installed.

## Step 2. Check and load the data

```
python tools/drishti.py workforce verify
python tools/drishti.py workforce build --lake <lake folder>
```

`verify` prints one line per kind (org-unit, headcount, movement, absence, pay-band) and returns 0 when every key is present and unique. `build` writes Delta tables
`workforce.<kind>`, partitioned by `business_date`.

## Step 3. Open a record

**UI:** type `WFOU` in the command box, then `<GO>`: the list of organisation unit rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py workforce kinds
python tools/drishti.py workforce lookup org-unit <id>
```

## Step 4. Walk the links

`WFHC` opens headcount. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

## Step 5. Pivot and join

Open the BI model `workforce` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.
