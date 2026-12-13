<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab_operations: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/lab_operations/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `lab`. **Lake tables:** `lab.instrument`, `lab.assay`, `lab.sample`, `lab.run`, `lab.qc-result`.
**Reference snapshots** (full set per refresh date): `instrument`, `assay`. **Series** (new rows per business day): `sample`, `run`, `qc-result`. All are partitioned by `business_date`; an as-of query on a snapshot kind picks the latest snapshot on or before the date.

**Shell versus add-on:** shell-capable; works with no other module. **Landing:** `landing: home:lab_operations`.

**Dependencies:** required none; optional genomics, clinical_trials (declared as `required: false` in the data `needs.yaml`).

Presence: R required, O optional. Sens.: sensitivity tag (`PII` direct personal, `PII-pseudo` pseudonymous or banded, `commercial` confidential to its owner) and the mask or rule applied by default. Common columns on every table: `business_date`, `source`, `loaded_at`.

## instrument (a lab instrument; key INSTRUMENT_ID; id `LAB-I-...`; snapshot; on change (monthly snapshot))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| INSTRUMENT_ID | id | R | `LAB-I-` + code |  |
| NAME | text | R | instrument name |  |
| INSTRUMENT_TYPE | code | R | SEQUENCER, MASS_SPEC, ANALYSER, PCR, MICROSCOPE, ... |  |
| LAB_SITE | text | R | laboratory or room |  |
| COUNTRY_ISO2 | code | O | link to geography `country` |  |
| COMMISSIONED | date | O | in service since |  |
| NEXT_CALIBRATION | date | O | due date |  |

## assay (an assay or test definition; key ASSAY_CODE; id `LAB-A-...`; snapshot; on change (monthly snapshot))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| ASSAY_ID | id | R | `LAB-A-` + code |  |
| ASSAY_CODE | code | R | local code; business key |  |
| NAME | text | R | assay name |  |
| CATEGORY | code | R | CHEMISTRY, HAEMATOLOGY, MICROBIOLOGY, MOLECULAR, SEQUENCING |  |
| SAMPLE_TYPE | code | R | BLOOD, SERUM, URINE, TISSUE, SWAB, DNA |  |
| TARGET_TAT_H | integer | O | target turnaround (unit: hour) |  |
| INSTRUMENT_TYPE | code | O | the type that runs it |  |

## sample (a received sample (pseudonymous); key SAMPLE_ID; id `LAB-S-...`; series; daily (new samples of the business date))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| SAMPLE_ID | id | R | `LAB-S-` + sequence |  |
| SUBJECT_REF | id | O | pseudonymous subject token | PII-pseudo: hash |
| STUDY_REF | text | O | NCT id when the sample belongs to a study (link to clinical_trials `study`) |  |
| SAMPLE_TYPE | code | R | as in assay |  |
| COLLECTED_DATE | date | O | day precision only |  |
| RECEIVED_TS | timestamp | R | received at the lab |  |
| PRIORITY | code | O | ROUTINE, URGENT, STAT |  |
| STATUS | code | R | RECEIVED, IN_PROCESS, REPORTED, REJECTED, DISCARDED |  |
| REJECT_REASON | code | O | when rejected |  |
| GENOMICS_SAMPLE_ID | id | O | optional link to a genomics module sample |  |

## run (an assay run on an instrument; key RUN_ID; id `LAB-R-...`; series; daily; runs in progress in the live table)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| RUN_ID | id | R | `LAB-R-` + sequence |  |
| INSTRUMENT_ID | id | R | link to `instrument` |  |
| ASSAY_CODE | code | R | link to `assay` |  |
| SAMPLE_COUNT | integer | R | samples in the run |  |
| START_TS | timestamp | R | run start |  |
| END_TS | timestamp | O | run end when finished |  |
| STATUS | code | R | QUEUED, RUNNING, COMPLETE, FAILED, ABORTED |  |
| FAIL_REASON | text | O | when failed |  |
| SAMPLE_IDS | record list | O | sample ids in the run |  |

## qc-result (a quality-control measurement on a run; key QC_ID; id `LAB-Q-...`; series; daily)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| QC_ID | id | R | `LAB-Q-` + sequence |  |
| RUN_ID | id | R | link to `run` |  |
| INSTRUMENT_ID | id | R | link to `instrument` |  |
| ASSAY_CODE | code | R | link to `assay` |  |
| CONTROL_LEVEL | code | R | LOW, MID, HIGH |  |
| MEASURED | amount | R | measured value (unit in `UNIT`) |  |
| TARGET | amount | R | target mean as supplied |  |
| SD | amount | R | target standard deviation as supplied |  |
| UNIT | code | O | unit of measure |  |
| Z_SCORE | amount | O | (MEASURED - TARGET) / SD, computed at load only from supplied figures |  |
| RESULT | code | R | PASS, WARN, FAIL (as supplied by the lab's rules; not decided here) |  |

## Sensitive fields and masks

`sample.SUBJECT_REF` is a pseudonymous token and is masked by default (hash). Collection dates stay at day precision and no names, dates of birth or addresses exist in any kind. When a sample is linked to genomics, only ids are shared: `GENOMICS_SAMPLE_ID` (optional). Study sponsors' sample volumes are **commercial** and covered by the same row rule as clinical_trials. Synthetic data only is committed.

| Table.column | Tag | Default mask |
|---|---|---|
| sample.SUBJECT_REF | PII-pseudo | hash |

Masks: `hash` (stable token), `redact` (value hidden), `band` (kept only as a band), `region only` (coarsened to admin-1), `row rule` (the row is visible only to roles entitled to that value). Each sensitive field carries `sensitivity:` in its contract; the mask is applied in the pack and console parts until the framework's tag masks exist.

## Keys, history and contracts

- **Business keys:** instrument `INSTRUMENT_ID`; assay `ASSAY_CODE`; sample `SAMPLE_ID`; run `RUN_ID`; qc-result `QC_ID`. A key is unique within one `business_date` snapshot (reference kinds) or one business date (series kinds).
- **History:** rows are never updated in place; a change is a new dated row (snapshot kinds) or a new movement.
- **Contracts:** `contracts/<kind>.contract.yaml` per kind in the pack, class `fundamental`, with presence, type, pattern and `sensitivity` as in the tables above. Every link column must resolve in its target kind; a failed relationship is reported, never dropped silently.

## Joins to other modules' kinds

| Kind here | Column | Joins to |
|---|---|---|
| instrument | COUNTRY_ISO2 | geography `country` (optional) |
| sample | STUDY_REF | clinical_trials `study` NCT_ID (optional) |
| sample | GENOMICS_SAMPLE_ID | genomics module sample id (optional; only ids are shared) |
| run, qc-result | INSTRUMENT_ID, ASSAY_CODE | `instrument`, `assay` |

## Sources and refresh

| Source | Output | Terms |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Customer LIMS and instrument exports | all kinds | customer data, never committed |
| Public assay and ontology code lists (LOINC, optional) | assay code names | LOINC licence terms must be read before any use; the module does not ship them until checked |

Each public source has one standalone refresh script (`tools/refresh_<source>.py`) writing JSONL into the test-data layout; the synthetic generator is `tools/generate_data.py` (seeded, deterministic). Never one combined script. Refresh scripts for public sources are written but untested against the live source (none is run by the build). All licences are the owner's understanding and must be re-checked in the public-data audit before any data is shipped.

## Loading

1. A generator or refresh script writes `${module.dir}/data/testdata/lab/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz` (one file per business date).
2. `module data lab_operations build` loads them into Delta tables `lab.<kind>` under the named lake.
3. The pack's delta connector (declared in `pack.yaml`, enabled by the lake switch, `layout` columns `business_date` plus the key) serves the tables; tests run with the demo connector off.

Layout of one line of `instrument` (all required columns plus the system columns; values here are placeholders):

```json
{"INSTRUMENT_ID":"X-1", "NAME":"X-1", "INSTRUMENT_TYPE":"X-1", "LAB_SITE":"X-1", "business_date":"2026-12-01","source":"synthetic"}
```

## Sample data plan and public versus internal

Committed sample (synthetic unless stated, never above 10,000 rows per file): 25 instruments, 60 assays, 8,000 samples, 6,000 runs, 9,000 QC results. Larger profiles are generated on demand and never committed. Public-source rows carry their `source` so a bundle can exclude anything whose terms forbid redistribution; sizes are estimates, to be measured at build. No real personal data and no customer data is ever committed.
