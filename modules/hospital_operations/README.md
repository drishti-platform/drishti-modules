---
module: hospital_operations
title: Hospital operations
domain: hospital
version: 0.1.3
summary: Admissions, beds, waiting times, theatres and staffing for hospitals; synthetic data, live tables
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# hospital_operations

Admissions, beds, waiting times, theatres and staffing for hospitals; synthetic data, live tables. Shell-capable: useful on its own.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

How a hospital or a health system is running: which wards and beds are occupied, how long people wait, how theatres are used, and whether staffing covers demand. The shipped data is synthetic; a customer feeds its own operational extracts, and personal fields are masked by default.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`geography`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `hospital_operations`, domain `hospital`: `facility`, `ward`, `bed-census`, `admission`, `waiting-time`, `theatre-session`, `staffing` |
| Mnemonics | `HOFA`, `HOWD`, `HOBC`, `HOAD`, `HOWT`, `HOTS`, `HOSF` |
| Lenses and homes | lens `Hospital`; home `hospital-flow` (occupancy by ward, waiting times against target, theatre use, staffing cover) |
| BI models and reports | model `hospital-flow`; reports "Occupancy and flow", "Theatre utilisation" |
| Live tables | `bed-state-live`: the current state of every bed from the blotter engine (snapshot from the lake plus live movements by key) |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `HOFA`, `HOWD`, `HOBC`, `HOAD`, `HOWT`, `HOTS`, `HOSF` |
| Pivot words | `HOOCC`, `HOWAIT` |
| CLI group | `python tools/drishti.py hospital_operations <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/hospital_operations/api/<kind>/{id}` |
| Calc functions | `occupancy_pct`, `staffing_cover`, `theatre_utilisation` |
| GenUI / MCP tools | `hospital_flow`, `hospital_waits` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `occupancy_pct` | `occupied, open` | occupied beds over open beds, as a fraction; null when no beds are open or either is missing | `occupancy_pct(BEDS_OCCUPIED, BEDS_OPEN)` | `occupancy_pct(42, 50) = 0.84` |
| `staffing_cover` | `actual_fte, planned_fte` | actual over planned FTE, as a fraction; null when planned is zero or either is missing | `staffing_cover(ACTUAL_FTE, PLANNED_FTE)` | `staffing_cover(18, 20) = 0.9` |
| `theatre_utilisation` | `used_min, planned_min` | minutes used over minutes planned, as a fraction; null when planned is zero or either is missing | `theatre_utilisation(USED_MIN, PLANNED_MIN)` | `theatre_utilisation(420, 480) = 0.875` |

| Tool | What | Kinds |
|---|---|---|
| `hospital_flow` | occupancy, admissions and discharges for a facility and date |  |
| `hospital_waits` | waiting list and over-target counts by specialty |  |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `geography`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (check the source's current terms) |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Public statistics, optional (for example NHS England waiting-time and bed-availability releases, Open Government Licence) | facility-level aggregates for `waiting-time` and `bed-census` | Open Government Licence v3.0; attribution; re-check in the audit |
| Customer extracts (ADT, theatre and rostering systems) | all kinds | customer data, never committed; mapped by a source module later |

## Sensitive data

`admission` is the only kind that refers to a patient. It carries a **pseudonymous reference** (`PATIENT_REF`), never a name, address, date of birth or national id; age is a band, postcode a region only. `PATIENT_REF` and `DIAGNOSIS_GROUP` are masked by default (hash and redact) and need an entitled role to unmask. Staffing is counts per ward and shift, never named staff. **The shipped data is synthetic; no real patient data is ever committed.** Until the framework's tag masks exist, the module marks the columns in its contracts (`sensitivity:`) and the pack applies masks in the console parts.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `hospital_operations-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | built |

## Landing page

`module.yaml` declares `landing: home:hospital_operations`. `module hospital_operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
