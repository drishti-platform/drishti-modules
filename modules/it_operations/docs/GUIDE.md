<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it_operations: guide

> **Version 0.1.0 (coded).** What is described exists in the module's files. Steps that need a running server have not been run end to end yet
> (full testing comes later); *planned* items are marked.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server and a lake section:

```ini
[lake.ops]
root = ${site.dir}/lakes/ops
```

The data tools use the install's own Python with the Drishti Lake wheel on its path; nothing is installed by the module.

## 2. Install

**UI:** Admin, Modules, Available, `it_operations`, Install. **CLI:**

```
python tools/drishti.py module add it_operations-0.1.0.dmod --reason "add it_operations"
python tools/drishti.py module list
```

To build the `.dmod` from source: `mvn verify -Ddrishti.home=<install>` in `modules/it_operations`.

## 3. Enable per user

Entitle the IT roles (Admin, Modules, it_operations, Roles); each entitled user activates it. The framework's Capacity page stays an Admin page; the module's
own Capacity page is *planned* with the capacity move.

## 4. Configure through the app's `.ini`

```ini
[module.it_operations]
enabled        = true
lake           = lake.ops
own-metrics    = true            # feed this cluster's own metrics into metric-sample (run tools/refresh_own_metrics.py on a schedule)
own-metrics-interval-s = 60      # sampling interval the scheduler uses
metric-retention-days  = 30      # raw samples; daily roll-ups (metric-daily) are kept longer
cost-currency  = USD

[module.it_operations.capacity]
workbook-dir   = ${site.dir}/capacity   # where the planner's workbook is written (used once the capacity move is done)
```

## 5. Load the data

Folders come from the command line or the environment, never from fixed paths:

```
export DRISHTI_OPS_OUT=<folder for generated JSONL>
python modules/it_operations/tools/generate_data.py --profile sample          # seeded JSONL (sample, small, standard)
python tools/drishti.py it_operations verify --data $DRISHTI_OPS_OUT        # contracts plus relationship checks
python tools/drishti.py it_operations build --data $DRISHTI_OPS_OUT --lake <the [lake.ops] root>      # derives metric-daily, then JSONL -> Delta
```

The committed sample is in `modules/it_operations/data/testdata`. The planned framework form is `module data it_operations generate|build|verify`.

**Your own cluster's metrics** (internal-only; never commit the output):

```
export DRISHTI_API_TOKEN=<an administrator's personal API token>
python modules/it_operations/tools/refresh_own_metrics.py --install prod --node n1=http://host-a:18480 --node n2=http://host-b:18791 --out <folder outside any repository>
python tools/drishti.py it_operations build --data <that folder> --lake <the [lake.ops] root> --only machine --only metric-sample --only capacity-observation
```

Run `refresh_own_metrics.py` every minute or hour from the site's scheduler. It reads only `GET /api/v1/admin/health` and `GET /api/v1/admin/capacity/live`.

For customer data, point the export jobs at the landing folder (JSONL, files named `<kind>.<YYYY-MM-DD>.jsonl.gz`).

## 6. Use it

**In the UI.** The Operations home shows open incidents (live), the change calendar, services, SLO results below target, load freshness and what needs
attention. Open the **service operations**, **cloud cost** and **cluster capacity** models in BI; the reports (weekly service review, monthly cost review,
capacity headroom) are ready to open. Click a service for its page; pivot presets give incidents by service, severity and month and cost by service and account.

**Capacity.** The framework's Capacity page (Admin) lets you enter expected users, positions and history, read the planner's figures and download the workbook;
this module records the observations of your cluster (`CAPO`) and saved plans (`CAPP`) and shows them against limits in the capacity headroom report. Moving the
planner into the module is *planned*.

## COMMANDS

**Command bar.** Type the word, then `<GO>`.

```
SVC SVC-PAYMENTS                                 a service
SVC where TIER == '1'                            tier-1 services
HOST where STATUS == 'down'                      hosts that are down
INC where STATE == 'open'                        open incidents
INC where SEVERITY <= 2                          severe incidents
CHG where STATE == 'failed'                      failed changes
SLOR where SLO_ID == 'SLO-PAYMENTS-AVAIL'        results of an SLO
COST where ACCOUNT_ID == 'acct-prod' and USAGE_DATE == '2026-11-30'
CAPO where NODE_ID == 'n1' and RESOURCE == 'heap'
```

**Command line.** The `ops` group (`cli/it_operations_cli.py`), reading the server as you:

```
python tools/drishti.py it_operations about
python tools/drishti.py it_operations services --tier 1 --team Platform
python tools/drishti.py it_operations hosts --status down
python tools/drishti.py it_operations incidents --state open --max-severity 2
python tools/drishti.py it_operations changes --state failed --service SVC-PAYMENTS
python tools/drishti.py it_operations slos --service SVC-PAYMENTS
python tools/drishti.py it_operations slo-results --slo SLO-PAYMENTS-AVAIL --date 2026-11-30
python tools/drishti.py it_operations cost --account acct-prod --date 2026-11-30
python tools/drishti.py it_operations capacity --node n1 --resource heap
python tools/drishti.py it_operations show service SVC-PAYMENTS
python tools/drishti.py capacity plan --users 200 --out workbook        # the framework's capacity command, for context
```

All list commands take `--limit N` and `--json`.

**Rachana functions:** `ops_availability(good, total)`, `ops_error_budget_left(target, attainment)`, `ops_cost_per_unit(cost, units)`.

```
ops_availability(9992100, 10000000)               0.99921
ops_error_budget_left(0.999, 0.9995)              0.5
ops_cost_per_unit(212.4, 24)                      8.85
```

**BI and pivot.** Measures by name in reports and pivots: `Incidents`, `Open incidents`, `Severe incidents`, `MTTR (days)`, `Change failure rate`, `SLO attainment`,
`Gap to target`, `Error budget left`, `Cost`, `Cost MTD`, `Cost change`, `Peak share of limit`. Pivot presets: `/pivot?preset=ops-incidents-by-service-severity-month`,
`ops-cost-by-service-account`. Typed in a pivot's Values: `calc(distinct(INCIDENT_ID), where = SEVERITY <= 2)`.

**API.**

```
GET /api/v1/it_operations/about        {id, version, landing, kinds, status}
GET /api/v1/it_operations/surface     {words, cli, functions, api}
```

Generic framework calls: `GET /api/v1/search?q=INC where STATE == 'open'`, `GET /api/v1/entities/service/SVC-PAYMENTS/raw`, `GET /api/v1/bi/models`.

**GenUI and MCP.** No tools in 0.1.0 (planned).

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `ops_availability` | `good, total` | good events over total events as a fraction; null when total is zero or missing | `ops_availability(GOOD_EVENTS, TOTAL_EVENTS)` | `ops_availability(9992100, 10000000) = 0.99921` |
| `ops_error_budget_left` | `target, attainment` | share of the error budget left: 1 - (1 - attainment) / (1 - target); null when target is 1 or a value is missing | `ops_error_budget_left(TARGET, ATTAINMENT)` | `ops_error_budget_left(0.999, 0.9995) = 0.5` |
| `ops_cost_per_unit` | `cost, units` | cost divided by units used; null when units are zero or missing | `ops_cost_per_unit(COST, UNITS)` | `ops_cost_per_unit(212.4, 24) = 8.85` |

<!-- commands:end -->

## 8. Alerts

*Planned.* Presets (off until enabled): SLO below target, incident open beyond its severity's age, cost above a supplied budget. They will use the framework's
alert and issue lifecycle; this module only supplies the definitions. The BI tables they read (`ops.slo_result_fact`, `ops.incident_fact`, `ops.cost_fact`) are built.

## 9. Screens it adds

Operations home, a page for each kind (Service, Machine (host), Metric sample, Incident, Change, SLO, SLO result, Cloud cost, Capacity observation, Capacity plan), the
three BI reports and two pivot presets. *Planned:* service map, incident and change timeline, SLO bands, Capacity (Admin).

## Landing page (read from i9f)

`module.yaml` carries `landing: home:it_operations` (a Sutra, route or Home). To open it:

- **UI:** pick `it_operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module it_operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module it_operations` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
