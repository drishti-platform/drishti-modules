<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# clinical-trials: guide

> **Planned design.** Commands and screens are the intended shape and will be corrected when the module is coded. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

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
python tools/drishti.py module data clinical-trials generate --seed 1 --days 30     # synthetic JSONL (seeded, deterministic)
python tools/drishti.py module data clinical-trials build --lake lake.trials          # JSONL test data -> Delta
python tools/drishti.py module data clinical-trials verify                         # contracts: presence, types, patterns, links
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Switch to the `Trials` lens and open the home (the landing page). Pivot any kind, open the BI model, and use the live tables where listed.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd CTST --filter "business_date=2026-12-01"        # study
python tools/drishti.py cmd CTSI --filter "business_date=2026-12-01"        # site
python tools/drishti.py cmd CTAR --filter "business_date=2026-12-01"        # arm
```

**From Rachana (planned):**

```
trials.study | group by NCT_ID | count
```

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Clinical trials home | the landing page: key figures, a map or chart per theme |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

Every word, group, function and endpoint the module exposes (all planned; declared in `module.yaml`, `console/plugin.yaml` and `cli/clinical_trials_cli.py`).

**Command-bar words (mnemonics).** Type the word, then an id or a filter, then `<GO>`.

| Word | Opens | Example |
|---|---|---|
| `TRIALS` | the landing page (the module's home) | `TRIALS` |
| `CTST` | the `study` kind | `CTST --filter "PHASE=PHASE3"` |
| `CTSI` | the `site` kind | `CTSI --filter "business_date=2026-12-01"` |
| `CTAR` | the `arm` kind | `CTAR --filter "business_date=2026-12-01"` |
| `CTEN` | the `enrolment` kind | `CTEN --filter "business_date=2026-12-01"` |

**Command line** (the `clinical-trials` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py clinical-trials generate --seed 1 --days 30   # synthetic JSONL (seeded)
python tools/drishti.py clinical-trials build --lake lake.trials          # JSONL -> Delta
python tools/drishti.py clinical-trials verify                         # contracts
python tools/drishti.py clinical-trials open                           # the landing page URL
python tools/drishti.py cmd CTST --filter "PHASE=PHASE3"
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model.

| Function | Signature | Does | Example |
|---|---|---|---|
| `enrolment_pct` | `enrolment_pct(enrolled, target)` | enrolled over target, as a fraction (null when the target is missing) | `enrolment_pct(ENROLLED, SITE_TARGET)` |
| `days_to_completion` | `days_to_completion(primary_completion_date, as_of)` | days from the business date to the registered primary completion date (negative when past) | `days_to_completion(PRIMARY_COMPLETION_DATE, business_date)` |

Rachana example: `study | filter STATUS = "RECRUITING" | group by PHASE | count`

Pivot presets: studies by PHASE and STATUS; enrolled against target by COUNTRY_ISO2. BI measures:

| Measure | Expression |
|---|---|
| Studies | `count(study)` |
| Sites | `count(site)` |
| Enrolled | `sum(enrolment.ENROLLED)` |
| Site target | `sum(enrolment.SITE_TARGET)` |
| Enrolment % | `ratio(sum(enrolment.ENROLLED), sum(enrolment.SITE_TARGET))` |

**API endpoints** (`/m/clinical-trials/api/...`, forwarded as the person to `/api/v1/clinical-trials/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /summary` | the landing page's figures |
| `GET /kind/{kind}` | rows of a kind for a business date (`?date=`, `?filter=`); sensitive columns masked unless entitled |
| `GET /kind/{kind}/{id}` | one record |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/clinical-trials/kind/study?date=2026-12-01"`

**GenUI and MCP tools** (read only, declared in `genui/tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `trials_find` | find studies by condition, phase, status, sponsor or country |
| `trials_recruitment` | enrolment against target for a study, by site |

## 9. Troubleshooting

If a screen says "trials.study not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:trials-portfolio   # the Trials portfolio`.

- **UI:** pick `clinical-trials` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module clinical-trials`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module clinical-trials` answers with the reason instead of opening anything.
