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
  modules: [hospital_operations]
  data: [facility, ward, bed-census]
-->
# hospital_operations: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**From the command line:**

```
python <module-dir>/tools/generate_data.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py hospital_operations build --lake hospital
python tools/drishti.py hospital_operations verify
```

**In the UI:** Admin, Modules, hospital_operations, Data, Build. **YAML:** the lake file `lakes/hospital.yaml` lists every table; the `[lake.hospital]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**In the UI:** type `HOFA HOS-F-H01` in the command bar and press `<GO>`.

The `facility` record page (example `HOFA HOS-F-H01`) shows: Facility id, Name, Facility type, Country iso2, Admin1 iso, Lat.

**From the command line:** `python tools/drishti.py hospital_operations lookup facility HOS-F-H01`

**API:** `GET /m/hospital_operations/api/facility/HOS-F-H01`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: facility
mnemonic: HOFA
key: [FACILITY_ID]
id-pattern: [^HOS-F-]
dated-by: business_date
fields:
  - {name: FACILITY_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: FACILITY_TYPE, type: text, presence: required}
  - {name: COUNTRY_ISO2, type: text, presence: required}
```

## Step 3. Pivot

**In the UI:** open the pivot preset `HOOCC` (Occupancy by ward). **YAML:** `console/pivot-presets.yaml` names its source `bi.hospital_bed_census`, rows and values. **Rachana:**

```
bed-census | group by WARD_ID | sum BEDS_OCCUPIED, BEDS_OPEN
```

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py hospital_operations verify`, as in step 2.

## Step 4. Use the BI model

**In the UI:** Open BI, model `hospital_operations`. The measures are plain sums, counts and ratios of supplied figures:

- Beds open: `sum(bed_census.BEDS_OPEN)`
- Beds occupied: `sum(bed_census.BEDS_OCCUPIED)`
- Occupancy %: `ratio(sum(bed_census.BEDS_OCCUPIED), sum(bed_census.BEDS_OPEN))`
- Waiting: `sum(waiting_time.WAITING_COUNT)`
- Staffing cover: `ratio(sum(staffing.ACTUAL_FTE), sum(staffing.PLANNED_FTE))`
- Theatre use: `ratio(sum(theatre_session.USED_MIN), sum(theatre_session.PLANNED_MIN))`

**From the command line:**

A measure is asked from the command line with `python tools/drishti.py bi mq --model hospital_operations@1 --measures <measure name>`.

**YAML:** the model is `tables/*/hospital_operations.model.yaml`; its first measures:

```yaml
model: hospital_operations
measures: [Beds open, Beds occupied, Occupancy %, Waiting, Staffing cover]
```

## Step 5. Open the landing page

**In the UI:** `module hospital_operations` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

**From the command line:**

```
python tools/drishti.py module list
```

The module command opens the Home from the command box (`module hospital_operations`).

**YAML:** `module.yaml` declares the landing page:

```yaml
landing: home:hospital_operations
```

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.

**From the command line:**

```
python tools/drishti.py hospital_operations verify
python tools/drishti.py hospital_operations build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

