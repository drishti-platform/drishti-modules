<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# hospital-operations: guide

> **Planned design.** Commands and screens are the intended shape and will be corrected when the module is coded. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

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
python tools/drishti.py module data hospital-operations generate --seed 1 --days 30     # synthetic JSONL (seeded, deterministic)
python tools/drishti.py module data hospital-operations build --lake lake.hospital          # JSONL test data -> Delta
python tools/drishti.py module data hospital-operations verify                         # contracts: presence, types, patterns, links
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Switch to the `Hospital` lens and open the home (the landing page). Pivot any kind, open the BI model, and use the live tables where listed.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd HOFA --filter "business_date=2026-12-01"        # facility
python tools/drishti.py cmd HOWD --filter "business_date=2026-12-01"        # ward
python tools/drishti.py cmd HOBC --filter "business_date=2026-12-01"        # bed-census
```

**From Rachana (planned):**

```
hospital.facility | group by NAME | count
```

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Hospital operations home | the landing page: key figures, a map or chart per theme |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

Every word, group, function and endpoint the module exposes (all planned; declared in `module.yaml`, `console/plugin.yaml` and `cli/hospital_operations_cli.py`).

**Command-bar words (mnemonics).** Type the word, then an id or a filter, then `<GO>`.

| Word | Opens | Example |
|---|---|---|
| `HOSP` | the landing page (the module's home) | `HOSP` |
| `HOFA` | the `facility` kind | `HOFA --filter "SPECIALTY=ICU"` |
| `HOWD` | the `ward` kind | `HOWD --filter "business_date=2026-12-01"` |
| `HOBC` | the `bed-census` kind | `HOBC --filter "business_date=2026-12-01"` |
| `HOAD` | the `admission` kind | `HOAD --filter "business_date=2026-12-01"` |
| `HOWT` | the `waiting-time` kind | `HOWT --filter "business_date=2026-12-01"` |
| `HOTS` | the `theatre-session` kind | `HOTS --filter "business_date=2026-12-01"` |
| `HOSF` | the `staffing` kind | `HOSF --filter "business_date=2026-12-01"` |

**Command line** (the `hospital-operations` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py hospital-operations generate --seed 1 --days 30   # synthetic JSONL (seeded)
python tools/drishti.py hospital-operations build --lake lake.hospital          # JSONL -> Delta
python tools/drishti.py hospital-operations verify                         # contracts
python tools/drishti.py hospital-operations open                           # the landing page URL
python tools/drishti.py cmd HOFA --filter "SPECIALTY=ICU"
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model.

| Function | Signature | Does | Example |
|---|---|---|---|
| `occupancy_pct` | `occupancy_pct(occupied, open)` | occupied beds over open beds, as a fraction | `occupancy_pct(BEDS_OCCUPIED, BEDS_OPEN)` |
| `staffing_cover` | `staffing_cover(actual_fte, planned_fte)` | actual over planned FTE, as a fraction | `staffing_cover(ACTUAL_FTE, PLANNED_FTE)` |
| `theatre_utilisation` | `theatre_utilisation(used_min, planned_min)` | minutes used over minutes planned | `theatre_utilisation(USED_MIN, PLANNED_MIN)` |

Rachana example: `bed-census | group by WARD_ID | sum BEDS_OCCUPIED, BEDS_OPEN`

Pivot presets: occupancy by facility and ward; waiting by specialty and pathway. BI measures:

| Measure | Expression |
|---|---|
| Beds open | `sum(bed-census.BEDS_OPEN)` |
| Beds occupied | `sum(bed-census.BEDS_OCCUPIED)` |
| Occupancy % | `ratio(sum(bed-census.BEDS_OCCUPIED), sum(bed-census.BEDS_OPEN))` |
| Waiting | `sum(waiting-time.WAITING_COUNT)` |
| Staffing cover | `ratio(sum(staffing.ACTUAL_FTE), sum(staffing.PLANNED_FTE))` |
| Theatre use | `ratio(sum(theatre-session.USED_MIN), sum(theatre-session.PLANNED_MIN))` |

**API endpoints** (`/m/hospital-operations/api/...`, forwarded as the person to `/api/v1/hospital-operations/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /summary` | the landing page's figures |
| `GET /kind/{kind}` | rows of a kind for a business date (`?date=`, `?filter=`); sensitive columns masked unless entitled |
| `GET /kind/{kind}/{id}` | one record |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/hospital-operations/kind/facility?date=2026-12-01"`

**GenUI and MCP tools** (read only, declared in `genui/tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `hospital_flow` | occupancy, admissions and discharges for a facility and date |
| `hospital_waits` | waiting list and over-target counts by specialty |

## 9. Troubleshooting

If a screen says "hospital.facility not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:hospital-flow   # the Hospital flow board`.

- **UI:** pick `hospital-operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module hospital-operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module hospital-operations` answers with the reason instead of opening anything.
