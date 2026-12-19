<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate_and_emissions: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `climate_and_emissions`, Install; then your module list, switch `climate_and_emissions` on.

**From the command line:**

```
python tools/drishti.py module add climate_and_emissions-0.1.0.dmod --reason "add climate_and_emissions"
python tools/drishti.py module list
```

You should see `climate_and_emissions 0.1.0` listed as installed.

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: climate_and_emissions
landing: home:climate_and_emissions   # the Home that opens first for `module climate_and_emissions` and in the module switcher
requires:
  geography: ">=0.1 <1"
  optional:
    economics: ">=1.0"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    climate_and_emissions:
    - emission-country
    - emission-asset
    - hazard-zone
    - corporate-emission
    - financed-emission
```

## Step 2. Check and load the data

```
python tools/drishti.py climate_and_emissions verify
python tools/drishti.py climate_and_emissions build --lake <lake folder>
```

Printed:

```
emission-country: 1620 rows checked
emission-asset: 2000 rows checked
hazard-zone: 493 rows checked
corporate-emission: 2700 rows checked
financed-emission: 357 rows checked
```

`verify` prints one line per kind (emission-country, emission-asset, hazard-zone, corporate-emission, financed-emission) and returns 0 when every key is present and unique. `build` writes Delta tables
`climate.<kind>`, partitioned by `business_date`.

## Step 3. Open a record

**In the UI:** type `CLEC` in the command box, then `<GO>`: the list of country emissions rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py climate_and_emissions kinds
python tools/drishti.py climate_and_emissions lookup emission-country <id>
```

Printed:

```
CLEC     emission-country key EC_ID          Country emissions
CLEA     emission-asset key EA_ID          Facility emissions
CLHZ     hazard-zone    key HZ_ID          Hazard zone
CLCO     corporate-emission key CE_ID          Corporate emissions
CLFE     financed-emission key FE_ID          Financed emissions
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
