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

Every word, group, function and endpoint the module exposes (all planned; declared in `module.yaml`, `console/plugin.yaml` and `cli/lab_operations_cli.py`).

**Command-bar words (mnemonics).** Type the word, then an id or a filter, then `<GO>`.

| Word | Opens | Example |
|---|---|---|
| `LAB` | the landing page (the module's home) | `LAB` |
| `LBIN` | the `instrument` kind | `LBIN --filter "STATUS=IN_PROCESS"` |
| `LBAS` | the `assay` kind | `LBAS --filter "business_date=2026-12-01"` |
| `LBSM` | the `sample` kind | `LBSM --filter "business_date=2026-12-01"` |
| `LBRN` | the `run` kind | `LBRN --filter "business_date=2026-12-01"` |
| `LBQC` | the `qc-result` kind | `LBQC --filter "business_date=2026-12-01"` |

**Command line** (the `lab-operations` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py lab-operations generate --seed 1 --days 30   # synthetic JSONL (seeded)
python tools/drishti.py lab-operations build --lake lake.lab          # JSONL -> Delta
python tools/drishti.py lab-operations verify                         # contracts
python tools/drishti.py lab-operations open                           # the landing page URL
python tools/drishti.py cmd LBIN --filter "STATUS=IN_PROCESS"
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model.

| Function | Signature | Does | Example |
|---|---|---|---|
| `z_score` | `z_score(measured, target, sd)` | how many standard deviations a QC measurement is from its supplied target (arithmetic on supplied figures) | `z_score(MEASURED, TARGET, SD)` |
| `tat_hours` | `tat_hours(received_ts, reported_ts)` | hours between two timestamps | `tat_hours(RECEIVED_TS, END_TS)` |

Rachana example: `qc-result | filter RESULT = "FAIL" | group by INSTRUMENT_ID | count`

Pivot presets: samples by SAMPLE_TYPE and STATUS; QC results by INSTRUMENT_ID and RESULT. BI measures:

| Measure | Expression |
|---|---|
| Samples | `count(sample)` |
| Runs | `count(run)` |
| Samples in runs | `sum(run.SAMPLE_COUNT)` |
| QC results | `count(qc-result)` |
| QC fails | `count(qc-result where RESULT = "FAIL")` |

**API endpoints** (`/m/lab-operations/api/...`, forwarded as the person to `/api/v1/lab-operations/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /summary` | the landing page's figures |
| `GET /kind/{kind}` | rows of a kind for a business date (`?date=`, `?filter=`); sensitive columns masked unless entitled |
| `GET /kind/{kind}/{id}` | one record |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/lab-operations/kind/instrument?date=2026-12-01"`

**GenUI and MCP tools** (read only, declared in `genui/tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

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

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:lab-throughput   # the Lab throughput board`. `module lab-operations` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
