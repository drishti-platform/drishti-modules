---
module: hospital-operations
title: Hospital operations
domain: hospital
version: 0.1.0
summary: Admissions, beds, waiting times, theatres and staffing for hospitals; synthetic data, live tables
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# hospital-operations

Admissions, beds, waiting times, theatres and staffing for hospitals; synthetic data, live tables. Shell-capable: useful on its own.

> **Status: planned (documents first; code follows).** Version `0.1.0` is the target of the first build.

## What it is

How a hospital or a health system is running: which wards and beds are occupied, how long people wait, how theatres are used, and whether staffing covers demand. The shipped data is synthetic; a customer feeds its own operational extracts, and personal fields are masked by default.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`geography`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `hospital-operations`, domain `hospital`: `facility`, `ward`, `bed-census`, `admission`, `waiting-time`, `theatre-session`, `staffing` |
| Mnemonics | `HOFA`, `HOWD`, `HOBC`, `HOAD`, `HOWT`, `HOTS`, `HOSF` (planned, to be confirmed against the pack-code rules) |
| Lenses and homes | lens `Hospital`; home `hospital-flow` (occupancy by ward, waiting times against target, theatre use, staffing cover) |
| BI models and reports | model `hospital-flow`; reports "Occupancy and flow", "Theatre utilisation" |
| Live tables | `bed-state-live`: the current state of every bed from the blotter engine (snapshot from the lake plus live movements by key) |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/hospital_operations_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/hospital-operations/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module hospital-operations` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `HOFA` | the `facility` record page | `HOFA HOS-F-H01` |
| `HOWD` | the `ward` record page | `HOWD HOS-W-H01-W01` |
| `HOBC` | the `bed-census` record page | `HOBC HOS-C-H01-W01-2026-12-01` |
| `HOAD` | the `admission` record page | `HOAD HOS-A-0000001` |
| `HOWT` | the `waiting-time` record page | `HOWT HOS-T-H01-MEDICINE-ELECTIVE-2026-12-01` |
| `HOTS` | the `theatre-session` record page | `HOTS HOS-S-H01-T1-2026-12-01-AM` |
| `HOSF` | the `staffing` record page | `HOSF HOS-R-H01-W01-2026-12-01-DAY-NURSE` |
| `HOOCC` | pivot preset: Occupancy by ward | `HOOCC` |
| `HOWAIT` | pivot preset: Waiting by specialty | `HOWAIT` |

**Command line** (the `hospital-operations` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py hospital-operations kinds                       # the kinds, their words and keys
python tools/drishti.py hospital-operations lookup facility HOS-F-H01
python tools/drishti.py hospital-operations build --lake hospital --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py hospital-operations verify                      # keys, business_date and source
python <module-dir>/tools/generate_hospital_operations.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/hospital-operations/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `occupancy_pct` | `occupied, open` | occupied beds over open beds, as a fraction; null when no beds are open or either is missing | `occupancy_pct(BEDS_OCCUPIED, BEDS_OPEN)` | `occupancy_pct(42, 50) = 0.84` |
| `staffing_cover` | `actual_fte, planned_fte` | actual over planned FTE, as a fraction; null when planned is zero or either is missing | `staffing_cover(ACTUAL_FTE, PLANNED_FTE)` | `staffing_cover(18, 20) = 0.9` |
| `theatre_utilisation` | `used_min, planned_min` | minutes used over minutes planned, as a fraction; null when planned is zero or either is missing | `theatre_utilisation(USED_MIN, PLANNED_MIN)` | `theatre_utilisation(420, 480) = 0.875` |

<!-- calc-functions:end -->

Rachana example: `bed-census | group by WARD_ID | sum BEDS_OCCUPIED, BEDS_OPEN`

Pivot presets: occupancy by facility and ward; waiting by specialty and pathway. BI measures (model `hospital-operations`):

| Measure | Expression |
|---|---|
| Beds open | `sum(bed_census.BEDS_OPEN)` |
| Beds occupied | `sum(bed_census.BEDS_OCCUPIED)` |
| Occupancy % | `ratio(sum(bed_census.BEDS_OCCUPIED), sum(bed_census.BEDS_OPEN))` |
| Waiting | `sum(waiting_time.WAITING_COUNT)` |
| Staffing cover | `ratio(sum(staffing.ACTUAL_FTE), sum(staffing.PLANNED_FTE))` |
| Theatre use | `ratio(sum(theatre_session.USED_MIN), sum(theatre_session.PLANNED_MIN))` |

**API endpoints** (`/m/hospital-operations/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /facility/{id}` | one `facility` record (sensitive columns masked unless entitled) |
| `GET /ward/{id}` | one `ward` record (sensitive columns masked unless entitled) |
| `GET /bed-census/{id}` | one `bed-census` record (sensitive columns masked unless entitled) |
| `GET /admission/{id}` | one `admission` record (sensitive columns masked unless entitled) |
| `GET /waiting-time/{id}` | one `waiting-time` record (sensitive columns masked unless entitled) |
| `GET /theatre-session/{id}` | one `theatre-session` record (sensitive columns masked unless entitled) |
| `GET /staffing/{id}` | one `staffing` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/facility/HOS-F-H01"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `hospital_flow` | occupancy, admissions and discharges for a facility and date |
| `hospital_waits` | waiting list and over-target counts by specialty |

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `geography`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (to be re-checked in the public-data audit) |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Public statistics, optional (for example NHS England waiting-time and bed-availability releases, Open Government Licence) | facility-level aggregates for `waiting-time` and `bed-census` | Open Government Licence v3.0; attribution; re-check in the audit |
| Customer extracts (ADT, theatre and rostering systems) | all kinds | customer data, never committed; mapped by a source module later |

## Sensitive data

`admission` is the only kind that refers to a patient. It carries a **pseudonymous reference** (`PATIENT_REF`), never a name, address, date of birth or national id; age is a band, postcode a region only. `PATIENT_REF` and `DIAGNOSIS_GROUP` are masked by default (hash and redact) and need an entitled role to unmask. Staffing is counts per ward and shift, never named staff. **The shipped data is synthetic; no real patient data is ever committed.** Until the framework's tag masks exist, the module marks the columns in its contracts (`sensitivity:`) and the pack applies masks in the console parts.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `hospital-operations-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:hospital-operations`. `module hospital-operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
