<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate_and_emissions: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
Built in 0.1.0 (compiled, not yet run on a server); the data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `climate_and_emissions`, Install; then your module list, switch `climate_and_emissions` on.

**CLI:**

```
python tools/drishti.py module add climate_and_emissions-0.1.0.dmod --reason "add climate_and_emissions"
python tools/drishti.py module list
```

You should see `climate_and_emissions 0.1.0` listed as installed.

## Step 2. Check and load the data

```
python tools/drishti.py climate_and_emissions verify
python tools/drishti.py climate_and_emissions build --lake <lake folder>
```

`verify` prints one line per kind (emission-country, emission-asset, hazard-zone, corporate-emission, financed-emission) and returns 0 when every key is present and unique. `build` writes Delta tables
`climate.<kind>`, partitioned by `business_date`.

## Step 3. Open a record

**UI:** type `CLEC` in the command box, then `<GO>`: the list of country emissions rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py climate_and_emissions kinds
python tools/drishti.py climate_and_emissions lookup emission-country <id>
```

## Step 4. Walk the links

`CLEA` opens facility emissions. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

## Step 5. Pivot and join

Open the BI model `climate_and_emissions` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.
