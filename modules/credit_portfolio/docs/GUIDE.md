<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# credit_portfolio: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.credit]
root = ${site.dir}/lakes/credit
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `credit_portfolio`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add credit_portfolio-0.1.0.dmod --reason "add credit_portfolio"
python tools/drishti.py module list
```

`reference_data`, `geography`, `market_data` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, credit_portfolio, Roles); each entitled user switches the module on. The Drishti Credit lens and Home then appear.

## 4. Load the data

The module ships synthetic data (credit-obligor 80; credit-facility 140; credit-balance 700; credit-rating-event 16; credit-provision 140; credit-collateral 146). Load it into the lake as Delta:

```
python tools/drishti.py credit_portfolio verify
python tools/drishti.py credit_portfolio build --lake <lake folder>
python tools/drishti.py credit_portfolio build --lake credit --only credit-obligor --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/credit_portfolio/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Credit lens or type `module credit_portfolio`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Portfolio balances", "Provision view", "Obligor mix" (`bi/tables/credit/`); pivot presets `CRPBLP`, `CRPPVP`, `CRPOBP`.

**Following a loan.** `CRPOB <id>` shows an obligor with its rating as supplied; `CRPFC <id>` a facility; `CRPBL <id>` a balance with days past due, bucket and stage; `CRPPV <id>` the ECL with exposure, PD, LGD and the model that supplied them; `CRPCL <id>` collateral; `CRPRT <id>` a rating change. The Home counts balances by bucket and stage.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `credit-obligor` | `NAME` (redact) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [NAME]
    roles:
      credit-analyst:
        kinds: [credit-obligor, credit-facility, credit-balance, credit-rating-event, credit-provision, credit-collateral]
      credit-restricted:
        kinds: [credit-obligor, credit-facility, credit-balance, credit-rating-event, credit-provision, credit-collateral]
        rows:
          credit-obligor: "SEGMENT <> 'RETAIL'"
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Credit portfolio Home (`home:credit_portfolio`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"credit.credit-obligor not found for date ...": the lake is not bound or has no snapshot on or before that date: run `credit_portfolio verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `CRPOB <id>` | credit obligor | `CRPOB COB-00001` |
| `CRPFC <id>` | credit facility | `CRPFC CFC-00001` |
| `CRPBL <id>` | credit balance | `CRPBL CBL-00001-20261123` |
| `CRPRT <id>` | rating event | `CRPRT CRE-00001` |
| `CRPPV <id>` | credit provision | `CRPPV CPR-00001-20261123` |
| `CRPCL <id>` | credit collateral | `CRPCL CCL-00001` |
| `CRPBLP` | pivot preset: balances by bucket and stage | `CRPBLP BY DELINQUENCY_BUCKET` |
| `CRPPVP` | pivot preset: provision by stage and model | `CRPPVP BY STAGE` |
| `CRPOBP` | pivot preset: obligors by rating and segment | `CRPOBP BY INTERNAL_RATING` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd CRPOB --filter "OBLIGOR_ID=COB-00001"`; `python tools/drishti.py cmd CRPFC --filter "FACILITY_ID=CFC-00001"`; `python tools/drishti.py cmd CRPBL --filter "BALANCE_ID=CBL-00001-20261123"`.

**CLI group `credit_portfolio`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py credit_portfolio kinds
python tools/drishti.py credit_portfolio lookup credit-obligor COB-00001 --json
python tools/drishti.py credit_portfolio build --lake <folder>
python tools/drishti.py credit_portfolio verify --only credit-obligor
python tools/drishti.py credit_portfolio tally credit-balance --by STAGE --sum OUTSTANDING_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/credit_portfolio/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `ecl_check` | `ead, pd_pct, lgd_pct` | EAD times PD times LGD (both in percent), to compare with the supplied ECL; null when any is missing | `ecl_check(EAD_USD, PD_PCT, LGD_PCT)` | `ecl_check(1000000, 2, 45) = 9000` |
| `credit_coverage` | `ecl, exposure` | provision over exposure, as a fraction; null when exposure is zero or either is missing | `credit_coverage(ECL_USD, EAD_USD)` | `credit_coverage(9000, 1000000) = 0.009` |
| `credit_ltv` | `exposure, collateral_value` | exposure over collateral value, as a fraction; null when the collateral value is zero or either is missing | `credit_ltv(OUTSTANDING_USD, VALUE_USD)` | `credit_ltv(800, 1000) = 0.8` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; a balance joins to its facility and obligor: `join credit-balance to credit-facility on FACILITY_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/credit_portfolio/api/credit-obligor/{id}      ->  /api/v1/views/credit-obligor/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `credit_obligor_view` | an obligor with its facilities and ratings (masked) | `credit-obligor`, `credit-facility`, `credit-rating-event` |
| `credit_delinquency` | balances by delinquency bucket and stage as supplied | `credit-balance` |
| `credit_provision_view` | the supplied ECL and its inputs for a facility | `credit-provision`, `credit-collateral` |

## Landing page

`module.yaml` carries `landing: home:credit_portfolio`. UI: pick `credit_portfolio` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module credit_portfolio`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module credit_portfolio` says why. The framework reads `landing:` and checks it (conformance C17).
