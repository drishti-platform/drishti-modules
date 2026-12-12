<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private_markets: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.pmarkets]
root = ${site.dir}/lakes/pmarkets
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `private_markets`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add private_markets-0.1.0.dmod --reason "add private_markets"
python tools/drishti.py module list
```

`geography`, `reference_data`, `market_data` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, private_markets, Roles); each entitled user switches the module on. The Drishti Private markets lens and Home then appear.

## 4. Load the data

The module ships synthetic data (pm-fund 16; pm-commitment 32; pm-capital-call 37; pm-distribution 10; pm-nav-report 16; pm-portfolio-company 80; pm-performance 8). Load it into the lake as Delta:

```
python tools/drishti.py private_markets verify
python tools/drishti.py private_markets build --lake <lake folder>
python tools/drishti.py private_markets build --lake pmarkets --only pm-fund --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/private_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Private markets lens or type `module private_markets`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Commitment review", "Calls and distributions", "Reported value" (`bi/tables/pmarkets/`); pivot presets `PMKCCP`, `PMKPCP`, `PMKNVP`.

**From fund to commitment.** `PMKFD <id>` shows a fund; `PMKCM <id>` a commitment with its unfunded amount as reported; `PMKCC <id>` a call with its due date and status; `PMKDS <id>` a distribution; `PMKNV <id>` a reported NAV and how old it is; `PMKPC <id>` a portfolio company with cost and reported fair value; `PMKPF <id>` the reported multiples.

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
      pm-viewer:
        kinds: [pm-fund, pm-commitment, pm-capital-call, pm-distribution, pm-nav-report, pm-portfolio-company, pm-performance]
      pm-analyst:
        kinds: [pm-fund, pm-commitment, pm-capital-call, pm-distribution, pm-nav-report, pm-portfolio-company, pm-performance]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Private markets Home (`home:private_markets`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"pmarkets.pm-fund not found for date ...": the lake is not bound or has no snapshot on or before that date: run `private_markets verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `PMKFD <id>` | private fund | `PMKFD PFD-0001` |
| `PMKCM <id>` | commitment | `PMKCM PCM-00001` |
| `PMKCC <id>` | capital call | `PMKCC PCC-00009` |
| `PMKDS <id>` | distribution | `PMKDS PDS-00004` |
| `PMKNV <id>` | reported nav | `PMKNV PNV-00009-20261124` |
| `PMKPC <id>` | portfolio company | `PMKPC PPC-00001` |
| `PMKPF <id>` | fund performance | `PMKPF PMP-0001` |
| `PMKCCP` | pivot preset: calls by purpose and status | `PMKCCP BY PURPOSE` |
| `PMKPCP` | pivot preset: companies by sector and status | `PMKPCP BY SECTOR` |
| `PMKNVP` | pivot preset: reported navs by status | `PMKNVP BY REPORT_STATUS` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd PMKFD --filter "FUND_ID=PFD-0001"`; `python tools/drishti.py cmd PMKCM --filter "COMMITMENT_ID=PCM-00001"`; `python tools/drishti.py cmd PMKCC --filter "CALL_ID=PCC-00009"`.

**CLI group `private_markets`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py private_markets kinds
python tools/drishti.py private_markets lookup pm-fund PFD-0001 --json
python tools/drishti.py private_markets build --lake <folder>
python tools/drishti.py private_markets verify --only pm-fund
python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/private_markets/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `pm_unfunded` | `committed, called` | committed minus called (a check on the reported unfunded amount); null when either is missing | `pm_unfunded(COMMITTED_USD, CALLED_USD)` | `pm_unfunded(100, 60) = 40` |
| `pm_dpi` | `distributions, paid_in` | distributions over paid-in capital; null when paid-in is zero or either is missing | `pm_dpi(DISTRIBUTED_USD, PAID_IN_USD)` | `pm_dpi(45, 60) = 0.75` |
| `pm_days_stale` | `report_date, received_on` | days between the quarter-end (report date) and receipt: received date minus report date; null when either is missing or not a date | `pm_days_stale(REPORT_DATE, RECEIVED_ON)` | `pm_days_stale('2025-12-31', '2026-02-14') = 45` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; calls join to commitments: `join pm-capital-call to pm-commitment on COMMITMENT_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/private_markets/api/pm-fund/{id}      ->  /api/v1/views/pm-fund/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `pm_commitment_view` | a commitment with its calls, distributions and reported NAVs | `pm-commitment`, `pm-capital-call`, `pm-distribution`, `pm-nav-report` |
| `pm_fund_view` | a fund with its companies and reported multiples | `pm-fund`, `pm-portfolio-company`, `pm-performance` |
| `pm_calls_due` | capital calls due or overdue | `pm-capital-call` |

## Landing page

`module.yaml` carries `landing: home:private_markets`. UI: pick `private_markets` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module private_markets`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module private_markets` says why. The framework reads `landing:` and checks it (conformance C17).
