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
  modules: [clinical_trials]
  data: [study, site, enrolment]
-->
# clinical_trials: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**From the command line:**

```
python <module-dir>/tools/generate_data.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py clinical_trials build --lake trials
python tools/drishti.py clinical_trials verify
```

**In the UI:** Admin, Modules, clinical_trials, Data, Build. **YAML:** the lake file `lakes/trials.yaml` lists every table; the `[lake.trials]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**In the UI:** type `CTST TRL-S-NCT10000000` in the command bar and press `<GO>`.

The `study` record page (example `CTST TRL-S-NCT10000000`) shows: Study id, Nct id, Title, Sponsor, Sponsor class, Phase.

**From the command line:** `python tools/drishti.py clinical_trials lookup study TRL-S-NCT10000000`

**API:** `GET /m/clinical_trials/api/study/TRL-S-NCT10000000`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: study
mnemonic: CTST
key: [STUDY_ID]
id-pattern: [^TRL-S-]
dated-by: business_date
fields:
  - {name: STUDY_ID, type: id, presence: required}
  - {name: NCT_ID, type: text, presence: required}
  - {name: TITLE, type: text, presence: required}
  - {name: SPONSOR, type: text, presence: required, mask: row rule}
```

## Step 3. Pivot

**In the UI:** open the pivot preset `CTPHASE` (Studies by phase and status). **YAML:** `console/pivot-presets.yaml` names its source `bi.trials_study`, rows and values. **Rachana:**

```
study | filter STATUS = "RECRUITING" | group by PHASE | count
```

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py clinical_trials verify`, as in step 2.

## Step 4. Use the BI model

**In the UI:** Open BI, model `clinical_trials`. The measures are plain sums, counts and ratios of supplied figures:

- Studies: `count(study)`
- Sites: `count(site)`
- Enrolled: `sum(enrolment.ENROLLED)`
- Site target: `sum(enrolment.SITE_TARGET)`
- Enrolment %: `ratio(sum(enrolment.ENROLLED), sum(enrolment.SITE_TARGET))`

**From the command line:**

A measure is asked from the command line with `python tools/drishti.py bi mq --model clinical_trials@1 --measures <measure name>`.

**YAML:** the model is `tables/*/clinical_trials.model.yaml`; its first measures:

```yaml
model: clinical_trials
measures: [Studies, Sites, Enrolled, Site target, Enrolment %]
```

## Step 5. Open the landing page

**In the UI:** `module clinical_trials` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

**From the command line:**

```
python tools/drishti.py module list
```

The module command opens the Home from the command box (`module clinical_trials`).

**YAML:** `module.yaml` declares the landing page:

```yaml
landing: home:clinical_trials
```

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.

**From the command line:**

```
python tools/drishti.py clinical_trials verify
python tools/drishti.py clinical_trials build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

