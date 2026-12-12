<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit_portfolio: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a facility from its obligor to its balance, collateral and provision. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `credit_portfolio`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add credit_portfolio-0.1.0.dmod --reason "add credit_portfolio"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py credit_portfolio verify
python tools/drishti.py credit_portfolio build --lake <lake folder>
```

```ini
[lake.credit]
root = <lake folder>
```

`verify` prints the rows per kind (80 credit-obligor, 140 credit-facility, 700 credit-balance, 16 credit-rating-event, 140 credit-provision, 146 credit-collateral). `build` writes Delta tables `credit.<kind>` partitioned by `business_date`.

## Step 3. Obligors and ratings

`CRPOB COB-00001` shows an obligor: segment, sector, country and the internal and external ratings as supplied. The name is `•••` for a reader without `raw`.

**CLI:**

```
python tools/drishti.py credit_portfolio tally credit-obligor --by INTERNAL_RATING
```

## Step 4. Facilities and balances

`CRPFC CFC-00001` shows a facility; `CRPBL <id>` its balance, arrears, bucket and stage as supplied.

**CLI:**

```
python tools/drishti.py credit_portfolio tally credit-balance --by DELINQUENCY_BUCKET --sum OUTSTANDING_USD
```

## Step 5. Provisions

`CRPPV <id>` shows the supplied ECL with EAD, PD, LGD and the model name. The `ecl_check` calc reproduces EAD times PD times LGD for a comparison; the supplied figure stays the figure.

**CLI:**

```
python tools/drishti.py credit_portfolio tally credit-provision --by STAGE --sum ECL_USD
```

## Step 6. Collateral and rating events

`CRPCL <id>` shows collateral with its appraised value; `CRPRT <id>` a downgrade or upgrade with the old and new grade.

**CLI:**

```
python tools/drishti.py credit_portfolio tally credit-rating-event --by DIRECTION
```

## Step 7. Pivot and BI

Open a pivot preset: `CRPBLP` (outstanding by delinquency bucket and stage); `CRPPVP` (ecl as supplied by stage and model); `CRPOBP` (obligors by internal rating and segment). The BI models are "Portfolio balances", "Provision view", "Obligor mix" (`bi/tables/credit/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/credit_portfolio/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your provisioning engine's output to `credit-provision`; join obligors to `reference_data` parties.
