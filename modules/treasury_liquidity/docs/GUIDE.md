<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# treasury_liquidity: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.treasury]
root = ${site.dir}/lakes/treasury
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `treasury_liquidity`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add treasury_liquidity-0.1.0.dmod --reason "add treasury_liquidity"
python tools/drishti.py module list
```

`reference_data`, `market_data`, `geography` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, treasury_liquidity, Roles); each entitled user switches the module on. The Drishti Treasury lens and Home then appear.

## 4. Load the data

The module ships synthetic data (liquidity-account 20; cash-position 100; cash-flow 187; funding-instrument 28; liquidity-ladder 70; hqla-holding 24; regulatory-ratio 20). Load it into the lake as Delta:

```
python tools/drishti.py treasury_liquidity verify
python tools/drishti.py treasury_liquidity build --lake <lake folder>
python tools/drishti.py treasury_liquidity build --lake treasury --only liquidity-account --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/treasury_liquidity/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Treasury lens or type `module treasury_liquidity`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Cash picture", "Ladder review", "Buffer and ratios" (`bi/tables/treasury/`); pivot presets `TLQLDP`, `TLQCFP`, `TLQHQP`.

**Reading the day.** `TLQCP <id>` shows an account's opening, closing and projected balance; `TLQCF` the flows with their status (failed flows are what the Home counts); `TLQLD <id>` one ladder bucket with inflows, outflows and gaps as supplied; `TLQHQ` an HQLA holding with its level and haircut; `TLQRT <id>` an LCR or NSFR with numerator, denominator, the ratio as supplied and its minimum. A ratio is never recomputed; `liq_lcr_pct` is there for a check.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|

No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default.

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    # no redact entries: no personal field
    roles:
      treasury-viewer:
        kinds: [liquidity-account, cash-position, cash-flow, funding-instrument, liquidity-ladder, hqla-holding, regulatory-ratio]
      treasury-dealer:
        kinds: [liquidity-account, cash-position, cash-flow, funding-instrument, liquidity-ladder, hqla-holding, regulatory-ratio]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Treasury and liquidity Home (`home:treasury_liquidity`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"treasury.liquidity-account not found for date ...": the lake is not bound or has no snapshot on or before that date: run `treasury_liquidity verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `TLQAC <id>` | treasury account | `TLQAC TAC-0001` |
| `TLQCP <id>` | cash position | `TLQCP TCP-0001-20261123` |
| `TLQCF <id>` | cash flow | `TLQCF TCF-20261123-00001` |
| `TLQFN <id>` | funding instrument | `TLQFN TFN-0001` |
| `TLQLD <id>` | liquidity ladder bucket | `TLQLD TLD-20261123-OVERNIGHT` |
| `TLQHQ <id>` | hqla holding | `TLQHQ THQ-0001` |
| `TLQRT <id>` | regulatory ratio | `TLQRT TRT-LCR-20261123` |
| `TLQLDP` | pivot preset: ladder by bucket | `TLQLDP BY BUCKET` |
| `TLQCFP` | pivot preset: flows by category and status | `TLQCFP BY CATEGORY` |
| `TLQHQP` | pivot preset: hqla by level | `TLQHQP BY LEVEL` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd TLQAC --filter "ACCOUNT_ID=TAC-0001"`; `python tools/drishti.py cmd TLQCP --filter "POSITION_ID=TCP-0001-20261123"`; `python tools/drishti.py cmd TLQCF --filter "FLOW_ID=TCF-20261123-00001"`.

**CLI group `treasury_liquidity`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py treasury_liquidity kinds
python tools/drishti.py treasury_liquidity lookup liquidity-account TAC-0001 --json
python tools/drishti.py treasury_liquidity build --lake <folder>
python tools/drishti.py treasury_liquidity verify --only liquidity-account
python tools/drishti.py treasury_liquidity tally cash-flow --by STATUS --sum AMOUNT_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/treasury_liquidity/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `liq_lcr_pct` | `hqla, net_outflows` | stock of liquid assets over net outflows, in percent (a check on the supplied ratio); null when net outflows is zero or either is missing | `liq_lcr_pct(NUMERATOR_USD, DENOMINATOR_USD)` | `liq_lcr_pct(120, 100) = 120` |
| `liq_gap` | `inflows, outflows` | inflows minus outflows; null when either is missing | `liq_gap(INFLOWS_USD, OUTFLOWS_USD)` | `liq_gap(80, 120) = -40` |
| `liq_after_haircut` | `value, haircut_pct` | value after a supplied haircut: value * (1 - haircut_pct / 100); null when either is missing | `liq_after_haircut(MARKET_VALUE_USD, HAIRCUT_PCT)` | `liq_after_haircut(1000, 15) = 850` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; flows join to accounts: `join cash-flow to liquidity-account on ACCOUNT_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/treasury_liquidity/api/liquidity-account/{id}      ->  /api/v1/views/liquidity-account/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `treasury_cash_view` | an account's position and flows | `liquidity-account`, `cash-position`, `cash-flow` |
| `treasury_ladder` | the liquidity ladder by bucket as supplied | `liquidity-ladder` |
| `treasury_ratios` | LCR and NSFR with inputs as supplied | `regulatory-ratio`, `hqla-holding` |

## Landing page

`module.yaml` carries `landing: home:treasury_liquidity`. UI: pick `treasury_liquidity` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module treasury_liquidity`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module treasury_liquidity` says why. The framework reads `landing:` and checks it (conformance C17).
