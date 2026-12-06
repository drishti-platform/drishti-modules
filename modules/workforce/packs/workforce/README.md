---
pack: workforce
module: workforce
domain: workforce
version: 0.1.0
kinds: [org-unit, headcount, movement, absence, pay-band]
data: public or synthetic only; every figure is shown as supplied (Drishti never prices or models)
---
# Workforce pack

Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details.

| Kind | Command | What it holds |
|---|---|---|
| `org-unit` | `WFOU` | A unit of the organisation tree. |
| `headcount` | `WFHC` | One person (pseudonymous) on one month end. |
| `movement` | `WFMV` | A join, leave, transfer or promotion. |
| `absence` | `WFAB` | A period of absence (coarse type only, no medical detail). |
| `pay-band` | `WFPB` | A pay band limits table (policy, not a person pay). |

Columns, keys, partitioning and sources: [../../docs/DATA_GUIDE.md](../../docs/DATA_GUIDE.md).
