---
module: lab-operations
title: Lab operations
domain: lab
version: 0.1.0
summary: Samples, assays, instruments, runs and quality control for a laboratory; links to genomics are optional
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab-operations

Samples, assays, instruments, runs and quality control for a laboratory; links to genomics are optional. Shell-capable: useful on its own.

> **Status: planned (documents first; code follows).** Version `0.1.0` is the target of the first build.

## What it is

How a laboratory is running: which samples came in, which assays and instruments ran them, how long it took, and whether quality control passed. Subjects are pseudonymous references; the module never holds results that identify a person.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`genomics`, `clinical-trials`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `lab-operations`, domain `lab`: `instrument`, `assay`, `sample`, `run`, `qc-result` |
| Mnemonics | `LBIN` instrument, `LBAS` assay, `LBSM` sample, `LBRN` run, `LBQC` QC result |
| Lenses and homes | lens `Lab`; home `lab-throughput` (samples received and turnaround, instrument utilisation, QC pass rate) |
| BI models and reports | model `lab-throughput`; reports "Turnaround by assay", "QC trend by instrument" |
| Live tables | `run-live`: runs in progress and their latest status (blotter engine) |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/lab_operations_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/lab-operations/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module lab-operations` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `LBIN` | the `instrument` record page | `LBIN LAB-I-I01` |
| `LBAS` | the `assay` record page | `LBAS LAB-A-GLU` |
| `LBSM` | the `sample` record page | `LBSM LAB-S-0000001` |
| `LBRN` | the `run` record page | `LBRN LAB-R-0000001` |
| `LBQC` | the `qc-result` record page | `LBQC LAB-Q-0000001` |
| `LBSAMP` | pivot preset: Samples by type and status | `LBSAMP` |
| `LBQCI` | pivot preset: QC results by instrument | `LBQCI` |

**Command line** (the `lab-operations` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py lab-operations kinds                       # the kinds, their words and keys
python tools/drishti.py lab-operations lookup instrument LAB-I-I01
python tools/drishti.py lab-operations build --lake lab --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py lab-operations verify                      # keys, business_date and source
python <module-dir>/tools/generate_lab_operations.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/lab-operations/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `z_score` | `measured, target, sd` | how many standard deviations a QC measurement is from its supplied target: (measured - target) / sd; null when sd is zero or any is missing | `z_score(MEASURED, TARGET, SD)` | `z_score(10.5, 10, 0.25) = 2` |
| `tat_hours` | `received_ts, reported_ts` | hours from the received timestamp to the reported timestamp (negative when reversed); timestamps without an offset are read as UTC; null when either is missing or not a timestamp | `tat_hours(RECEIVED_TS, END_TS)` | `tat_hours('2026-03-01T08:00:00Z', '2026-03-01T14:30:00Z') = 6.5` |

<!-- calc-functions:end -->

Rachana example: `qc-result | filter RESULT = "FAIL" | group by INSTRUMENT_ID | count`

Pivot presets: samples by SAMPLE_TYPE and STATUS; QC results by INSTRUMENT_ID and RESULT. BI measures (model `lab-operations`):

| Measure | Expression |
|---|---|
| Samples | `count(sample)` |
| Runs | `count(run)` |
| Samples in runs | `sum(run.SAMPLE_COUNT)` |
| QC results | `count(qc_result)` |

**API endpoints** (`/m/lab-operations/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /instrument/{id}` | one `instrument` record (sensitive columns masked unless entitled) |
| `GET /assay/{id}` | one `assay` record (sensitive columns masked unless entitled) |
| `GET /sample/{id}` | one `sample` record (sensitive columns masked unless entitled) |
| `GET /run/{id}` | one `run` record (sensitive columns masked unless entitled) |
| `GET /qc-result/{id}` | one `qc-result` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/instrument/LAB-I-I01"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `lab_throughput` | samples received, runs and turnaround by assay and date |
| `lab_qc` | QC results of an instrument and assay with their z-scores |

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `genomics`, `clinical-trials`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (to be re-checked in the public-data audit) |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Customer LIMS and instrument exports | all kinds | customer data, never committed |
| Public assay and ontology code lists (LOINC, optional) | assay code names | LOINC licence terms must be read before any use; the module does not ship them until checked |

## Sensitive data

`sample.SUBJECT_REF` is a pseudonymous token and is masked by default (hash). Collection dates stay at day precision and no names, dates of birth or addresses exist in any kind. When a sample is linked to genomics, only ids are shared: `GENOMICS_SAMPLE_ID` (optional). Study sponsors' sample volumes are **commercial** and covered by the same row rule as clinical-trials. Synthetic data only is committed.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `lab-operations-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:lab-operations`. `module lab-operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
