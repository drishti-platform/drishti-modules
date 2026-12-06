<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public-health: guide

> **Status.** The command words, the CLI group, the calc functions and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.phealth]
root = ${site.dir}/lakes/phealth
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `public-health` (its required modules geography are offered with it), Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file public-health-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, public-health, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.public-health]
enabled   = true
lake      = lake.phealth        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python <module-dir>/tools/generate_public_health.py --out <module-dir>/data/testdata --days 3 --seed 1   # synthetic JSONL (seeded, deterministic)
python tools/drishti.py public-health build --lake phealth          # JSONL test data -> Delta (one file per kind and business date, loaded with --as-of)
python tools/drishti.py public-health verify                      # keys, business_date and source
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Open the module (`module public-health` or the module switcher) and switch to the `Health` lens. Pivot any kind, open the BI model `public-health`, and read a record with its command word.

The full list of words, CLI commands, functions, endpoints and tools is in section 8.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Public health home | the landing page: freshness by table, what needs you |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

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

## 9. Troubleshooting

If a screen says "phealth.indicator not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:public-health`.

- **UI:** pick `public-health` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module public-health`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module public-health` answers with the reason instead of opening anything.
