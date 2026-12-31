<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: operate
minutes: 20
level: beginner
needs:
  modules: [it_operations]
  data: [service, incident, slo]
-->
# it_operations: tutorial

A hands-on walk from a loaded sample to a service review. About 20 minutes. Every step shows the screen, the command line and the YAML behind it. Commands marked "needs a running server" read through the server's API; `verify` and `build` run on the files alone.

## Step 1. Load the sample

**In the UI:** Admin, Lakes lists the eleven `ops.*` tables once they are loaded.

**From the command line:**

```
export DRISHTI_OPS_DATA=<module>/data/testdata
python tools/drishti.py it_operations verify --data $DRISHTI_OPS_DATA
python tools/drishti.py it_operations build --data $DRISHTI_OPS_DATA --lake <the [lake.ops] root>
```

`verify` prints the rows of each kind that is checked:

```
service                      24 rows
machine                      48 rows
slo                          48 rows
metric-sample             8,640 rows
incident                    211 rows
change                      150 rows
slo-result                  720 rows
cloud-cost                  720 rows
capacity-observation      4,320 rows
capacity-plan                 3 rows
0 problem(s)
```

`build` first derives `metric-daily` (min, max, average and 95th percentile per host, metric and day) from the samples, then loads the eleven `ops.*` tables.

**YAML:** `lakes/ops.yaml` names each table, its contract and its promoted columns:

```yaml
lake: ops
format: delta
root: ${lake.root}
tables:
  ops.service:
    uri: ${lake.root}/ops/service
    format: delta
    contract: service@1
    id: SERVICE_ID
    promote:
    - NAME
    - OWNER_TEAM
```

## Step 2. Look at a service

**In the UI:** `SVC SVC-PAYMENTS` shows owner, tier, environment and the services it depends on.

**From the command line (needs a running server):**

```
python tools/drishti.py it_operations show service SVC-PAYMENTS
python tools/drishti.py it_operations services --tier 1
```

**YAML:** the contract `packs/it_operations/contracts/service.contract.yaml` gives the command word and the key:

```yaml
kind: service
mnemonic: SVC
key: [SERVICE_ID]
id-pattern: [^SVC-]
dated-by: business_date
```

## Step 3. Open incidents

**In the UI:** `INC where STATE == 'open'` (the Operations Home lists them live). An incident is one row per version; the latest version as of a date is current. A version that names a `CHANGE_ID` links to the change that caused it (`CHG`).

**From the command line (needs a running server):**

```
python tools/drishti.py it_operations incidents --state open --max-severity 2
```

**YAML:** the measures that count them are in `tables/ops/service-operations.model.yaml`:

```yaml
measures:
  Open incidents:
    expr: calc(distinct(incidents.INCIDENT_ID), where = incidents.IS_OPEN)
  Severe incidents:
    expr: calc(distinct(incidents.INCIDENT_ID), where = incidents.IS_SEVERE)
    description: Severity 1 and 2.
```

## Step 4. Service levels

**In the UI:** `SLOR where SLO_ID == 'SLO-PAYMENTS-AVAIL'`. The module shows attainment as monitoring supplied it and its gap to target. The error budget left is `1 - (1 - attainment) / (1 - target)`; try it in a formula: `ops_error_budget_left(0.999, 0.9995)` is 0.5.

**From the command line (needs a running server):**

```
python tools/drishti.py it_operations slo-results --slo SLO-PAYMENTS-AVAIL --date 2026-11-30
```

**YAML:** the result kind is keyed by SLO and day (`slo-result.contract.yaml`):

```yaml
kind: slo-result
mnemonic: SLOR
key: [SLO_ID, RESULT_DATE]
id-pattern: [^SLOR-]
```

## Step 5. The weekly service review

**In the UI:** BI, Reports, **Weekly service review** (model `service-operations`): filter by team and tier; read incidents, severe incidents, MTTR in days, change failure rate and attainment against target by service.

**From the command line:**

```
python tools/drishti.py bi run service-operations weekly-service-review
```

**YAML:** `tables/ops/service-operations.model.yaml` defines the measures, for example `Change failure rate: ratio(calc(distinct(changes.CHANGE_ID), where = changes.IS_FAILED), distinct(changes.CHANGE_ID))`, and `rupaka/reports/weekly-service-review.report.yaml` binds the report to the model:

```yaml
report: weekly-service-review
title: Weekly service review
model: service-operations@1
```

## Step 6. Cloud cost

**In the UI:** **Monthly cost review** (model `cloud-cost`): cost by account and provider service against the prior period, and the untagged cost (lines with no service tag).

**From the command line (needs a running server):**

```
python tools/drishti.py it_operations cost --account acct-prod --date 2026-11-30
```

**YAML:** the report is `rupaka/reports/monthly-cost-review.report.yaml`, bound to the model `cloud-cost` in `tables/ops/cloud-cost.model.yaml`.

## Step 7. Feed your own cluster

**In the UI:** open the **Capacity headroom** report: the peak share of each limit by node. These figures are internal-only: never commit them.

**From the command line:**

```
export DRISHTI_API_TOKEN=<an administrator's personal API token>
python tools/refresh_own_metrics.py --install prod --node n1=http://<host>:<port> --out <folder outside any repository>
python tools/drishti.py it_operations build --data <that folder> --lake <the [lake.ops] root> --only machine --only metric-sample --only capacity-observation
```

**YAML:** the report is `rupaka/reports/capacity-headroom.report.yaml`, bound to the model in `tables/ops/cluster-capacity.model.yaml`.
