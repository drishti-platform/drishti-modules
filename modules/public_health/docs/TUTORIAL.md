<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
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

**From the command line:** `python tools/drishti.py public_health lookup indicator PH-I-SYN_LIFE_EXP`

**API:** `GET /m/public_health/api/indicator/PH-I-SYN_LIFE_EXP`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

## Step 3. Pivot

**In the UI:** open the pivot preset `PHCASE` (Cases by country). **YAML:** `console/pivot-presets.yaml` names its source `bi.phealth_surveillance_count`, rows and values. **Rachana:**

```
surveillance-count | filter DISEASE_CODE = "MEASLES" | group by COUNTRY_ISO2 | sum CASES
```

## Step 4. Use the BI model

Open BI, model `public_health`. The measures are plain sums, counts and ratios of supplied figures:

- Indicators: `count(indicator)`
- Indicator values: `count(indicator_value)`
- Cases: `sum(surveillance_count.CASES)`
- Deaths: `sum(surveillance_count.DEATHS)`
- Average coverage %: `avg(vaccination.COVERAGE_PCT)`

## Step 5. Open the landing page

`module public_health` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.
