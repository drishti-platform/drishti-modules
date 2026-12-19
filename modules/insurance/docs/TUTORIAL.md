<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# insurance: tutorial

A hands-on walk from an empty site to a first answer, with the synthetic sample. About 15 minutes. Every step shows the UI, the command line and the YAML or Rachana behind it.

## Step 1. Generate and load the sample

**From the command line:**

```
python <module-dir>/tools/generate_data.py --out <module-dir>/data/testdata --days 3 --seed 1
python tools/drishti.py insurance build --lake insurance
python tools/drishti.py insurance verify
```

**In the UI:** Admin, Modules, insurance, Data, Build. **YAML:** the lake file `lakes/insurance.yaml` lists every table; the `[lake.insurance]` section of your `.ini` names where it lives.

You should see every kind loaded and `verify` report its rows checked.

## Step 2. Read one record

**In the UI:** type `INPL INS-P-P1000000` in the command bar and press `<GO>`.

**From the command line:** `python tools/drishti.py insurance lookup policy INS-P-P1000000`

**API:** `GET /m/insurance/api/policy/INS-P-P1000000`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

## Step 3. Pivot

**In the UI:** open the pivot preset `INMOV` (Claim movements by line). **YAML:** `console/pivot-presets.yaml` names its source `bi.insurance_claim_movement`, rows and values. **Rachana:**

```
loss-triangle | filter BASIS = "PAID" | pivot ACCIDENT_PERIOD by DEVELOPMENT_PERIOD sum AMOUNT
```

## Step 4. Use the BI model

Open BI, model `insurance`. The measures are plain sums, counts and ratios of supplied figures:

- Policies: `count(policy)`
- Gross premium: `sum(policy.GROSS_PREMIUM)`
- Sum insured: `sum(exposure.INSURED_VALUE)`
- Claims: `count(claim)`
- Movement amount: `sum(claim_movement.AMOUNT)`
- Triangle amount: `sum(loss_triangle.AMOUNT)`

## Step 5. Open the landing page

`module insurance` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.
