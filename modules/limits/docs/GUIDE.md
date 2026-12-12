<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# limits: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.limits]
root = ${site.dir}/lakes/limits
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `limits`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add limits-0.1.0.dmod --reason "add limits"
python tools/drishti.py module list
```

`geography` is optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, limits, Roles); each entitled user switches the module on. The Drishti Limits lens and Home then appear.

## 4. Load the data

The module ships synthetic data (limit-scope 24; limit-definition 48; limit-utilisation 240; limit-breach 11; limit-request 11). Load it into the lake as Delta:

```
python tools/drishti.py limits verify
python tools/drishti.py limits build --lake <lake folder>
python tools/drishti.py limits build --lake limits --only limit-scope --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/limits/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Limits lens or type `module limits`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Limit usage", "Breach follow-up", "Limit set" (`bi/tables/limits/`); pivot presets `LMTUTP`, `LMTBRP`, `LMTDFP`.

**Reading a limit.** `LMTDF <id>` shows the limit, its scope, type and owner; `LMTUT <id>` the day's measured value, utilisation and headroom as supplied; `LMTBR <id>` a breach with the excess, its owner, due date and state; `LMTRQ <id>` a request with its requester and approver; `LMTSC <id>` a scope and its parent. Pivot presets show utilisation by scope and breaches by owner.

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
      limit-viewer:
        kinds: [limit-scope, limit-definition, limit-utilisation, limit-breach, limit-request]
      limit-owner:
        kinds: [limit-scope, limit-definition, limit-utilisation, limit-breach, limit-request]
        rows:
          limit-breach: "OWNER_ID = $user.name"
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Four eyes.** A limit request records its requester and a different approver; `verify` rejects the same person twice. Enforcing the second approval at the moment of decision through the framework's Approvals queue is **planned**; breach follow-up as framework issues (lifecycle) arrives with the issue-lifecycle capability.

## 7. Screens it adds

| Screen | State |
|---|---|
| Limits Home (`home:limits`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"limits.limit-scope not found for date ...": the lake is not bound or has no snapshot on or before that date: run `limits verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `LMTSC <id>` | limit scope | `LMTSC LSC-FIRM-ALL` |
| `LMTDF <id>` | limit | `LMTDF LDF-00001` |
| `LMTUT <id>` | limit utilisation | `LMTUT LUT-00001-20261123` |
| `LMTBR <id>` | limit breach | `LMTBR LBR-000001` |
| `LMTRQ <id>` | limit request | `LMTRQ LAP-000001` |
| `LMTUTP` | pivot preset: utilisation by limit and status | `LMTUTP BY LIMIT_ID` |
| `LMTBRP` | pivot preset: breaches by owner and status | `LMTBRP BY OWNER_ID` |
| `LMTDFP` | pivot preset: limits by scope type | `LMTDFP BY SCOPE_TYPE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd LMTSC --filter "SCOPE_ID=LSC-FIRM-ALL"`; `python tools/drishti.py cmd LMTDF --filter "LIMIT_ID=LDF-00001"`; `python tools/drishti.py cmd LMTUT --filter "UTIL_ID=LUT-00001-20261123"`.

**CLI group `limits`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py limits kinds
python tools/drishti.py limits lookup limit-scope LSC-FIRM-ALL --json
python tools/drishti.py limits build --lake <folder>
python tools/drishti.py limits verify --only limit-scope
python tools/drishti.py limits tally limit-utilisation --by STATUS
```

**Calc functions** (the module's Java `FunctionProvider`, `java/limits/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `lim_utilisation` | `measure, limit` | measure over limit, as a fraction; null when the limit is zero or either is missing | `lim_utilisation(MEASURE_VALUE, LIMIT_VALUE)` | `lim_utilisation(75, 100) = 0.75` |
| `lim_headroom` | `measure, limit` | limit minus measure (negative when over); null when either is missing | `lim_headroom(MEASURE_VALUE, LIMIT_VALUE)` | `lim_headroom(75, 100) = 25` |
| `lim_percent_over` | `measure, limit` | excess of measure over limit in percent of the limit; 0 when not over; null when the limit is zero or either is missing | `lim_percent_over(MEASURE_VALUE, LIMIT_VALUE)` | `lim_percent_over(120, 100) = 20` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; a limit's utilisation joins to its definition: `join limit-utilisation to limit-definition on LIMIT_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/limits/api/limit-scope/{id}      ->  /api/v1/views/limit-scope/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `limit_status` | a limit with its latest utilisation and headroom as supplied | `limit-definition`, `limit-utilisation` |
| `limit_breaches` | open breaches and their owners | `limit-breach` |
| `limit_requests` | pending limit requests | `limit-request` |

## Landing page

`module.yaml` carries `landing: home:limits`. UI: pick `limits` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module limits`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module limits` says why. The framework reads `landing:` and checks it (conformance C17).
