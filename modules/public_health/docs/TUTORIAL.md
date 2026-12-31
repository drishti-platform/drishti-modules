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
  modules: [geography, public_health]
  data: [indicator, indicator-value, surveillance-count]
-->
# public_health: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**From the command line:**

```
python <module-dir>/tools/generate_data.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py public_health build --lake phealth
python tools/drishti.py public_health verify
```

**In the UI:** Admin, Modules, public_health, Data, Build. **YAML:** the lake file `lakes/phealth.yaml` lists every table; the `[lake.phealth]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**In the UI:** type `PHIN PH-I-SYN_LIFE_EXP` in the command bar and press `<GO>`.

The `indicator` record page (example `PHIN PH-I-SYN_LIFE_EXP`) shows: Indicator id, Indicator code, Name, Theme, Unit, Definition.

**From the command line:** `python tools/drishti.py public_health lookup indicator PH-I-SYN_LIFE_EXP`

**API:** `GET /m/public_health/api/indicator/PH-I-SYN_LIFE_EXP`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: indicator
mnemonic: PHIN
key: [INDICATOR_ID]
id-pattern: [^PH-I-]
dated-by: business_date
fields:
  - {name: INDICATOR_ID, type: id, presence: required}
  - {name: INDICATOR_CODE, type: text, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: THEME, type: text, presence: required}
```

## Step 3. Pivot

**In the UI:** open the pivot preset `PHCASE` (Cases by country). **YAML:** `console/pivot-presets.yaml` names its source `bi.phealth_surveillance_count`, rows and values. **Rachana:**

```
surveillance-count | filter DISEASE_CODE = "MEASLES" | group by COUNTRY_ISO2 | sum CASES
```

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py public_health verify`, as in step 2.

## Step 4. Use the BI model

**In the UI:** Open BI, model `public_health`. The measures are plain sums, counts and ratios of supplied figures:

- Indicators: `count(indicator)`
- Indicator values: `count(indicator_value)`
- Cases: `sum(surveillance_count.CASES)`
- Deaths: `sum(surveillance_count.DEATHS)`
- Average coverage %: `avg(vaccination.COVERAGE_PCT)`

**From the command line:**

A measure is asked from the command line with `python tools/drishti.py bi mq --model public_health@1 --measures <measure name>`.

**YAML:** the model is `tables/*/public_health.model.yaml`; its first measures:

```yaml
model: public_health
measures: [Indicators, Indicator values, Cases, Deaths, Average coverage %]
```

## Step 5. Open the landing page

**In the UI:** `module public_health` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

**From the command line:**

```
python tools/drishti.py module list
```

The module command opens the Home from the command box (`module public_health`).

**YAML:** `module.yaml` declares the landing page:

```yaml
landing: home:public_health
```

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.

**From the command line:**

```
python tools/drishti.py public_health verify
python tools/drishti.py public_health build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

