<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab_operations: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**From the command line:**

```
python <module-dir>/tools/generate_data.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py lab_operations build --lake lab
python tools/drishti.py lab_operations verify
```

**In the UI:** Admin, Modules, lab_operations, Data, Build. **YAML:** the lake file `lakes/lab.yaml` lists every table; the `[lake.lab]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**In the UI:** type `LBIN LAB-I-I01` in the command bar and press `<GO>`.

**From the command line:** `python tools/drishti.py lab_operations lookup instrument LAB-I-I01`

**API:** `GET /m/lab_operations/api/instrument/LAB-I-I01`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

## Step 3. Pivot

**In the UI:** open the pivot preset `LBSAMP` (Samples by type and status). **YAML:** `console/pivot-presets.yaml` names its source `bi.lab_sample`, rows and values. **Rachana:**

```
qc-result | filter RESULT = "FAIL" | group by INSTRUMENT_ID | count
```

## Step 4. Use the BI model

Open BI, model `lab_operations`. The measures are plain sums, counts and ratios of supplied figures:

- Samples: `count(sample)`
- Runs: `count(run)`
- Samples in runs: `sum(run.SAMPLE_COUNT)`
- QC results: `count(qc_result)`

## Step 5. Open the landing page

`module lab_operations` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.
