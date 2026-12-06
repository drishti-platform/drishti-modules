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

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CTST`, `CTSI`, `CTAR`, `CTEN` |
| Pivot words | `CTPHASE`, `CTENROL` |
| CLI group | `python tools/drishti.py clinical-trials <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/clinical-trials/api/<kind>/{id}` |
| Calc functions | `enrolment_pct`, `days_to_completion` |
| GenUI / MCP tools | `trials_find`, `trials_recruitment` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `enrolment_pct` | `enrolled, target` | enrolled over target, as a fraction; null when the target is zero or missing | `enrolment_pct(ENROLLED, SITE_TARGET)` | `enrolment_pct(45, 60) = 0.75` |
| `days_to_completion` | `primary_completion_date, as_of` | days from the business date to the registered primary completion date: completion date minus as-of date (negative when past); null when either is missing or not a date | `days_to_completion(PRIMARY_COMPLETION_DATE, business_date)` | `days_to_completion('2026-09-30', '2026-09-01') = 29` |

| Tool | What | Kinds |
|---|---|---|
| `trials_find` | find studies by condition, phase, status, sponsor or country |  |
| `trials_recruitment` | enrolment against target for a study, by site |  |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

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
| README, GUIDE, DATA_GUIDE | written |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:clinical-trials`. `module clinical-trials` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
