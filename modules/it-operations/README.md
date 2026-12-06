---
module: it-operations
title: it-operations
domain: ops
version: 0.1.0
summary: Services, hosts, incidents, changes, service levels, cloud cost and capacity, with a Drishti cluster's own metrics as the first source
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it-operations

Services, hosts, incidents, changes, service levels and cloud cost, with a **Drishti cluster's own metrics as the first source**,
plus **capacity**: sizing an install (the planner, its workbook, live figures). Useful alone in the Shell; every customer's IT team
is a user.

> **Status: version 0.1.0, built (first build; conformance C1 to C15 pass).** The module's content, commands, synthetic data and the own-metrics reader are written and
> their static checks pass; the Maven project compiles against the framework's pinned SDK (see Status). Full testing on a running server
> comes later. The `capacity` part exists today in the framework (`server/capacity`, `config/engines/capacity.yaml`): it **moves into this
> module later**, only after its coupling to the server assembly is measured. Until then the module records and shows capacity figures through
> public calls and copies no framework code.

## What it is

Operations data as ordinary Drishti kinds, so the same pivot, BI, live tables and alerts that serve risk serve operations. Nothing is
monitored by this module itself: it shows what monitoring, ticketing and cloud billing systems supply, and the Drishti cluster's own
health and capacity figures. It does not forecast capacity needs beyond the planner's supplied-input arithmetic already in the framework.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `it-operations`, domain `ops`: `service`, `machine`, `metric-sample`, `incident`, `change`, `slo`, `slo-result`, `cloud-cost`, `capacity-observation`, `capacity-plan` (a contract and a Sutra page for each); the derived table `metric-daily` | built |
| Mnemonics | `SVC`, `HOST`, `MET`, `INC`, `CHG`, `SLO`, `SLOR`, `COST`, `CAPO`, `CAPP` | built |
| Lens and Home | the Operations lens; the Operations Home: open incidents, change calendar, services, SLOs below target, load freshness, what needs attention | built; KPI tiles (service health, cost by service) need a measure source, *planned* |
| BI models and reports | models `service-operations`, `cloud-cost`, `cluster-capacity` (9 tables in `bi/tables/ops/`); reports: weekly service review, monthly cost review, capacity headroom | built |
| Own-cluster feed | `tools/own_metrics.py`: reads `/admin/health` and `/admin/capacity/live` of each node through the public API | built (not run against a live cluster yet) |
| Live tables, alert presets | open incidents and current host status as live tables; alerts for SLO below target, incident open beyond its severity's age, cost above a supplied budget | *planned* (definitions need the framework's live-table and alert files; the BI tables they would read are built) |
| Admin page Capacity | the planner, its workbook template, live figures against limits (through `admin-pages:`) | *planned*: it waits for the move of `capacity`; today Admin shows the framework's own Capacity page |
| Engines | none of its own | n/a |
| Console parts | pages for every kind, menu entries, Home card, pivot presets, Knowledge page and glossary | built |
| Console parts, richer | service map (dependency graph from `service` links), incident and change timeline, SLO bands as module pages | *planned* (the data and BI are built) |
| Server part | `OpsController` (`/api/v1/it-operations/about`, `/surface`) and three Rachana functions | built |

## COMMANDS

Everything the module adds to the command bar, the command line, Rachana and the API. Examples assume the module is installed and the sample loaded (GUIDE section 5).

**Command-bar words (mnemonics).**

| Word | Kind | Example |
|---|---|---|
| `SVC` | service | `SVC SVC-PAYMENTS` · `SVC where TIER == '1'` |
| `HOST` | machine (a host) | `HOST HOST-APP-01` · `HOST where STATUS == 'down'` |
| `MET` | metric sample | `MET where HOST_ID == 'HOST-APP-01' and METRIC == 'cpu_pct'` |
| `INC` | incident | `INC where STATE == 'open'` · `INC where SEVERITY <= 2` |
| `CHG` | change | `CHG where STATE == 'failed'` |
| `SLO` | service level objective | `SLO SLO-PAYMENTS-AVAIL` |
| `SLOR` | SLO result | `SLOR where SLO_ID == 'SLO-PAYMENTS-AVAIL'` |
| `COST` | cloud cost | `COST where ACCOUNT_ID == 'acct-prod' and USAGE_DATE == '2026-11-30'` |
| `CAPO` | capacity observation | `CAPO where NODE_ID == 'n1' and RESOURCE == 'heap'` |
| `CAPP` | capacity plan | `CAPP CAP-0001` |

**Command line (`python tools/drishti.py ops ...`, the module's `cli/opscli.py`).** Reads the server's public API as the signed-in person.

```
python tools/drishti.py ops about
python tools/drishti.py ops services --tier 1
python tools/drishti.py ops hosts --status down
python tools/drishti.py ops incidents --state open --max-severity 2
python tools/drishti.py ops changes --state failed
python tools/drishti.py ops slos --service SVC-PAYMENTS
python tools/drishti.py ops slo-results --slo SLO-PAYMENTS-AVAIL --date 2026-11-30
python tools/drishti.py ops cost --account acct-prod --date 2026-11-30
python tools/drishti.py ops capacity --node n1 --resource heap
python tools/drishti.py ops show service SVC-PAYMENTS
python tools/drishti.py capacity plan --users 200 --out workbook     # the framework's own capacity command, shown for context
```

Data tools in `tools/` (never packed): `gen_ops_sample.py`, `verify_data.py`, `build_lake.py`, `own_metrics.py` (GUIDE section 5).

**Rachana functions** (the module's server part; arithmetic on figures passed in):

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `ops_availability` | `good, total` | good events over total events as a fraction; null when total is zero or missing | `ops_availability(GOOD_EVENTS, TOTAL_EVENTS)` | `ops_availability(9992100, 10000000) = 0.99921` |
| `ops_error_budget_left` | `target, attainment` | share of the error budget left: 1 - (1 - attainment) / (1 - target); null when target is 1 or a value is missing | `ops_error_budget_left(TARGET, ATTAINMENT)` | `ops_error_budget_left(0.999, 0.9995) = 0.5` |
| `ops_cost_per_unit` | `cost, units` | cost divided by units used; null when units are zero or missing | `ops_cost_per_unit(COST, UNITS)` | `ops_cost_per_unit(212.4, 24) = 8.85` |

<!-- calc-functions:end -->

**BI and pivot functions** used by the models: `distinct`, `avg`, `max`, `ratio`, `calc(..., where = ...)`, `mtd`, `prior_period`, `avg_over`. Pivot presets:
`ops-incidents-by-service-severity-month`, `ops-cost-by-service-account` (`/pivot?preset=<name>`).

**API endpoints** (the module's own, `/api/v1/it-operations/`; its pages reach them at `/m/it-operations/api/`):

| Call | Answer |
|---|---|
| `GET /api/v1/it-operations/about` | `{id, version, landing, kinds, status}` |
| `GET /api/v1/it-operations/surface` | `{words, cli, functions, api}`: this section as data |

The module's data is read through the framework's generic calls (`GET /api/v1/search?q=INC where STATE == 'open'`, `GET /api/v1/entities/service/SVC-PAYMENTS/raw`,
`/api/v1/bi/models`). The own-cluster feed uses the framework's `GET /api/v1/admin/health` and `GET /api/v1/admin/capacity/live`.

**GenUI and MCP tools.** None in 0.1.0 (planned: "open incidents for a service", "cost by service for a month", "SLO status").

## Dependencies

- **Framework:** pinned SDK; delta connector; BI and pivot; live tables and alerts (planned use); for `capacity`, the server's capacity engine, read only through its public settings and API.
- **Required modules:** none. **Optional:** `geography` (`host.COUNTRY_ISO2` joins to `country` for a map). `capacity` is part of this module's scope (catalogue row 12), not a separate dependency.
- **One way:** the module refers to the framework's published SDK and public API only; the framework never refers to the module.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| A Drishti cluster's own metrics (`tools/own_metrics.py`) | machine, metric-sample, capacity-observation | own data; internal-only, never committed |
| Customer monitoring, ticketing, change and cloud billing exports | service, machine, incident, change, slo, slo-result, cloud-cost | customer data: never committed; JSONL feeds the customer sets up (a later `source-<system>` family such as ServiceNow can map them) |
| Synthetic generator (`tools/gen_ops_sample.py`) | all kinds, for tests and demos | ours; seeded |

No public data. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install it into an application or the Shell; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Layout

```
module.yaml  pom.xml  java/it-operations/        manifest; Maven project (entry class, functions, API)
packs/it-operations/   pack.yaml, contracts/ (10), sutras/, samples/        lakes/ops.yaml
bi/tables/ops/         9 BI tables and 3 models; bi/reports/  3 reports
lenses/  homes/ops/  console/  cli/  docs/knowledge/  data/needs.yaml  tests/
data/testdata/ops/     committed sample (JSONL, gzip)     tools/  generator, loader wrapper, verifier, own-metrics reader
```

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written, kept in step with the code |
| Pack, contracts (10), Sutras (10), lake file, needs | built; contracts pass the Lake contract checker |
| Generator, verifier, loader wrapper, sample data | built; sample loads into Delta with the Lake Python loader (11 tables); checks pass |
| Own-metrics reader | built; row mapping tested against sample API answers; not run against a live cluster |
| BI models (3), tables (9), reports (3) | built; `drishti.py tables check` passes |
| Lens, Home, console plugin, pivot presets, glossary, CLI, functions, API | built; not yet run on a server |
| MTTR | measured in whole days (`days_between`); hours and minutes wait for `hour()` and `minute()` in table expressions |
| Live tables, alert presets, service map and timeline pages, KPI tiles, MCP tools | *planned* |
| Capacity move (planner, workbook, Admin page) | *planned*: waits for the measured coupling of `server/capacity` to the assembly |
| Compile, package, conformance | the Java part compiled with `javac --release 21` against the pinned SDK's kernel API; `module pack` (with `landing:` staged out, see Landing page) and `module verify --conformance`: all 15 checks pass. The Maven build through `drishti-module-parent` was not run |
| Full testing on a server | later |

## Landing page ((read from i9f)

`module.yaml` declares `landing: home:operations`, the Operations Home that opens first for this module. `module it-operations` (command line or the console's
command box) and the UI module switcher open it. Both respect per-user activation and entitlements: a user who has not activated the module, or is not entitled to it,
is told so and nothing opens.

The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run or a package build stages a copy of the manifest without it.
