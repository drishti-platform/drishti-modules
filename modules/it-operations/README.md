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

> **Status: planned (documents only).** Target first version `0.1.0`. Nothing here is built. The `capacity` part exists today in
> the framework (`server/capacity`, `config/engines/capacity.yaml`) and moves into this module only after its coupling to the server
> assembly is measured; until then this module documents what it will contribute.

## What it is

Operations data as ordinary Drishti kinds, so the same pivot, BI, live tables and alerts that serve risk serve operations. Nothing is
monitored by this module itself: it shows what monitoring, ticketing and cloud billing systems supply, and the Drishti cluster's own
health and drill figures. It does not forecast capacity needs beyond the planner's supplied-input arithmetic already in the framework.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `it-operations`, domain `ops`: `service`, `host`, `metric-sample`, `incident`, `change`, `slo`, `slo-result`, `cloud-cost`, `capacity-observation`, `capacity-plan` |
| Mnemonics (planned) | `SVC`, `HOST`, `MET`, `INC`, `CHG`, `SLO`, `SLOR`, `COST`, `CAPO`, `CAPP` |
| Lenses and homes | the Operations lens; an Operations home: service health, open incidents, change calendar, SLO attainment, cost by service |
| Live tables | open incidents; current host status |
| Alert presets | SLO attainment below target; incident open beyond its severity's age; cost above a supplied budget |
| BI models and reports | model "service operations" (incidents, changes, SLOs by service and team); model "cloud cost"; reports: weekly service review, monthly cost review |
| Admin page | Capacity (through `admin-pages:`): the planner, its workbook template, live figures against limits |
| Engines | none of its own (the capacity engine stays configured by `config/engines/capacity.yaml`) |
| Console parts | service map (dependency graph from `service` links), timeline of incidents and changes, SLO bands |
| Pivot presets | incidents by service, severity and month; cost by service and cloud account |
| Knowledge | glossary (incident, change, SLO, SLI, error budget, MTTR, tier) |

## Dependencies

- **Framework:** pinned SDK; delta connector; live tables; alerts and issue lifecycle; for `capacity`, the server's capacity
  engine (read only through its public settings and API).
- **Required modules:** none. **Optional:** `geography` (cloud region and site to country on a map); `capacity` is part of this
  module's scope (catalogue row 12), not a separate dependency.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| A Drishti cluster's own metrics and drill/benchmark figures | host and metric samples, capacity observations | own data; no external terms |
| Customer monitoring, ticketing, change and cloud billing exports | service, host, incident, change, slo, cloud-cost | customer data: never committed; mapped by JSONL feeds the customer sets up (a later `source-<system>` family such as ServiceNow can map them) |
| Synthetic generator | all kinds, for tests and demos | ours; seeded |

No public data. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install it into an application or the Shell; users activate it. The Capacity admin page appears only for users
entitled to Admin. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Pack, contracts, generator, own-metrics feed | not started; third in build order |
| Capacity move | waits for the measured coupling of `server/capacity` to the assembly |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares a `landing:` entry: the Sutra, route or Home that opens first for this module. Here: `landing: home:operations   # the Operations home`.
`module it-operations` (command line or the console's command box) and the UI module switcher open it. Both respect per-user activation and
entitlements: a user who has not activated the module, or is not entitled to it, is told so and nothing opens.
