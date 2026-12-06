---
module: clinical-trials
title: Clinical trials
domain: trials
version: 0.1.0
summary: Trial registry (ClinicalTrials.gov public data), sites, arms, and a sponsor's own enrolment as supplied
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# clinical-trials

Trial registry (clinicaltrials.gov public data), sites, arms, and a sponsor's own enrolment as supplied. Shell-capable: useful on its own.

> **Status: planned (documents first; code follows).** Version `0.1.0` is the target of the first build.

## What it is

The public registry of clinical studies, their sites and arms, plus the enrolment a sponsor supplies for its own studies. It answers "which studies, where, in what phase, and how is recruitment going against target" and nothing about individual participants.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`geography`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `clinical-trials`, domain `trials`: `study`, `site`, `arm`, `enrolment` |
| Mnemonics | `CTST` study, `CTSI` site, `CTAR` arm, `CTEN` enrolment |
| Lenses and homes | lens `Trials`; home `trials-portfolio` (studies by phase and status, a site map, enrolment against target) |
| BI models and reports | model `trials-portfolio` (studies, sites, enrolment); report "Recruitment against target" |
| Live tables | `enrolment-live`: the latest enrolment per site, refreshed when a sponsor feed delivers |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/clinical_trials_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/clinical-trials/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module clinical-trials` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `CTST` | the `study` record page | `CTST TRL-S-NCT10000000` |
| `CTSI` | the `site` record page | `CTSI TRL-L-NCT10000000-01` |
| `CTAR` | the `arm` record page | `CTAR TRL-A-NCT10000000-01` |
| `CTEN` | the `enrolment` record page | `CTEN TRL-E-NCT10000000-01-2026-12-01` |
| `CTPHASE` | pivot preset: Studies by phase and status | `CTPHASE` |
| `CTENROL` | pivot preset: Enrolment by study | `CTENROL` |

**Command line** (the `clinical-trials` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py clinical-trials kinds                       # the kinds, their words and keys
python tools/drishti.py clinical-trials lookup study TRL-S-NCT10000000
python tools/drishti.py clinical-trials build --lake trials --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py clinical-trials verify                      # keys, business_date and source
python <module-dir>/tools/generate_clinical_trials.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/clinical-trials/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `enrolment_pct` | `enrolled, target` | enrolled over target, as a fraction; null when the target is zero or missing | `enrolment_pct(ENROLLED, SITE_TARGET)` | `enrolment_pct(45, 60) = 0.75` |
| `days_to_completion` | `primary_completion_date, as_of` | days from the business date to the registered primary completion date: completion date minus as-of date (negative when past); null when either is missing or not a date | `days_to_completion(PRIMARY_COMPLETION_DATE, business_date)` | `days_to_completion('2026-09-30', '2026-09-01') = 29` |

<!-- calc-functions:end -->

Rachana example: `study | filter STATUS = "RECRUITING" | group by PHASE | count`

Pivot presets: studies by PHASE and STATUS; enrolled against target by COUNTRY_ISO2. BI measures (model `clinical-trials`):

| Measure | Expression |
|---|---|
| Studies | `count(study)` |
| Sites | `count(site)` |
| Enrolled | `sum(enrolment.ENROLLED)` |
| Site target | `sum(enrolment.SITE_TARGET)` |
| Enrolment % | `ratio(sum(enrolment.ENROLLED), sum(enrolment.SITE_TARGET))` |

**API endpoints** (`/m/clinical-trials/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /study/{id}` | one `study` record (sensitive columns masked unless entitled) |
| `GET /site/{id}` | one `site` record (sensitive columns masked unless entitled) |
| `GET /arm/{id}` | one `arm` record (sensitive columns masked unless entitled) |
| `GET /enrolment/{id}` | one `enrolment` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/study/TRL-S-NCT10000000"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `trials_find` | find studies by condition, phase, status, sponsor or country |
| `trials_recruitment` | enrolment against target for a study, by site |

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `geography`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (to be re-checked in the public-data audit) |
|---|---|---|
| ClinicalTrials.gov API v2 (US National Library of Medicine) | studies, sites, arms, interventions, enrolment as registered | US government work; the site asks that the source and retrieval date are stated. Re-check in the audit. |
| Sponsor enrolment feed (customer) | actual enrolment per site per date for the sponsor's own studies | customer data, never committed; the synthetic generator stands in |
| WHO ICTRP (optional, later) | registrations from non-US registries | terms to be confirmed; internal only until checked |

## Sensitive data

No participant-level data is held at all: enrolment is a count per site and date. Site investigator names are not stored (a role only). A sponsor's own enrolment and targets are **commercial-confidential**: row rule on `SPONSOR` so a user sees only the sponsors they are entitled to; registry rows are public.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `clinical-trials-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:clinical-trials`. `module clinical-trials` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
