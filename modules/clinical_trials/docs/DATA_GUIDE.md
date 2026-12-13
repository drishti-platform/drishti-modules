<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# clinical_trials: data guide

> **Built** (contracts, synthetic test data and its generator, lake form). The tables below are the shipped contracts (`packs/clinical_trials/contracts/`). General rules (JSONL then Delta then connector, `business_date` partition, as-of history, contract field attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `trials`. **Lake tables:** `trials.study`, `trials.site`, `trials.arm`, `trials.enrolment`.
**Reference snapshots** (full set per refresh date): `study`, `site`, `arm`. **Series** (new rows per business day): `enrolment`. All are partitioned by `business_date`; an as-of query on a snapshot kind picks the latest snapshot on or before the date.

**Shell versus add-on:** shell-capable; works with no other module. **Landing:** `landing: home:clinical_trials`.

**Dependencies:** required none; optional geography (declared as `required: false` in the data `needs.yaml`).

Presence: R required, O optional. Sens.: sensitivity tag (`PII` direct personal, `PII-pseudo` pseudonymous or banded, `commercial` confidential to its owner) and the mask or rule applied by default. Common columns on every table: `business_date`, `source`, `loaded_at`.

## study (the registered study; key NCT_ID; id `TRL-S-...`; snapshot; weekly (registry changes daily; weekly snapshot is enough for portfolio views))

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| STUDY_ID | id | R | `TRL-S-` + NCT id (`^TRL-S-NCT[0-9]{8}$`) |  |
| NCT_ID | code | R | registry number (`^NCT[0-9]{8}$`); the business key |  |
| TITLE | text | R | brief title |  |
| SPONSOR | text | R | lead sponsor as registered | commercial: row rule |
| SPONSOR_CLASS | code | O | INDUSTRY, NIH, OTHER_GOV, OTHER |  |
| PHASE | code | O | EARLY_PHASE1, PHASE1, PHASE1_PHASE2, PHASE2, PHASE2_PHASE3, PHASE3, PHASE4, NA |  |
| STUDY_TYPE | code | R | INTERVENTIONAL, OBSERVATIONAL, EXPANDED_ACCESS |  |
| STATUS | code | R | RECRUITING, COMPLETED, TERMINATED, ... as registered |  |
| CONDITION_MAIN | text | O | first listed condition |  |
| CONDITIONS | record list | O | all listed conditions |  |
| START_DATE | date | O | start (month precision filled to the first) |  |
| PRIMARY_COMPLETION_DATE | date | O | as registered |  |
| ENROLMENT_TARGET | integer | O | planned or actual enrolment as registered |  |
| ENROLMENT_TARGET_TYPE | code | O | ESTIMATED or ACTUAL |  |
| LAST_UPDATE_POSTED | date | R | registry last update date |  |

## site (a study location; key SITE_ID; id `TRL-L-...`; snapshot; weekly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| SITE_ID | id | R | `TRL-L-` + NCT id + `-` + sequence |  |
| NCT_ID | code | R | link to `study` |  |
| FACILITY | text | R | site name (an institution, not a person) |  |
| CITY | text | O | city |  |
| COUNTRY_ISO2 | code | R | link to geography `country` |  |
| ADMIN1_ISO | code | O | link to geography `admin1` where mappable |  |
| LAT | amount | O | degrees, when the registry gives it |  |
| LON | amount | O | degrees |  |
| SITE_STATUS | code | O | as registered |  |
| INVESTIGATOR_ROLE | text | O | role only (for example Principal Investigator); never a name |  |

## arm (an arm of a study with its interventions; key ARM_ID; id `TRL-A-...`; snapshot; weekly)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| ARM_ID | id | R | `TRL-A-` + NCT id + `-` + sequence |  |
| NCT_ID | code | R | link to `study` |  |
| ARM_LABEL | text | R | as registered |  |
| ARM_TYPE | code | O | EXPERIMENTAL, ACTIVE_COMPARATOR, PLACEBO_COMPARATOR, ... |  |
| INTERVENTIONS | record list | O | `{type, name}` per intervention |  |
| ARM_ENROLMENT_TARGET | integer | O | only where the sponsor supplies a per-arm target |  |

## enrolment (enrolment count per site and date (sponsor supplied); key NCT_ID + SITE_ID + business_date; id `TRL-E-...`; series; daily or weekly, as the sponsor delivers)

| Column | Type | Presence | Meaning | Sens. |
|---|---|---|---|---|
| ENROLMENT_ID | id | R | `TRL-E-` + site id + `-` + date |  |
| NCT_ID | code | R | link to `study` |  |
| SITE_ID | id | R | link to `site` |  |
| SCREENED | integer | O | cumulative screened |  |
| ENROLLED | integer | R | cumulative enrolled |  |
| RANDOMISED | integer | O | cumulative randomised |  |
| COMPLETED | integer | O | cumulative completed |  |
| WITHDRAWN | integer | O | cumulative withdrawn |  |
| SITE_TARGET | integer | O | site target as supplied | commercial: row rule |

## Sensitive fields and masks

No participant-level data is held at all: enrolment is a count per site and date. Site investigator names are not stored (a role only). A sponsor's own enrolment and targets are **commercial-confidential**: row rule on `SPONSOR` so a user sees only the sponsors they are entitled to; registry rows are public.

| Table.column | Tag | Default mask |
|---|---|---|
| study.SPONSOR | commercial | row rule |
| enrolment.SITE_TARGET | commercial | row rule |

Masks: `hash` (stable token), `redact` (value hidden), `band` (kept only as a band), `region only` (coarsened to admin-1), `row rule` (the row is visible only to roles entitled to that value). Each sensitive field carries `sensitivity:` in its contract; the mask is applied in the pack and console parts until the framework's tag masks exist.

## Keys, history and contracts

- **Business keys:** study `NCT_ID`; site `SITE_ID`; arm `ARM_ID`; enrolment `NCT_ID + SITE_ID + business_date`. A key is unique within one `business_date` snapshot (reference kinds) or one business date (series kinds).
- **History:** rows are never updated in place; a change is a new dated row (snapshot kinds) or a new movement.
- **Contracts:** `contracts/<kind>.contract.yaml` per kind in the pack, class `fundamental`, with presence, type, pattern and `sensitivity` as in the tables above. Every link column must resolve in its target kind; a failed relationship is reported, never dropped silently.

## Joins to other modules' kinds

| Kind here | Column | Joins to |
|---|---|---|
| study, site, arm, enrolment | NCT_ID | each other (study is the parent) |
| site | COUNTRY_ISO2, ADMIN1_ISO | geography `country`, `admin1` (optional; site maps need it) |
| lab_operations `sample` | STUDY_REF (text, optional) | study NCT_ID, only when a lab holds samples for a study |
| public_health | CONDITION_MAIN (text) | indicator names only by text match; no hard link |

## Sources and refresh

| Source | Output | Terms |
|---|---|---|
| ClinicalTrials.gov API v2 (US National Library of Medicine) | studies, sites, arms, interventions, enrolment as registered | US government work; the site asks that the source and retrieval date are stated. Re-check in the audit. |
| Sponsor enrolment feed (customer) | actual enrolment per site per date for the sponsor's own studies | customer data, never committed; the synthetic generator stands in |
| WHO ICTRP (optional, later) | registrations from non-US registries | terms to be confirmed; internal only until checked |

Each public source has one standalone refresh script (`tools/refresh_<source>.py`) writing JSONL into the test-data layout; the synthetic generator is `tools/generate_data.py` (seeded, deterministic). Never one combined script. Refresh scripts for public sources are written but untested against the live source (none is run by the build). All licences are the owner's understanding and must be re-checked in the public-data audit before any data is shipped.

## Loading

1. A generator or refresh script writes `${module.dir}/data/testdata/trials/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz` (one file per business date).
2. `module data clinical_trials build` loads them into Delta tables `trials.<kind>` under the named lake.
3. The pack's delta connector (declared in `pack.yaml`, enabled by the lake switch, `layout` columns `business_date` plus the key) serves the tables; tests run with the demo connector off.

Layout of one line of `study` (all required columns plus the system columns; values here are placeholders):

```json
{"STUDY_ID":"X-1", "NCT_ID":"X-1", "TITLE":"X-1", "SPONSOR":"X-1", "STUDY_TYPE":"X-1", "STATUS":"X-1", "LAST_UPDATE_POSTED":1, "business_date":"2026-12-01","source":"synthetic"}
```

## Sample data plan and public versus internal

Committed sample (synthetic unless stated, never above 10,000 rows per file): about 600 studies, 2,000 sites, 1,500 arms, 20,000 enrolment rows (10K-row cap applies to each committed file; the committed sample is smaller). Larger profiles are generated on demand and never committed. Public-source rows carry their `source` so a bundle can exclude anything whose terms forbid redistribution; sizes are estimates, to be measured at build. No real personal data and no customer data is ever committed.
