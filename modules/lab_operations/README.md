---
module: lab_operations
title: Lab operations
domain: lab
version: 0.1.3
summary: Samples, assays, instruments, runs and quality control for a laboratory; links to genomics are optional
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab_operations

Samples, assays, instruments, runs and quality control for a laboratory; links to genomics are optional. Shell-capable: useful on its own.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

How a laboratory is running: which samples came in, which assays and instruments ran them, how long it took, and whether quality control passed. Subjects are pseudonymous references; the module never holds results that identify a person.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`genomics`, `clinical_trials`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `lab_operations`, domain `lab`: `instrument`, `assay`, `sample`, `run`, `qc-result` |
| Mnemonics | `LBIN` instrument, `LBAS` assay, `LBSM` sample, `LBRN` run, `LBQC` QC result |
| Lenses and homes | lens `Lab`; home `lab-throughput` (samples received and turnaround, instrument utilisation, QC pass rate) |
| BI models and reports | model `lab-throughput`; reports "Turnaround by assay", "QC trend by instrument" |
| Live tables | `run-live`: runs in progress and their latest status (blotter engine) |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `LBIN`, `LBAS`, `LBSM`, `LBRN`, `LBQC` |
| Pivot words | `LBSAMP`, `LBQCI` |
| CLI group | `python tools/drishti.py lab_operations <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/lab_operations/api/<kind>/{id}` |
| Calc functions | `z_score`, `tat_hours` |
| GenUI / MCP tools | `lab_throughput`, `lab_qc` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `z_score` | `measured, target, sd` | how many standard deviations a QC measurement is from its supplied target: (measured - target) / sd; null when sd is zero or any is missing | `z_score(MEASURED, TARGET, SD)` | `z_score(10.5, 10, 0.25) = 2` |
| `tat_hours` | `received_ts, reported_ts` | hours from the received timestamp to the reported timestamp (negative when reversed); timestamps without an offset are read as UTC; null when either is missing or not a timestamp | `tat_hours(RECEIVED_TS, END_TS)` | `tat_hours('2026-03-01T08:00:00Z', '2026-03-01T14:30:00Z') = 6.5` |

| Tool | What | Kinds |
|---|---|---|
| `lab_throughput` | samples received, runs and turnaround by assay and date |  |
| `lab_qc` | QC results of an instrument and assay with their z-scores |  |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `genomics`, `clinical_trials`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (check the source's current terms) |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Customer LIMS and instrument exports | all kinds | customer data, never committed |
| Public assay and ontology code lists (LOINC, optional) | assay code names | LOINC licence terms must be read before any use; the module does not ship them until checked |

## Sensitive data

`sample.SUBJECT_REF` is a pseudonymous token and is masked by default (hash). Collection dates stay at day precision and no names, dates of birth or addresses exist in any kind. When a sample is linked to genomics, only ids are shared: `GENOMICS_SAMPLE_ID` (optional). Study sponsors' sample volumes are **commercial** and covered by the same row rule as clinical_trials. Synthetic data only is committed.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `lab_operations-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | built |

## Landing page

`module.yaml` declares `landing: home:lab_operations`. `module lab_operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | Every catalogue module can be switched on with every other: shared link fields are declared identically, and a field two domains use for their own kinds links from its own pack only. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
