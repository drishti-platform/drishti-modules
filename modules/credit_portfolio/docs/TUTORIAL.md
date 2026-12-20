<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit_portfolio: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a facility from its obligor to its balance, collateral and provision. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `credit_portfolio`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add credit_portfolio-<version>.dmod --reason "add credit_portfolio"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: credit_portfolio
landing: "home:credit_portfolio"
requires:
  optional:
    reference_data: ">=1.0 <2"
    geography: ">=0.1 <1"
    market_data: ">=1.0 <2"
provides:
  kinds:
    credit_portfolio:
      - credit-obligor
      - credit-facility
      - credit-balance
      - credit-rating-event
      - credit-provision
      - credit-collateral
```

## Step 2. Check and load the sample

**In the UI:** Admin, Lakes lists the loaded `credit_portfolio` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py credit_portfolio verify
python tools/drishti.py credit_portfolio build --lake <lake folder>
```

Printed:

```
credit-obligor: 80 rows checked
credit-facility: 140 rows checked
credit-balance: 700 rows checked
credit-rating-event: 16 rows checked
credit-provision: 140 rows checked
credit-collateral: 146 rows checked
```

**YAML:** bind the lake in your `.ini`:

```ini
[lake.credit]
root = <lake folder>
```

`verify` prints the rows per kind (80 credit-obligor, 140 credit-facility, 700 credit-balance, 16 credit-rating-event, 140 credit-provision, 146 credit-collateral). `build` writes Delta tables `credit.<kind>` partitioned by `business_date`.

## Step 3. Obligors and ratings

**In the UI:** `CRPOB COB-00001` shows an obligor: segment, sector, country and the internal and external ratings as supplied. The name is `•••` for a reader without `raw`.

The `credit-obligor` record page (example `CRPOB COB-00001`) shows: Name, Segment, Sector, Country iso2, Internal rating.

**From the command line:**

```
python tools/drishti.py credit_portfolio tally credit-obligor --by INTERNAL_RATING
```

Printed:

```
R04                               22
R03                               16
R05                               14
R06                                8
R08                                6
R07                                6
R09                                6
R02                                2
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: credit-obligor
mnemonic: CRPOB
key: [OBLIGOR_ID]
id-pattern: [^COB-]
dated-by: business_date
fields:
  - {name: OBLIGOR_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required, mask: redact}
  - {name: SEGMENT, type: text, presence: required, enum: [CORPORATE, SME, RETAIL, SOVEREIGN, FINANCIAL]}
  - {name: SECTOR, type: text, presence: required, enum: [ENERGY, UTILITIES, RETAIL, REAL_ESTATE, TECHNOLOGY, HEALTHCARE, TRANSPORT, MANUFACTURING, AGRICULTURE, FINANCIALS]}
```

## Step 4. Facilities and balances

**In the UI:** `CRPFC CFC-00001` shows a facility; `CRPBL <id>` its balance, arrears, bucket and stage as supplied.

The `credit-facility` record page (example `CRPFC CFC-00001`) shows: Facility type, Currency, Commitment, Origination date, Maturity date. The `credit-balance` record page (example `CRPBL CBL-00001-20261123`) shows: As of date, Outstanding usd, Accrued interest usd, Days past due, Delinquency bucket.

**From the command line:**

```
python tools/drishti.py credit_portfolio tally credit-balance --by DELINQUENCY_BUCKET --sum OUTSTANDING_USD
```

Printed:

```
CURRENT                          650   3,284,561,332.23
1-29                              17     363,028,643.47
30-59                             13     126,047,892.56
60-89                             10         471,688.62
90+                               10         869,955.32
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: credit-facility
mnemonic: CRPFC
key: [FACILITY_ID]
id-pattern: [^CFC-]
dated-by: business_date
fields:
  - {name: FACILITY_ID, type: id, presence: required}
  - {name: OBLIGOR_ID, type: id, presence: required, link: credit-obligor}
  - {name: FACILITY_TYPE, type: text, presence: required, enum: [TERM_LOAN, REVOLVER, MORTGAGE, CARD, OVERDRAFT, TRADE_FINANCE]}
  - {name: CURRENCY, type: text, presence: required, enum: [USD, EUR, GBP, CAD]}
---
kind: credit-balance
mnemonic: CRPBL
key: [BALANCE_ID]
id-pattern: [^CBL-]
dated-by: business_date
fields:
  - {name: BALANCE_ID, type: id, presence: required}
  - {name: FACILITY_ID, type: id, presence: required, link: credit-facility}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: OUTSTANDING_USD, type: amount, presence: required}
```

## Step 5. Provisions

**In the UI:** `CRPPV <id>` shows the supplied ECL with EAD, PD, LGD and the model name. The `ecl_check` calc reproduces EAD times PD times LGD for a comparison; the supplied figure stays the figure.

The `credit-provision` record page (example `CRPPV CPR-00001-20261123`) shows: As of date, Stage, Ead usd, Pd pct, Lgd pct.

**From the command line:**

```
python tools/drishti.py credit_portfolio tally credit-provision --by STAGE --sum ECL_USD
```

Printed:

```
STAGE_1                          133       4,425,030.96
STAGE_2                            5       2,267,433.60
STAGE_3                            2          44,314.39
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: credit-provision
mnemonic: CRPPV
key: [PROVISION_ID]
id-pattern: [^CPR-]
dated-by: business_date
fields:
  - {name: PROVISION_ID, type: id, presence: required}
  - {name: FACILITY_ID, type: id, presence: required, link: credit-facility}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: STAGE, type: text, presence: required, enum: [STAGE_1, STAGE_2, STAGE_3]}
```

## Step 6. Collateral and rating events

**In the UI:** `CRPCL <id>` shows collateral with its appraised value; `CRPRT <id>` a downgrade or upgrade with the old and new grade.

The `credit-collateral` record page (example `CRPCL CCL-00001`) shows: Collateral type, Value usd, Valuation date. The `credit-rating-event` record page (example `CRPRT CRE-00001`) shows: Event date, Old rating, New rating, Direction, Source type.

**From the command line:**

```
python tools/drishti.py credit_portfolio tally credit-rating-event --by DIRECTION
```

Printed:

```
DOWNGRADE                         11
UPGRADE                            5
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: credit-collateral
mnemonic: CRPCL
key: [COLLATERAL_ID]
id-pattern: [^CCL-]
dated-by: business_date
fields:
  - {name: COLLATERAL_ID, type: id, presence: required}
  - {name: FACILITY_ID, type: id, presence: required, link: credit-facility}
  - {name: COLLATERAL_TYPE, type: text, presence: required, enum: [REAL_ESTATE, CASH, SECURITIES, GUARANTEE, EQUIPMENT]}
  - {name: VALUE_USD, type: amount, presence: required}
---
kind: credit-rating-event
mnemonic: CRPRT
key: [RATING_EVENT_ID]
id-pattern: [^CRE-]
dated-by: business_date
fields:
  - {name: RATING_EVENT_ID, type: id, presence: required}
  - {name: OBLIGOR_ID, type: id, presence: required, link: credit-obligor}
  - {name: EVENT_DATE, type: date, presence: required}
  - {name: OLD_RATING, type: text, presence: required, enum: [R01, R02, R03, R04, R05, R06, R07, R08, R09, R10]}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `CRPBLP` (outstanding by delinquency bucket and stage); `CRPPVP` (ecl as supplied by stage and model); `CRPOBP` (obligors by internal rating and segment). The BI models are "Portfolio balances", "Provision view", "Obligor mix" (`tables/credit/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py credit_portfolio tally <kind> --by <FIELD>`, as in the earlier steps.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  balances-by-bucket:
    title: Balances by bucket and stage
    word: CRPBLP
    source: bi.credit_credit_balance
    views:
    - id: balances-by-bucket-default
      rows: [DELINQUENCY_BUCKET]
      columns: [STAGE]
      values:
      - {measure: Outstanding (USD), as: Outstanding (USD)}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/credit_portfolio/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your provisioning engine's output to `credit-provision`; join obligors to `reference_data` parties.
