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

Every word, group, function and endpoint the module exposes (all planned; declared in `module.yaml`, `console/plugin.yaml` and `cli/public_health_cli.py`).

**Command-bar words (mnemonics).** Type the word, then an id or a filter, then `<GO>`.

| Word | Opens | Example |
|---|---|---|
| `PHEALTH` | the landing page (the module's home) | `PHEALTH` |
| `PHIN` | the `indicator` kind | `PHIN --filter "COUNTRY_ISO2=CA"` |
| `PHIV` | the `indicator-value` kind | `PHIV --filter "business_date=2026-12-01"` |
| `PHSC` | the `surveillance-count` kind | `PHSC --filter "business_date=2026-12-01"` |
| `PHVC` | the `vaccination` kind | `PHVC --filter "business_date=2026-12-01"` |

**Command line** (the `public-health` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py public-health generate --seed 1 --days 30   # synthetic JSONL (seeded)
python tools/drishti.py public-health build --lake lake.phealth          # JSONL -> Delta
python tools/drishti.py public-health verify                         # contracts
python tools/drishti.py public-health open                           # the landing page URL
python tools/drishti.py cmd PHIN --filter "COUNTRY_ISO2=CA"
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model.

| Function | Signature | Does | Example |
|---|---|---|---|
| `rate_per_100k` | `rate_per_100k(cases, population)` | cases per 100,000 people (needs a population supplied by the caller or an indicator) | `rate_per_100k(CASES, population)` |
| `change_pct` | `change_pct(value, previous)` | relative change between two supplied values | `change_pct(VALUE, previous)` |

Rachana example: `surveillance-count | filter DISEASE_CODE = "MEASLES" | group by COUNTRY_ISO2 | sum CASES`

Pivot presets: cases by COUNTRY_ISO2 and WEEK_START; coverage by VACCINE_CODE and YEAR. BI measures:

| Measure | Expression |
|---|---|
| Indicators | `count(indicator)` |
| Indicator values | `count(indicator-value)` |
| Cases | `sum(surveillance-count.CASES)` |
| Deaths | `sum(surveillance-count.DEATHS)` |
| Average coverage % | `avg(vaccination.COVERAGE_PCT)` |

**API endpoints** (`/m/public-health/api/...`, forwarded as the person to `/api/v1/public-health/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /summary` | the landing page's figures |
| `GET /kind/{kind}` | rows of a kind for a business date (`?date=`, `?filter=`); sensitive columns masked unless entitled |
| `GET /kind/{kind}/{id}` | one record |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/public-health/kind/indicator?date=2026-12-01"`

**GenUI and MCP tools** (read only, declared in `genui/tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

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

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:phealth-overview   # the Public health overview`. `module public-health` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
