---
module: public-health
title: Public health
domain: phealth
version: 0.1.0
summary: Public indicators (WHO and CDC style open data), disease surveillance counts and vaccination coverage, joined to geography
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public-health

Public indicators (who and cdc style open data), disease surveillance counts and vaccination coverage, joined to geography. Add-on: needs another module (see Dependencies).

> **Status: planned (documents first; code follows).** Version `0.1.0` is the target of the first build.

## What it is

Open public-health data in one shape: indicator definitions and values by country and year, weekly disease counts by region, and vaccination coverage. Everything is aggregate and public; it adds health context to maps and to the operational modules.

**Shell versus add-on:** **Add-on** (`use: add-on`). It is only useful with `geography` installed; activating it activates what it requires.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `public-health`, domain `phealth`: `indicator`, `indicator-value`, `surveillance-count`, `vaccination` |
| Mnemonics | `PHIN` indicator, `PHIV` indicator value, `PHSC` surveillance count, `PHVC` vaccination coverage |
| Lenses and homes | lens `Health`; home `phealth-overview` (indicator map, disease trend, coverage by region) |
| BI models and reports | model `phealth-overview`; reports "Indicator by country", "Weekly cases by region" |
| Map bindings | indicator values and surveillance counts colour the geography maps by `COUNTRY_ISO2` and `ADMIN1_ISO` |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/public_health_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/public-health/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module public-health` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `PHIN` | the `indicator` record page | `PHIN PH-I-SYN_LIFE_EXP` |
| `PHIV` | the `indicator-value` record page | `PHIV PH-V-SYN_LIFE_EXP-US-2018-ALL` |
| `PHSC` | the `surveillance-count` record page | `PHSC PH-C-MEASLES-US-2026-11-30` |
| `PHVC` | the `vaccination` record page | `PHVC PH-A-DTP3-US-2019` |
| `PHCASE` | pivot preset: Cases by country | `PHCASE` |
| `PHCOV` | pivot preset: Coverage by vaccine | `PHCOV` |

**Command line** (the `public-health` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py public-health kinds                       # the kinds, their words and keys
python tools/drishti.py public-health lookup indicator PH-I-SYN_LIFE_EXP
python tools/drishti.py public-health build --lake phealth --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py public-health verify                      # keys, business_date and source
python <module-dir>/tools/generate_public_health.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/public-health/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `rate_per_100k` | `cases, population` | cases per 100,000 people: cases / population * 100000; the population comes from the caller or an indicator; null when it is zero or either is missing | `rate_per_100k(CASES, population)` | `rate_per_100k(50, 200000) = 25` |
| `change_pct` | `value, previous` | relative change between two supplied values, in percent: (value - previous) / previous * 100; null when previous is zero or either is missing | `change_pct(VALUE, previous)` | `change_pct(110, 100) = 10` |

<!-- calc-functions:end -->

Rachana example: `surveillance-count | filter DISEASE_CODE = "MEASLES" | group by COUNTRY_ISO2 | sum CASES`

Pivot presets: cases by COUNTRY_ISO2 and WEEK_START; coverage by VACCINE_CODE and YEAR. BI measures (model `public-health`):

| Measure | Expression |
|---|---|
| Indicators | `count(indicator)` |
| Indicator values | `count(indicator_value)` |
| Cases | `sum(surveillance_count.CASES)` |
| Deaths | `sum(surveillance_count.DEATHS)` |
| Average coverage % | `avg(vaccination.COVERAGE_PCT)` |

**API endpoints** (`/m/public-health/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /indicator/{id}` | one `indicator` record (sensitive columns masked unless entitled) |
| `GET /indicator-value/{id}` | one `indicator-value` record (sensitive columns masked unless entitled) |
| `GET /surveillance-count/{id}` | one `surveillance-count` record (sensitive columns masked unless entitled) |
| `GET /vaccination/{id}` | one `vaccination` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/indicator/PH-I-SYN_LIFE_EXP"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `phealth_indicator` | an indicator by country and period |
| `phealth_cases` | weekly counts of a disease by region |

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: `geography`; optional: none. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (to be re-checked in the public-data audit) |
|---|---|---|
| WHO Global Health Observatory OData API | indicator definitions and values by country and year | CC BY-NC-SA 3.0 IGO: attribution, non-commercial, share-alike. **Internal demos only** until the owner decides; raised before any external or client use |
| CDC open data (data.cdc.gov) | US surveillance counts, vaccination coverage | US government data, generally public domain; each dataset's licence field must be read in the audit |
| Our World in Data vaccination series, optional | vaccination coverage | CC BY 4.0 for most series; attribution; re-check |
| Synthetic generator (seeded) | a small stand-in so demos run offline and WHO data stays out of shipped bundles | generated |

## Sensitive data

Aggregate public data only; no individual-level data of any kind. Small counts (below 5) in a source are kept as published and flagged in `SUPPRESSED`; the module never tries to reconstruct a suppressed figure. The WHO licence is the only access concern (non-commercial): WHO-sourced rows carry `source=who-gho` so a bundle can exclude them.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `public-health-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:public-health`. `module public-health` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
