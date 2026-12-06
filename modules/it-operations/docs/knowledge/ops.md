<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

# IT operations: knowledge

Operations data as ordinary Drishti kinds: what monitoring, ticketing, change and billing systems supply, and a Drishti cluster's own health and capacity figures. Nothing here monitors, predicts or prices.

## Glossary

### incident

An unplanned interruption or degradation of a service, as supplied by a ticketing system. One row per version; the latest version as of a date is current.

### change

A planned or emergency alteration of a service. A change that failed or rolled back, or caused an incident, is linked to it by CHANGE_ID.

### SLO

A target for a service, for example 99.9 percent availability over a rolling 28 days.

### SLI

The measured good-over-total behind an SLO. The module shows it as supplied by monitoring and does not remeasure.

### error budget

What an SLO allows to fail: one minus the target. The share left is 1 - (1 - attainment) / (1 - target); the function ops_error_budget_left computes it.

### MTTR

The average time from an incident's opening to its resolution, over the incidents selected.

### tier

A service's criticality from 1 (most critical) to 4. Alerts and reviews use it to rank services.

### capacity

What an install uses of each resource against its limit. The planner's arithmetic stays in the framework; the module records inputs, outputs and live figures.
