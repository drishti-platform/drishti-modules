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
  modules: [insurance]
  data: [policy, claim, treaty]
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

The `policy` record page (example `INPL INS-P-P1000000`) shows: Policy id, Policy no, Line of business, Business unit, Inception date, Expiry date.

**From the command line:** `python tools/drishti.py insurance lookup policy INS-P-P1000000`

**API:** `GET /m/insurance/api/policy/INS-P-P1000000`.

Sensitive columns (see the DATA_GUIDE) show masked unless your role may unmask them.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: policy
mnemonic: INPL
key: [POLICY_ID]
id-pattern: [^INS-P-]
dated-by: business_date
fields:
  - {name: POLICY_ID, type: id, presence: required}
  - {name: POLICY_NO, type: text, presence: required}
  - {name: INSURED_NAME, type: text, presence: required, mask: redact}
  - {name: LINE_OF_BUSINESS, type: text, presence: required, mask: row rule}
  - {name: BUSINESS_UNIT, type: text, presence: optional, mask: row rule}
  - {name: GROSS_PREMIUM, type: amount, presence: required, mask: row rule}
```

## Step 3. Pivot

**In the UI:** open the pivot preset `INMOV` (Claim movements by line). **YAML:** `console/pivot-presets.yaml` names its source `bi.insurance_claim_movement`, rows and values. **Rachana:**

```
loss-triangle | filter BASIS = "PAID" | pivot ACCIDENT_PERIOD by DEVELOPMENT_PERIOD sum AMOUNT
```

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py insurance verify`, as in step 2.

## Step 4. Use the BI model

**In the UI:** Open BI, model `insurance`. The measures are plain sums, counts and ratios of supplied figures:

- Policies: `count(policy)`
- Gross premium: `sum(policy.GROSS_PREMIUM)`
- Sum insured: `sum(exposure.INSURED_VALUE)`
- Claims: `count(claim)`
- Movement amount: `sum(claim_movement.AMOUNT)`
- Triangle amount: `sum(loss_triangle.AMOUNT)`

**From the command line:**

A measure is asked from the command line with `python tools/drishti.py bi mq --model insurance@1 --measures <measure name>`.

**YAML:** the model is `tables/*/insurance.model.yaml`; its first measures:

```yaml
model: insurance
measures: [Policies, Gross premium, Sum insured, Claims, Movement amount]
```

## Step 5. Open the landing page

**In the UI:** `module insurance` (or the module switcher) opens the Home: freshness by table and what needs you. The framework reads `landing:` and checks it (conformance C17).

**From the command line:**

```
python tools/drishti.py module list
```

The module command opens the Home from the command box (`module insurance`).

**YAML:** `module.yaml` declares the landing page:

```yaml
landing: home:insurance
```

## Step 6. Bring your own data

Write your extracts as JSONL following the contracts in the DATA_GUIDE, name each file `<kind>.<YYYY-MM-DD>.jsonl.gz` (or pass `--as-of`), and load them with the framework loader into the same tables. Synthetic data is only a stand-in; no real personal data belongs in a shared or committed lake.

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.

**From the command line:**

```
python tools/drishti.py insurance verify
python tools/drishti.py insurance build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

