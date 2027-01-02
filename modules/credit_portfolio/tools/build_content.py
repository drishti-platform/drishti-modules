# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The credit_portfolio module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/credit_portfolio/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

STAGES = ["STAGE_1", "STAGE_2", "STAGE_3"]
K_ = {
    "credit-obligor": K("CRPOB", "Credit obligor", "A borrower with its segment, sector, country and the internal and external ratings the rating systems supplied.", "OBLIGOR_ID", "COB", """
OBLIGOR_ID id R Obligor id: COB- and a number
NAME text R:redact Name (invented in the sample; personal for a retail borrower)
SEGMENT code R CORPORATE, SME, RETAIL, SOVEREIGN or FINANCIAL
SECTOR code R The sector as classified by the bank
COUNTRY_ISO2 code R Country (joins to geography)
INTERNAL_RATING code R The bank's internal rating grade (R01 best to R10 worst) as the rating system supplied it
RATING_DATE date R Date of that rating
EXTERNAL_RATING code O An external agency rating as supplied
PARTY_REF id O Link to the reference_data party (optional module)
""", dated="dated snapshot", enums={"SEGMENT": ["CORPORATE", "SME", "RETAIL", "SOVEREIGN", "FINANCIAL"], "SECTOR": gen.SECTORS, "INTERNAL_RATING": gen.RATINGS}, see=["credit-facility", "credit-rating-event"],
                       bi=["SEGMENT", "SECTOR", "COUNTRY_ISO2", "INTERNAL_RATING", "EXTERNAL_RATING"], retention=40),
    "credit-facility": K("CRPFC", "Credit facility", "A loan, revolver, mortgage, card or other facility with its commitment, term and status.", "FACILITY_ID", "CFC", """
FACILITY_ID id R Facility id: CFC- and a number
OBLIGOR_ID id R The borrower
FACILITY_TYPE code R TERM_LOAN, REVOLVER, MORTGAGE, CARD, OVERDRAFT or TRADE_FINANCE
CURRENCY code R ISO 4217 currency of the commitment
COMMITMENT amount R Committed amount in the facility currency
ORIGINATION_DATE date R Date originated
MATURITY_DATE date R Contractual maturity
STATUS code R ACTIVE, WATCH or DEFAULTED, as the credit system supplied it
""", dated="dated snapshot", links={"OBLIGOR_ID": "credit-obligor"}, enums={"FACILITY_TYPE": ["TERM_LOAN", "REVOLVER", "MORTGAGE", "CARD", "OVERDRAFT", "TRADE_FINANCE"], "STATUS": ["ACTIVE", "WATCH", "DEFAULTED"], "CURRENCY": ["USD", "EUR", "GBP", "CAD"]},
                        ranges={"COMMITMENT": (0, None)}, name="FACILITY_TYPE", rules=[{"type": "order", "a": "ORIGINATION_DATE", "b": "MATURITY_DATE", "text": "a facility matures after it is originated"}],
                        see=["credit-balance", "credit-provision", "credit-collateral"], bi=["FACILITY_TYPE", "STATUS", "CURRENCY", "COMMITMENT"], retention=40),
    "credit-balance": K("CRPBL", "Credit balance", "A facility's outstanding balance, arrears and the delinquency bucket and stage as supplied for a business date.", "BALANCE_ID", "CBL", """
BALANCE_ID id R Balance id: CBL-, the facility number and the date
FACILITY_ID id R The facility
AS_OF_DATE date R The business date
OUTSTANDING_USD amount(USD) R Outstanding balance in US dollars as supplied
ACCRUED_INTEREST_USD amount(USD) R Accrued interest in US dollars as supplied
DAYS_PAST_DUE integer R Days past due as supplied
DELINQUENCY_BUCKET code R CURRENT, 1-29, 30-59, 60-89 or 90+
STAGE code R STAGE_1, STAGE_2 or STAGE_3 as the provisioning process supplied it
""", links={"FACILITY_ID": "credit-facility"}, enums={"DELINQUENCY_BUCKET": gen.BUCKETS, "STAGE": STAGES}, ranges={"DAYS_PAST_DUE": (0, None), "OUTSTANDING_USD": (0, None)}, name="DELINQUENCY_BUCKET",
                       see=["credit-facility", "credit-provision"], bi=["DELINQUENCY_BUCKET", "STAGE", "AS_OF_DATE", "OUTSTANDING_USD", "DAYS_PAST_DUE"]),
    "credit-rating-event": K("CRPRT", "Rating event", "A change of an obligor's rating, with the old and new grade as supplied.", "RATING_EVENT_ID", "CRE", """
RATING_EVENT_ID id R Event id: CRE- and a number
OBLIGOR_ID id R The obligor
EVENT_DATE date R Date of the change
OLD_RATING code R The grade before
NEW_RATING code R The grade after
DIRECTION code R UPGRADE or DOWNGRADE, as the rating system classed it
SOURCE_TYPE code R INTERNAL or EXTERNAL
""", links={"OBLIGOR_ID": "credit-obligor"}, enums={"OLD_RATING": gen.RATINGS, "NEW_RATING": gen.RATINGS, "DIRECTION": ["UPGRADE", "DOWNGRADE"], "SOURCE_TYPE": ["INTERNAL", "EXTERNAL"]}, name="DIRECTION",
                           see=["credit-obligor"], bi=["DIRECTION", "SOURCE_TYPE", "NEW_RATING"]),
    "credit-provision": K("CRPPV", "Credit provision", "The expected credit loss of a facility with its inputs (exposure, probability of default, loss given default) exactly as the provisioning engine supplied them.", "PROVISION_ID", "CPR", """
PROVISION_ID id R Provision id: CPR-, the facility number and the date
FACILITY_ID id R The facility
AS_OF_DATE date R The business date
STAGE code R STAGE_1, STAGE_2 or STAGE_3 as supplied
EAD_USD amount(USD) R Exposure at default as supplied
PD_PCT amount R Probability of default in percent as supplied by the engine
LGD_PCT amount R Loss given default in percent as supplied by the engine
ECL_USD amount(USD) R Expected credit loss as supplied by the engine; never modelled here
MODEL_NAME text R The provisioning model that supplied it
""", links={"FACILITY_ID": "credit-facility"}, enums={"STAGE": STAGES}, ranges={"PD_PCT": (0, 100), "LGD_PCT": (0, 100), "ECL_USD": (0, None)}, name="MODEL_NAME", see=["credit-facility", "credit-balance"],
                         bi=["STAGE", "MODEL_NAME", "AS_OF_DATE", "EAD_USD", "ECL_USD", "PD_PCT", "LGD_PCT"]),
    "credit-collateral": K("CRPCL", "Credit collateral", "A piece of collateral or a guarantee securing a facility, with the value as appraised and supplied.", "COLLATERAL_ID", "CCL", """
COLLATERAL_ID id R Collateral id: CCL- and a number
FACILITY_ID id R The facility it secures
COLLATERAL_TYPE code R REAL_ESTATE, CASH, SECURITIES, GUARANTEE or EQUIPMENT
VALUE_USD amount(USD) R The appraised value in US dollars as supplied
VALUATION_DATE date R Date of the appraisal
""", dated="dated snapshot", links={"FACILITY_ID": "credit-facility"}, enums={"COLLATERAL_TYPE": ["REAL_ESTATE", "CASH", "SECURITIES", "GUARANTEE", "EQUIPMENT"]}, ranges={"VALUE_USD": (0, None)},
                          name="COLLATERAL_TYPE", see=["credit-facility"], bi=["COLLATERAL_TYPE", "VALUATION_DATE", "VALUE_USD"], retention=40),
}

S = {
    "version": "0.1.4", "changes": [("0.1.4", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.3", 'Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "credit_portfolio", "domain": "credit", "code": "CRP", "title": "Credit portfolio", "menu": "credit", "icon": "bank", "personal": True,
    "about": "Loans, ratings, collateral, delinquency and provision inputs as supplied: obligors, facilities, balances, rating events, expected credit loss",
    "intro": "The credit book as the credit systems supply it: obligors and their ratings, facilities, daily balances with arrears and stage, rating events, collateral, and the expected-credit-loss inputs and result. "
             "**The module does not rate, stage or model.** Ratings, stages, PD, LGD and ECL are as the rating and provisioning systems supplied them; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models. A reader moves from an obligor to its facilities, from a facility to its balances, collateral and provision, and sees each figure with its source model. "
            "`ecl_check` and `credit_coverage` (calc) reproduce the product of EAD, PD and LGD or the coverage ratio as plain arithmetic for a check against the supplied figure. Names are masked for a reader without the `raw` permission.",
    "lens_title": "Drishti Credit", "lens_about": "The credit book, ratings, delinquency, collateral and provisions as the credit systems supply them. Nothing is rated or modelled here",
    "home_about": "Balances by delinquency bucket and stage, rating downgrades, provisions: freshness by table and what needs you",
    "placeholder": "CRPOB <obligor id>, CRPFC <facility id>, CRPPV <provision id>  then <GO>",
    "optional": {"reference_data": ">=1.0 <2", "geography": ">=0.1 <1", "market_data": ">=1.0 <2"}, "pack_fields": ["FACILITY_ID"],   # another module uses the name for its own kind: this pack's links only
    "optional_kinds": {"reference_data": ["party"], "geography": ["country"]},
    "dep_optional": "`reference_data` (an obligor's party), `geography` (country joins), `market_data` (reconciling the supplied USD amounts with FX); without them those joins are off and say which data was not found.",
    "customer_source": "The loan, rating, collateral and provisioning systems (exports as JSONL)",
    "sources_text": "No public source. A site loads its obligor and facility master, daily balances, rating events, the collateral register and the provisioning engine's output, one JSONL file per table and business date.",
    "joins": "- `PARTY_REF` of an obligor joins to the `party` kind of `reference_data`; `COUNTRY_ISO2` joins to `geography.country`.\n- `limits`: a limit's scope can name an obligor, sector or country; the utilisation figure is the limit module's.",
    "as_supplied": "INTERNAL_RATING, STAGE, PD_PCT, LGD_PCT, EAD_USD and ECL_USD are the rating and provisioning systems' own; the module never rates, stages, models or re-computes them.",
    "safety": ["**Ratings, stages, PD, LGD and ECL are as supplied.** The module shows them with the model that supplied them; it does not rate, stage or provision.", "**Names are masked by default** for readers without the `raw` permission.", "**Synthetic data only** is committed."],
    "roles": [("credit-analyst", list(K_), {}), ("credit-restricted", list(K_), {"credit-obligor": "SEGMENT <> 'RETAIL'"})],
    "use_text": "**Following a loan.** `CRPOB <id>` shows an obligor with its rating as supplied; `CRPFC <id>` a facility; `CRPBL <id>` a balance with days past due, bucket and stage; `CRPPV <id>` the ECL with exposure, PD, LGD and the model that supplied them; "
                "`CRPCL <id>` collateral; `CRPRT <id>` a rating change. The Home counts balances by bucket and stage.",
    "tutorial_goal": "follow a facility from its obligor to its balance, collateral and provision.",
    "scenarios": [
        ("Obligors and ratings", "`CRPOB COB-00001` shows an obligor: segment, sector, country and the internal and external ratings as supplied. The name is `•••` for a reader without `raw`.", "python tools/drishti.py credit_portfolio tally credit-obligor --by INTERNAL_RATING"),
        ("Facilities and balances", "`CRPFC CFC-00001` shows a facility; `CRPBL <id>` its balance, arrears, bucket and stage as supplied.", "python tools/drishti.py credit_portfolio tally credit-balance --by DELINQUENCY_BUCKET --sum OUTSTANDING_USD"),
        ("Provisions", "`CRPPV <id>` shows the supplied ECL with EAD, PD, LGD and the model name. The `ecl_check` calc reproduces EAD times PD times LGD for a comparison; the supplied figure stays the figure.", "python tools/drishti.py credit_portfolio tally credit-provision --by STAGE --sum ECL_USD"),
        ("Collateral and rating events", "`CRPCL <id>` shows collateral with its appraised value; `CRPRT <id>` a downgrade or upgrade with the old and new grade.", "python tools/drishti.py credit_portfolio tally credit-rating-event --by DIRECTION"),
    ],
    "next_text": "Bind your provisioning engine's output to `credit-provision`; join obligors to `reference_data` parties.",
    "tally": ("credit-balance", "STAGE", "OUTSTANDING_USD"),
    "rachana_text": "its functions are the calc functions above; a balance joins to its facility and obligor: `join credit-balance to credit-facility on FACILITY_ID`.",
    "genui": [("credit_obligor_view", "an obligor with its facilities and ratings (masked)", ["credit-obligor", "credit-facility", "credit-rating-event"]), ("credit_delinquency", "balances by delinquency bucket and stage as supplied", ["credit-balance"]),
              ("credit_provision_view", "the supplied ECL and its inputs for a facility", ["credit-provision", "credit-collateral"])],
    "presets": [{"id": "balances-by-bucket", "title": "Balances by bucket and stage", "word": "CRPBLP", "source": "bi.credit_credit_balance", "detail": "Outstanding by delinquency bucket and stage", "rows": ["DELINQUENCY_BUCKET"], "columns": ["STAGE"], "values": ["Outstanding (USD)"]},
                {"id": "provision-by-stage", "title": "Provision by stage and model", "word": "CRPPVP", "source": "bi.credit_credit_provision", "detail": "ECL as supplied by stage and model", "rows": ["STAGE"], "columns": ["MODEL_NAME"], "values": ["ECL (USD)"]},
                {"id": "obligors-by-rating", "title": "Obligors by rating and segment", "word": "CRPOBP", "source": "bi.credit_credit_obligor", "detail": "Obligors by internal rating and segment", "rows": ["INTERNAL_RATING"], "columns": ["SEGMENT"], "values": ["Obligors"]}],
    "models": [
        {"name": "portfolio-balances", "title": "Portfolio balances", "description": "Outstanding balances and arrears by bucket and stage.", "tables": [("bal", "credit_credit_balance", "fact")],
         "measures": [("Outstanding (USD)", "sum(bal.OUTSTANDING_USD)", "amount0", "Sum of the supplied balances."), ("Balances", "count(bal)", None, "How many balance rows."), ("Average days past due", "avg(bal.DAYS_PAST_DUE)", None, "Simple average of the supplied days past due.")]},
        {"name": "provision-view", "title": "Provision view", "description": "Supplied ECL, exposure, PD and LGD by stage and model.", "tables": [("prov", "credit_credit_provision", "fact")],
         "measures": [("ECL (USD)", "sum(prov.ECL_USD)", "amount0", "Sum of the supplied ECL."), ("EAD (USD)", "sum(prov.EAD_USD)", "amount0", "Sum of the supplied exposure."), ("Average PD (%)", "avg(prov.PD_PCT)", None, "Simple average of the supplied PD.")]},
        {"name": "obligor-mix", "title": "Obligor mix", "description": "Obligors by segment, sector, country and rating; facilities by type and status.", "tables": [("obl", "credit_credit_obligor", "fact"), ("fac", "credit_credit_facility", "fact")],
         "measures": [("Obligors", "count(obl)", None, "How many obligors."), ("Facilities", "count(fac)", None, "How many facilities."), ("Commitment", "sum(fac.COMMITMENT)", "amount0", "Sum of commitments in facility currency.")]}],
    "glossary": [("Obligor", "A borrower.", ["borrower"], "CRPOB"), ("Facility", "A credit line, loan or card account.", [], "CRPFC"), ("Days past due", "Days since a payment was due and not made, as supplied.", ["DPD"], None),
                 ("Stage", "The impairment stage (1 performing, 2 significant increase in risk, 3 credit-impaired) as supplied.", ["IFRS 9 stage"], None), ("ECL", "Expected credit loss, as the provisioning engine supplies it.", ["expected credit loss"], "CRPPV"),
                 ("PD", "Probability of default, as supplied.", [], None), ("LGD", "Loss given default, as supplied.", [], None), ("EAD", "Exposure at default, as supplied.", [], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `credit_portfolio`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add credit_portfolio-<version>.dmod --reason "add credit_portfolio"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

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
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `credit_portfolio` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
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
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.credit]
root = <lake folder>
```

`verify` prints the rows per kind (80 credit-obligor, 140 credit-facility, 700 credit-balance, 16 credit-rating-event, 140 credit-provision, 146 credit-collateral). `build` writes Delta tables `credit.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Obligors and ratings',
     "parts": [
         ('ui', """`CRPOB COB-00001` shows an obligor: segment, sector, country and the internal and external ratings as supplied. The name is `•••` for a reader without `raw`.

The `credit-obligor` record page (example `CRPOB COB-00001`) shows: Name, Segment, Sector, Country iso2, Internal rating."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Facilities and balances',
     "parts": [
         ('ui', """`CRPFC CFC-00001` shows a facility; `CRPBL <id>` its balance, arrears, bucket and stage as supplied.

The `credit-facility` record page (example `CRPFC CFC-00001`) shows: Facility type, Currency, Commitment, Origination date, Maturity date. The `credit-balance` record page (example `CRPBL CBL-00001-20261123`) shows: As of date, Outstanding usd, Accrued interest usd, Days past due, Delinquency bucket."""),
         ('cli', """```
python tools/drishti.py credit_portfolio tally credit-balance --by DELINQUENCY_BUCKET --sum OUTSTANDING_USD
```

Printed:

```
CURRENT                          650   3,284,561,332.23
1-29                              17     363,028,643.47
30-59                             13     126,047,892.56
60-89                             10         471,688.62
90+                               10         869,955.32
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Provisions',
     "parts": [
         ('ui', """`CRPPV <id>` shows the supplied ECL with EAD, PD, LGD and the model name. The `ecl_check` calc reproduces EAD times PD times LGD for a comparison; the supplied figure stays the figure.

The `credit-provision` record page (example `CRPPV CPR-00001-20261123`) shows: As of date, Stage, Ead usd, Pd pct, Lgd pct."""),
         ('cli', """```
python tools/drishti.py credit_portfolio tally credit-provision --by STAGE --sum ECL_USD
```

Printed:

```
STAGE_1                          133       4,425,030.96
STAGE_2                            5       2,267,433.60
STAGE_3                            2          44,314.39
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Collateral and rating events',
     "parts": [
         ('ui', """`CRPCL <id>` shows collateral with its appraised value; `CRPRT <id>` a downgrade or upgrade with the old and new grade.

The `credit-collateral` record page (example `CRPCL CCL-00001`) shows: Collateral type, Value usd, Valuation date. The `credit-rating-event` record page (example `CRPRT CRE-00001`) shows: Event date, Old rating, New rating, Direction, Source type."""),
         ('cli', """```
python tools/drishti.py credit_portfolio tally credit-rating-event --by DIRECTION
```

Printed:

```
DOWNGRADE                         11
UPGRADE                            5
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `CRPBLP` (outstanding by delinquency bucket and stage); `CRPPVP` (ecl as supplied by stage and model); `CRPOBP` (obligors by internal rating and segment). The BI models are "Portfolio balances", "Provision view", "Obligor mix" (`tables/credit/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py credit_portfolio tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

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
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/credit_portfolio/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Bind your provisioning engine's output to `credit-provision`; join obligors to `reference_data` parties."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
