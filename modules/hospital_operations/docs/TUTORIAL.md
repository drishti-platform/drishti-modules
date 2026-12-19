<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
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

**From the command line:** `python tools/drishti.py hospital_operations lookup facility HOS-F-H01`

**API:** `GET /m/hospital_operations/api/facility/HOS-F-H01`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

## Step 3. Pivot

**In the UI:** open the pivot preset `HOOCC` (Occupancy by ward). **YAML:** `console/pivot-presets.yaml` names its source `bi.hospital_bed_census`, rows and values. **Rachana:**

```
bed-census | group by WARD_ID | sum BEDS_OCCUPIED, BEDS_OPEN
```

## Step 4. Use the BI model

Open BI, model `hospital_operations`. The measures are plain sums, counts and ratios of supplied figures:

- Beds open: `sum(bed_census.BEDS_OPEN)`
- Beds occupied: `sum(bed_census.BEDS_OCCUPIED)`
- Occupancy %: `ratio(sum(bed_census.BEDS_OCCUPIED), sum(bed_census.BEDS_OPEN))`
- Waiting: `sum(waiting_time.WAITING_COUNT)`
- Staffing cover: `ratio(sum(staffing.ACTUAL_FTE), sum(staffing.PLANNED_FTE))`
- Theatre use: `ratio(sum(theatre_session.USED_MIN), sum(theatre_session.PLANNED_MIN))`

## Step 5. Open the landing page

`module hospital_operations` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.
