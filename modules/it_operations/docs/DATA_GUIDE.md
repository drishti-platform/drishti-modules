<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it_operations: data guide

> **Built in version 0.1.0** (contracts, generator, own-metrics reader, loader wrapper, sample, BI tables). General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in
> the modules repository's `docs/DATA_CONVENTIONS.md` (not packaged with the module).

**Domain folder:** `ops`. File names follow the framework's loader rule: `<kind>.<YYYY-MM-DD>.jsonl.gz` (the table name, then the business date). **Lake tables:** `ops.service`, `ops.machine`, `ops.metric-sample`, `ops.incident`, `ops.change`, `ops.slo`,
`ops.slo-result`, `ops.cloud-cost`, `ops.capacity-observation`, `ops.capacity-plan`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at` (the loader writes `loaded_at`). In the contract files a flag is `boolean`, a code is `text` with its `enum`, and the unit-less `TIER` is the text `1` to `4`.
**Row id.** The loader keeps one row per id, so a kind whose key has several columns (`metric-sample`, `slo-result`, `cloud-cost`, `capacity-observation`) carries `ROW_ID`, the key columns joined with hyphens, as its lake id. Incident and change rows keep their business id and the loader keeps the highest `VERSION` of an id within a load (`latest-by: VERSION`).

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

## machine (reference, dated snapshot; key HOST_ID)

The kind for a host, server or node is named `machine`, because the packaging rules reserve `host` as a site setting in pack files; its ids stay `HOST-<name>` and its mnemonic is `HOST`.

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
| ROW_ID | id | R | the loader's row id: `MET-`, host, metric and timestamp |
| HOST_ID | id | R | link |
| METRIC | code | R | `cpu_pct`, `heap_used_mb`, `mem_used_mb`, `disk_used_gb`, `load_1m`, `requests_per_s`, `p95_latency_ms` (extensible) |
| TS_UTC | timestamp | R | |
| VALUE | amount | R | in the metric's unit |
| UNIT | code | R | `pct`, `mb`, `gb`, `count`, `ms` |

Partitioned by `business_date`; raw samples kept `metric-retention-days`; a daily roll-up (min, max, avg, p95 per host and metric)
is a Delta table derived by the build command (`ops.metric-daily`: ROW_ID `MTD-...`, HOST_ID, METRIC, UNIT, MIN, MAX, AVG, P95, `source` = `derived`; `drishti.py it_operations build` writes it as JSONL into a temporary folder that is removed afterwards, then loads it; no file of it is committed). It has no contract and no test-data folder: it is derived, never supplied.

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
| slo-result.ROW_ID | id | R | the loader's row id: `SLOR-`, SLO name and date |
| slo-result.RESULT_DATE | date | R | |
| slo-result.GOOD_EVENTS, TOTAL_EVENTS | integer | R | as supplied by monitoring |
| slo-result.ATTAINMENT | amount | R | GOOD/TOTAL over the window, as supplied; the module shows it and its gap to target, it does not remeasure |

## cloud-cost (series; key ACCOUNT_ID + USAGE_DATE + SERVICE_ID + SKU)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ROW_ID | id | R | the loader's row id: `COST-`, account, date and SKU |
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
| `capacity-observation` (series; key INSTALL_ID + NODE_ID + RESOURCE + TS_UTC; ROW_ID `CAPO-...` is the loader id) | ROW_ID id R; INSTALL_ID text R; NODE_ID text R; RESOURCE code R (`cpu`, `heap`, `disk`, `lake_bytes`, `connections`); TS_UTC timestamp R; USED amount R; LIMIT amount O; UNIT code R |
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
| Own cluster | machine, metric-sample, capacity-observation | `tools/refresh_own_metrics.py` (reads `GET /api/v1/admin/health` and `/admin/capacity/live` through the public API with an administrator's token in `DRISHTI_API_TOKEN`; appends JSONL to `<out>/ops/<kind>/<kind>.<date>.jsonl`; internal-only) |
| Customer exports | service, machine, incident, change, slo-result, cloud-cost | the customer's job drops JSONL in the connector's landing folder (set in the `.ini`, anchored path) |
| Generator | all | `tools/generate_data.py` (seeded; `--out` or `DRISHTI_OPS_OUT`), checked by `drishti.py it_operations verify`, loaded by `drishti.py it_operations build` |

## Loading

JSONL under `${module.dir}/data/testdata/ops/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, then `drishti.py it_operations build --lake <the [lake.ops] root>` into Delta
`ops.<kind>`, then the pack's delta connector. Example (`incident`):

```json
{"INCIDENT_ID":"INC-10442","SERVICE_ID":"SVC-PAYMENTS","SEVERITY":2,"STATE":"resolved","OPENED_AT":"2026-11-30T14:05:00Z","RESOLVED_AT":"2026-11-30T15:20:00Z","TITLE":"Elevated error rate","VERSION":3,"business_date":"2026-11-30","source":"synthetic"}
```

## Sample data plan, public versus internal

All **synthetic** (or the owner's own cluster), nothing public. Profiles (the window ends 2026-11-30):

| Profile | Services | Hosts | Metrics | Incidents | Changes | SLOs and results | Cost | Committed |
|---|---|---|---|---|---|---|---|---|
| sample | 12 | 24 | 6 hosts x 5 metrics, 3 days, 15-minute steps (8,640 samples); capacity 3 nodes x 5 resources (4,320) | 60 (211 versions) | 50 (150 versions) | 24 SLOs, 30 days (720) | 3 accounts, 30 days (720) | yes: every table under 10,000 rows |
| small | 40 | 300 | 20 hosts, 7 days, 5-minute steps (about 600K) | 400 | 300 | 80 SLOs, 90 days | 6 accounts, 90 days (about 50K lines) | no, generated on demand |
| standard | 120 | 900 | 60 hosts, 14 days, 5-minute steps | 1,500 | 1,200 | 240 SLOs, 180 days | 10 accounts, 180 days | no, generated on demand |

Own-cluster metrics and drill figures are **internal-only** (never committed). The committed sample holds only generated data.
