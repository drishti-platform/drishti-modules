<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# hospital-operations: guide

> **Status.** The command words, the CLI group, the calc functions and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.hospital]
root = ${site.dir}/lakes/hospital
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `hospital-operations`, Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file hospital-operations-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, hospital-operations, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.hospital-operations]
enabled   = true
lake      = lake.hospital        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python <module-dir>/tools/generate_hospital_operations.py --out <module-dir>/data/testdata --days 3 --seed 1   # synthetic JSONL (seeded, deterministic)
python tools/drishti.py hospital-operations build --lake hospital          # JSONL test data -> Delta (one file per kind and business date, loaded with --as-of)
python tools/drishti.py hospital-operations verify                      # keys, business_date and source
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Open the module (`module hospital-operations` or the module switcher) and switch to the `Hospital` lens. Pivot any kind, open the BI model `hospital-operations`, and read a record with its command word.

The full list of words, CLI commands, functions, endpoints and tools is in section 8.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Hospital operations home | the landing page: freshness by table, what needs you |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/hospital_operations_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/hospital-operations/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module hospital-operations` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `HOFA` | the `facility` record page | `HOFA HOS-F-H01` |
| `HOWD` | the `ward` record page | `HOWD HOS-W-H01-W01` |
| `HOBC` | the `bed-census` record page | `HOBC HOS-C-H01-W01-2026-12-01` |
| `HOAD` | the `admission` record page | `HOAD HOS-A-0000001` |
| `HOWT` | the `waiting-time` record page | `HOWT HOS-T-H01-MEDICINE-ELECTIVE-2026-12-01` |
| `HOTS` | the `theatre-session` record page | `HOTS HOS-S-H01-T1-2026-12-01-AM` |
| `HOSF` | the `staffing` record page | `HOSF HOS-R-H01-W01-2026-12-01-DAY-NURSE` |
| `HOOCC` | pivot preset: Occupancy by ward | `HOOCC` |
| `HOWAIT` | pivot preset: Waiting by specialty | `HOWAIT` |

**Command line** (the `hospital-operations` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py hospital-operations kinds                       # the kinds, their words and keys
python tools/drishti.py hospital-operations lookup facility HOS-F-H01
python tools/drishti.py hospital-operations build --lake hospital --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py hospital-operations verify                      # keys, business_date and source
python <module-dir>/tools/generate_hospital_operations.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/hospital-operations/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `occupancy_pct` | `occupied, open` | occupied beds over open beds, as a fraction; null when no beds are open or either is missing | `occupancy_pct(BEDS_OCCUPIED, BEDS_OPEN)` | `occupancy_pct(42, 50) = 0.84` |
| `staffing_cover` | `actual_fte, planned_fte` | actual over planned FTE, as a fraction; null when planned is zero or either is missing | `staffing_cover(ACTUAL_FTE, PLANNED_FTE)` | `staffing_cover(18, 20) = 0.9` |
| `theatre_utilisation` | `used_min, planned_min` | minutes used over minutes planned, as a fraction; null when planned is zero or either is missing | `theatre_utilisation(USED_MIN, PLANNED_MIN)` | `theatre_utilisation(420, 480) = 0.875` |

<!-- calc-functions:end -->

Rachana example: `bed-census | group by WARD_ID | sum BEDS_OCCUPIED, BEDS_OPEN`

Pivot presets: occupancy by facility and ward; waiting by specialty and pathway. BI measures (model `hospital-operations`):

| Measure | Expression |
|---|---|
| Beds open | `sum(bed_census.BEDS_OPEN)` |
| Beds occupied | `sum(bed_census.BEDS_OCCUPIED)` |
| Occupancy % | `ratio(sum(bed_census.BEDS_OCCUPIED), sum(bed_census.BEDS_OPEN))` |
| Waiting | `sum(waiting_time.WAITING_COUNT)` |
| Staffing cover | `ratio(sum(staffing.ACTUAL_FTE), sum(staffing.PLANNED_FTE))` |
| Theatre use | `ratio(sum(theatre_session.USED_MIN), sum(theatre_session.PLANNED_MIN))` |

**API endpoints** (`/m/hospital-operations/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /facility/{id}` | one `facility` record (sensitive columns masked unless entitled) |
| `GET /ward/{id}` | one `ward` record (sensitive columns masked unless entitled) |
| `GET /bed-census/{id}` | one `bed-census` record (sensitive columns masked unless entitled) |
| `GET /admission/{id}` | one `admission` record (sensitive columns masked unless entitled) |
| `GET /waiting-time/{id}` | one `waiting-time` record (sensitive columns masked unless entitled) |
| `GET /theatre-session/{id}` | one `theatre-session` record (sensitive columns masked unless entitled) |
| `GET /staffing/{id}` | one `staffing` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/facility/HOS-F-H01"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `hospital_flow` | occupancy, admissions and discharges for a facility and date |
| `hospital_waits` | waiting list and over-target counts by specialty |

## 9. Troubleshooting

If a screen says "hospital.facility not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:hospital-operations`.

- **UI:** pick `hospital-operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module hospital-operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module hospital-operations` answers with the reason instead of opening anything.
