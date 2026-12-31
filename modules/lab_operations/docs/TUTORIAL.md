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
  modules: [lab_operations]
  data: [instrument, sample, run]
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

The `instrument` record page (example `LBIN LAB-I-I01`) shows: Instrument id, Name, Instrument type, Lab site, Country iso2, Commissioned.

**From the command line:** `python tools/drishti.py lab_operations lookup instrument LAB-I-I01`

**API:** `GET /m/lab_operations/api/instrument/LAB-I-I01`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: instrument
mnemonic: LBIN
key: [INSTRUMENT_ID]
id-pattern: [^LAB-I-]
dated-by: business_date
fields:
  - {name: INSTRUMENT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: INSTRUMENT_TYPE, type: text, presence: required}
  - {name: LAB_SITE, type: text, presence: required}
```

## Step 3. Pivot

**In the UI:** open the pivot preset `LBSAMP` (Samples by type and status). **YAML:** `console/pivot-presets.yaml` names its source `bi.lab_sample`, rows and values. **Rachana:**

```
qc-result | filter RESULT = "FAIL" | group by INSTRUMENT_ID | count
```

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py lab_operations verify`, as in step 2.

## Step 4. Use the BI model

**In the UI:** Open BI, model `lab_operations`. The measures are plain sums, counts and ratios of supplied figures:

- Samples: `count(sample)`
- Runs: `count(run)`
- Samples in runs: `sum(run.SAMPLE_COUNT)`
- QC results: `count(qc_result)`

**From the command line:**

A measure is asked from the command line with `python tools/drishti.py bi mq --model lab_operations@1 --measures <measure name>`.

**YAML:** the model is `tables/*/lab_operations.model.yaml`; its first measures:

```yaml
model: lab_operations
measures: [Samples, Runs, Samples in runs, QC results]
```

## Step 5. Open the landing page

**In the UI:** `module lab_operations` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

**From the command line:**

```
python tools/drishti.py module list
```

The module command opens the Home from the command box (`module lab_operations`).

**YAML:** `module.yaml` declares the landing page:

```yaml
landing: home:lab_operations
```

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.

**From the command line:**

```
python tools/drishti.py lab_operations verify
python tools/drishti.py lab_operations build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

