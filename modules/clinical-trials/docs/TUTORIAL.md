<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# clinical-trials: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**CLI**

```
python <module-dir>/tools/generate_clinical_trials.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py clinical-trials build --lake trials
python tools/drishti.py clinical-trials verify
```

**UI:** Admin, Modules, clinical-trials, Data, Build. **YAML:** the lake file `lakes/trials.yaml` lists every table; the `[lake.trials]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**UI:** type `CTST TRL-S-NCT10000000` in the command bar and press `<GO>`.

**CLI:** `python tools/drishti.py clinical-trials lookup study TRL-S-NCT10000000`

**API:** `GET /m/clinical-trials/api/study/TRL-S-NCT10000000`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

## Step 3. Pivot

**UI:** open the pivot preset `CTPHASE` (Studies by phase and status). **YAML:** `console/pivot-presets.yaml` names its source `bi.trials_study`, rows and values. **Rachana:**

```
study | filter STATUS = "RECRUITING" | group by PHASE | count
```

## Step 4. Use the BI model

Open BI, model `clinical-trials`. The measures are plain sums, counts and ratios of supplied figures:

- Studies: `count(study)`
- Sites: `count(site)`
- Enrolled: `sum(enrolment.ENROLLED)`
- Site target: `sum(enrolment.SITE_TARGET)`
- Enrolment %: `ratio(sum(enrolment.ENROLLED), sum(enrolment.SITE_TARGET))`

## Step 5. Open the landing page

`module clinical-trials` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` from i9f; until then open the Home `clinical-trials` from the Home menu.

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.
