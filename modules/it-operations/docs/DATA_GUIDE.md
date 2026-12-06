<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it-operations: data guide

> **Planned design.** General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in
> [../../../docs/DATA_CONVENTIONS.md](../../../docs/DATA_CONVENTIONS.md).

**Domain folder:** `ops`. **Lake tables:** `ops.service`, `ops.host`, `ops.metric-sample`, `ops.incident`, `ops.change`, `ops.slo`,
`ops.slo-result`, `ops.cloud-cost`, `ops.capacity-observation`, `ops.capacity-plan`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`.

## service (reference, dated snapshot; key SERVICE_ID; id `SVC-<name>`)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SERVICE_ID | id | R | `SVC-` + name (`^SVC-`) |
| NAME | text | R | |
| OWNER_TEAM | text | R | |
| TIER | code | R | `1` to `4` (1 most critical) |
| ENVIRONMENT | code | R | `prod`, `uat`, `dev` |
| DEPENDS_ON | record list | O | SERVICE_IDs this service calls (builds the service map) |
| VALID_FROM, VALID_TO | date | R, O | |

## host (reference, dated snapshot; key HOST_ID)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HOST_ID | id | R | `HOST-` + name |
| SERVICE_ID | id | O | link to `service` |
| OS, CPU_CORES, MEMORY_GB, DISK_GB | text, integer, amount, amount | R, R, R, O | as supplied |
| CLOUD_PROVIDER, REGION, ZONE | text | O | cloud placement |
| COUNTRY_ISO2 | code | O | link to geography `country` (optional module) |
| ROLE | text | O | for a Drishti cluster: `server`, `console`, `lake`, `engine` |
| STATUS | code | R | `up`, `down`, `maintenance` as of the snapshot |

## metric-sample (series; key HOST_ID + METRIC + TS_UTC; high volume)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| HOST_ID | id | R | link |
| METRIC | code | R | `cpu_pct`, `heap_used_mb`, `mem_used_mb`, `disk_used_gb`, `load_1m`, `requests_per_s`, `p95_latency_ms` (extensible) |
| TS_UTC | timestamp | R | |
| VALUE | amount | R | in the metric's unit |
| UNIT | code | R | `pct`, `mb`, `gb`, `count`, `ms` |

Partitioned by `business_date`; raw samples kept `metric-retention-days`; a daily roll-up (min, max, avg, p95 per host and metric)
is a Delta table derived by the loader (`ops.metric-daily`, same columns plus MIN, MAX, AVG, P95).

## incident (key INCIDENT_ID; one row per version)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| INCIDENT_ID | id | R | `INC-` + number (`^INC-`) |
| SERVICE_ID | id | R | link |
| SEVERITY | integer | R | 1 (worst) to 4 |
| STATE | code | R | `open`, `mitigated`, `resolved`, `closed` |
| OPENED_AT, RESOLVED_AT | timestamp | R, O | |
| TITLE | text | R | |
| ROOT_CAUSE_CODE | code | O | |
| CHANGE_ID | id | O | link to the `change` that caused it |
| VERSION | integer | R | later versions replace earlier ones as of their `business_date` |

## change (key CHANGE_ID; one row per version)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CHANGE_ID | id | R | `CHG-` + number |
| SERVICE_ID | id | R | link |
| TYPE | code | R | `standard`, `normal`, `emergency` |
| STATE | code | R | `planned`, `approved`, `done`, `failed`, `rolled_back` |
| PLANNED_START, PLANNED_END, ACTUAL_START, ACTUAL_END | timestamp | R, R, O, O | |
| RISK | code | O | as supplied |

## slo (reference; key SLO_ID) and slo-result (series; key SLO_ID + RESULT_DATE)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| slo.SLO_ID, SERVICE_ID, NAME | id, id, text | R | e.g. availability, latency |
| slo.TARGET | amount | R | fraction (0.999) |
| slo.WINDOW_DAYS | integer | R | rolling window |
| slo-result.RESULT_DATE | date | R | |
| slo-result.GOOD_EVENTS, TOTAL_EVENTS | integer | R | as supplied by monitoring |
| slo-result.ATTAINMENT | amount | R | GOOD/TOTAL over the window, as supplied; the module shows it and its gap to target, it does not remeasure |

## cloud-cost (series; key ACCOUNT_ID + USAGE_DATE + SERVICE_ID + SKU)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ACCOUNT_ID | text | R | cloud account or subscription |
| USAGE_DATE | date | R | |
| SERVICE_ID | id | O | link to `service` (via tags) |
| PROVIDER_SERVICE, SKU | text | R | provider's names |
| COST | amount | R | in CURRENCY |
| CURRENCY | code | R | ISO 4217 |
| USAGE_QTY, USAGE_UNIT | amount, text | O | |
| TAGS | record | O | cost allocation tags |

## capacity-observation and capacity-plan (the capacity part)

| Table | Columns |
|---|---|
| `capacity-observation` (series; key INSTALL_ID + NODE_ID + RESOURCE + TS_UTC) | INSTALL_ID text R; NODE_ID text R; RESOURCE code R (`cpu`, `heap`, `disk`, `lake_bytes`, `connections`); TS_UTC timestamp R; USED amount R; LIMIT amount O; UNIT code R |
| `capacity-plan` (key PLAN_ID; the planner's inputs and outputs, saved) | PLAN_ID id R (`CAP-`); CREATED_AT timestamp R; INPUTS record R (users, positions, history days, engines on); OUTPUTS record R (cores, heap, disk, nodes as the planner returns them); WORKBOOK_REF text O |

The planner's arithmetic stays in the framework's capacity engine; these tables only record inputs, its outputs and live figures.

## Keys, partitioning, history and contracts

- Partitioned by `business_date`; references are dated snapshots; incident and change rows are versioned and read as-of.
- **Cadence:** metric-sample 1 minute (own cluster) or the customer's interval, loaded in hourly micro-batches; incident and change
  every 15 minutes; slo-result and cloud-cost daily; service and host nightly; capacity-observation per minute for the own cluster.
- **Contracts** (class `fundamental`): SEVERITY 1 to 4; STATE from the enums; `RESOLVED_AT >= OPENED_AT`; COST finite with a currency;
  every `SERVICE_ID` exists in `service` (relationship check, reported); `ATTAINMENT` between 0 and 1.

## Joins to other modules

geography `country` through `host.COUNTRY_ISO2` (optional); later, `source-servicenow` and similar modules map a ticketing export
onto `incident` and `change` the way `source-<system>` modules map trading systems onto the trade kind.

## Sources and refresh

| Source | Kinds | Script (planned) |
|---|---|---|
| Own cluster | host, metric-sample, capacity-observation | `tools/own_metrics.py` (reads the server's metrics; JSONL out) |
| Customer exports | service, host, incident, change, slo-result, cloud-cost | the customer's job drops JSONL in the connector's landing folder (set in the `.ini`, anchored path) |
| Generator | all | `tools/gen_ops_sample.py` (seeded) |

## Loading

JSONL under `${module.dir}/data/testdata/ops/<kind>/<YYYY-MM-DD>.jsonl.gz`, then `module data it-operations build` into Delta
`ops.<kind>`, then the pack's delta connector. Example (`incident`):

```json
{"INCIDENT_ID":"INC-10442","SERVICE_ID":"SVC-PAYMENTS","SEVERITY":2,"STATE":"resolved","OPENED_AT":"2026-11-30T14:05:00Z","RESOLVED_AT":"2026-11-30T15:20:00Z","TITLE":"Elevated error rate","VERSION":3,"business_date":"2026-11-30","source":"synthetic"}
```

## Sample data plan, public versus internal

All **synthetic** (or the owner's own cluster), nothing public. Small profile: 40 services, 300 hosts, 7 days of metrics at 5-minute
steps for 20 hosts (about 600K samples), 400 incidents, 300 changes, 60 SLOs with 90 days of results, 90 days of cost for 6 accounts
(about 50K lines); under 15 MB compressed. Own-cluster metrics and drill figures are **internal-only** (never committed).
