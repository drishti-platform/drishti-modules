<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it_operations: tutorial

A hands-on walk from a loaded sample to a service review. About 20 minutes. Each step shows the screen, the command and the file.

## 1. Load the sample

```
export DRISHTI_OPS_DATA=<module>/data/testdata
python tools/drishti.py it_operations verify --data $DRISHTI_OPS_DATA
python tools/drishti.py it_operations build --data $DRISHTI_OPS_DATA --lake <the [lake.ops] root>
```

`build` first derives `metric-daily` (min, max, average and 95th percentile per host, metric and day) from the samples, then loads the eleven `ops.*` tables.

**UI:** Admin, Lakes lists them. **YAML:** `lakes/ops.yaml`, and the connector in `packs/it_operations/pack.yaml`.

## 2. Look at a service

**UI:** `SVC SVC-PAYMENTS` shows owner, tier, environment and the services it depends on. **CLI:** `python tools/drishti.py it_operations show service SVC-PAYMENTS`, or `python tools/drishti.py it_operations services --tier 1`.

## 3. Open incidents

**UI:** `INC where STATE == 'open'` (the Operations Home lists them live). **CLI:** `python tools/drishti.py it_operations incidents --state open --max-severity 2`.

An incident is one row per version; the latest version as of a date is current. A version that names a `CHANGE_ID` links to the change that caused it (`CHG`).

## 4. Service levels

**UI:** `SLOR where SLO_ID == 'SLO-PAYMENTS-AVAIL'`. **CLI:** `python tools/drishti.py it_operations slo-results --slo SLO-PAYMENTS-AVAIL --date 2026-11-30`.

The module shows attainment as monitoring supplied it and its gap to target. The error budget left is `1 - (1 - attainment) / (1 - target)`; try it in a formula: `ops_error_budget_left(0.999, 0.9995)` is 0.5.

## 5. The weekly service review

**UI:** BI, Reports, **Weekly service review** (model `service-operations`): filter by team and tier; read incidents, severe incidents, MTTR in days, change failure rate and attainment against target by service. **CLI:** `python tools/drishti.py bi run service-operations weekly-service-review`.

**YAML:** `bi/tables/ops/service-operations.model.yaml` defines the measures, for example `Change failure rate: ratio(calc(distinct(changes.CHANGE_ID), where = changes.IS_FAILED), distinct(changes.CHANGE_ID))`.

## 6. Cloud cost

**UI:** **Monthly cost review** (model `cloud-cost`): cost by account and provider service against the prior period, and the untagged cost (lines with no service tag). **CLI:** `python tools/drishti.py it_operations cost --account acct-prod --date 2026-11-30`.

## 7. Feed your own cluster

```
export DRISHTI_API_TOKEN=<an administrator's personal API token>
python tools/refresh_own_metrics.py --install prod --node n1=http://<host>:<port> --out <folder outside any repository>
python tools/drishti.py it_operations build --data <that folder> --lake <the [lake.ops] root> --only machine --only metric-sample --only capacity-observation
```

Open the **Capacity headroom** report: the peak share of each limit by node. These figures are internal-only: never commit them.
