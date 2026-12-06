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
| Pack, contracts, test data, generator | planned in the code step of this batch |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:lab-throughput   # the Lab throughput board`. `module lab-operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
