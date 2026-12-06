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
| Pack, contracts, test data, generator | planned in the code step of this batch |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:hospital-flow   # the Hospital flow board`. `module hospital-operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
