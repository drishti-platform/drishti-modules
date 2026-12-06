<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# clinical-trials: guide

> **Status.** The command words, the CLI group, the calc functions and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.trials]
root = ${site.dir}/lakes/trials
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `clinical-trials`, Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file clinical-trials-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, clinical-trials, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.clinical-trials]
enabled   = true
lake      = lake.trials        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python <module-dir>/tools/generate_clinical_trials.py --out <module-dir>/data/testdata --days 3 --seed 1   # synthetic JSONL (seeded, deterministic)
python tools/drishti.py clinical-trials build --lake trials          # JSONL test data -> Delta (one file per kind and business date, loaded with --as-of)
python tools/drishti.py clinical-trials verify                      # keys, business_date and source
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Open the module (`module clinical-trials` or the module switcher) and switch to the `Trials` lens. Pivot any kind, open the BI model `clinical-trials`, and read a record with its command word.

The full list of words, CLI commands, functions, endpoints and tools is in section 8.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Clinical trials home | the landing page: freshness by table, what needs you |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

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

## 9. Troubleshooting

If a screen says "trials.study not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:clinical-trials`.

- **UI:** pick `clinical-trials` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module clinical-trials`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module clinical-trials` answers with the reason instead of opening anything.
