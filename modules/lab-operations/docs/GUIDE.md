<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab-operations: guide

> **Status.** The command words, the CLI group, the calc functions and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.lab]
root = ${site.dir}/lakes/lab
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `lab-operations`, Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file lab-operations-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, lab-operations, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.lab-operations]
enabled   = true
lake      = lake.lab        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python <module-dir>/tools/generate_lab_operations.py --out <module-dir>/data/testdata --days 3 --seed 1   # synthetic JSONL (seeded, deterministic)
python tools/drishti.py lab-operations build --lake lab          # JSONL test data -> Delta (one file per kind and business date, loaded with --as-of)
python tools/drishti.py lab-operations verify                      # keys, business_date and source
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Open the module (`module lab-operations` or the module switcher) and switch to the `Lab` lens. Pivot any kind, open the BI model `lab-operations`, and read a record with its command word.

The full list of words, CLI commands, functions, endpoints and tools is in section 8.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Lab operations home | the landing page: freshness by table, what needs you |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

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

## 9. Troubleshooting

If a screen says "lab.instrument not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:lab-operations`.

- **UI:** pick `lab-operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module lab-operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module lab-operations` answers with the reason instead of opening anything.
