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
  modules: [climate_and_emissions]
  data: [emission-country, emission-asset, hazard-zone]
-->
# climate_and_emissions: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `climate_and_emissions`, Install; then your module list, switch `climate_and_emissions` on.

**From the command line:**

```
python tools/drishti.py module add climate_and_emissions-0.1.2.dmod --reason "add climate_and_emissions"
python tools/drishti.py module list
```

You should see `climate_and_emissions 0.1.2` listed as installed.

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

**In the UI:** Admin, Lakes lists the loaded `climate_and_emissions` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.climate]
root = <lake folder>
```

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

The `emission-country` record page (example `CLEC <id>`) shows: Country Iso2, Year, Sector, Gas, Emissions Kt, Source Version.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: emission-country
mnemonic: CLEC
key: [EC_ID]
id-pattern: [^CLM-EC-]
dated-by: business_date
fields:
  - {name: EC_ID, type: id, presence: required}
  - {name: COUNTRY_ISO2, type: code, presence: required, link: country}
  - {name: YEAR, type: integer, presence: required}
  - {name: SECTOR, type: code, presence: required}
```

## Step 4. Walk the links

**In the UI:** `CLEA` opens facility emissions. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

The `emission-asset` record page (example `CLEA <id>`) shows: Asset Id, Name, Sector, Subsector, Country Iso2, Admin1 Iso.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: emission-asset
mnemonic: CLEA
key: [EA_ID]
id-pattern: [^CLM-EA-]
dated-by: business_date
fields:
  - {name: EA_ID, type: id, presence: required}
  - {name: ASSET_ID, type: text, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: SECTOR, type: code, presence: required}
```

**From the command line:**

```
python tools/drishti.py climate_and_emissions kinds
```

## Step 5. Pivot and join

**In the UI:** Open the BI model `climate_and_emissions` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py climate_and_emissions verify`, as in step 2.

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.

**From the command line:**

```
python tools/drishti.py climate_and_emissions verify
python tools/drishti.py climate_and_emissions build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

