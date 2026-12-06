<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# it-operations: guide

> **Planned design.** Commands, settings and screens are the intended shape; the module is not built.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server and a lake section:

```ini
[lake.ops]
root = ${site.dir}/lakes/ops
```

## 2. Install

**UI:** Admin, Modules, Available, `it-operations`, Install. **CLI:**

```
python tools/drishti.py module install --file it-operations-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Entitle the IT roles (Admin, Modules, it-operations, Roles); each entitled user activates it. The Capacity page is shown only to
roles that also hold the Admin entitlement.

## 4. Configure through the app's `.ini`

```ini
[module.it-operations]
enabled        = true
lake           = lake.ops
own-metrics    = true            # feed this cluster's own metrics into metric-sample
own-metrics-interval-s = 60      # sampling interval
metric-retention-days  = 30      # raw samples; daily roll-ups are kept longer
cost-currency  = USD

[module.it-operations.capacity]
workbook-dir   = ${site.dir}/capacity   # where the planner's workbook is written
```

## 5. Load the data

```
python tools/drishti.py module data it-operations generate --profile small      # seeded synthetic JSONL
python tools/drishti.py module data it-operations build --lake lake.ops          # JSONL -> Delta
python tools/drishti.py module data it-operations verify
```

For real data, point the customer's export jobs at the landing folder named in the DATA_GUIDE (JSONL; CSV is on the deprecation path).

## 6. Use it

**In the UI.** Operations home: services by tier and health, open incidents (live), the change calendar, SLO attainment against target
and the cloud cost by service for the month. Click a service for its hosts, incidents, changes and SLO history. **Capacity** (Admin):
enter the expected users, positions and history, read the planner's figures, download the workbook, compare against the live
observations of this cluster.

**From the command line (planned):**

```
python tools/drishti.py cmd INC  --filter "STATE=open,SEVERITY<=2"
python tools/drishti.py cmd SLOR --filter "SERVICE_ID=SVC-PAYMENTS" --last 30
python tools/drishti.py cmd COST --filter "MONTH=2026-11" --by SERVICE_ID
python tools/drishti.py capacity plan --users 200 --out workbook      # existing framework capacity command, shown here for context
```

## 7. Alerts

Presets, off until enabled: SLO below target, incident open beyond age, cost above a supplied budget. They use the framework's alert
and issue lifecycle; this module only supplies the definitions.

## 8. Screens it adds

Operations home, Services (with map), Incidents, Changes, SLOs, Cloud cost, Capacity (Admin).

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:operations   # the Operations home` (a Sutra, route or Home). To open it:

- **UI:** pick `it-operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module it-operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module it-operations` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
