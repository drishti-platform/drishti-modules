<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# workforce: guide

> **Status.** The command words, the CLI group and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables.
> **Synthetic data only.** Do not load real employee data until the framework's tag masks are in place.

## 1. Prepare your environment

A Drishti install, a running server and a lake section:

```ini
[lake.workforce]
root = ${site.dir}/lakes/workforce
```

## 2. Install

**UI:** Admin, Modules, Available, `workforce`, Install. **CLI:**

```
python tools/drishti.py module add workforce-0.1.0.dmod --reason "add workforce"
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles narrowly (HR, and managers with a row rule on their unit). Headcount by unit is less sensitive than absence or movement: use
separate roles for the `absence` and `movement` kinds.

## 4. Configure through the app's `.ini`

```ini
[module.workforce]
enabled          = true
lake             = lake.workforce
level-names      = Division,Department,Team     # names of the tree levels
min-group-size   = 5          # smaller groups are shown as "fewer than 5" in absence and movement views (planned, with masks)
attrition-basis  = average    # leavers over the average of opening and closing headcount
```

## 5. Load the data

```
python tools/drishti.py workforce verify                                  # keys present and unique, business_date and source set, against the contracts
python tools/drishti.py workforce build --lake <name or folder>           # the module's test data -> Delta tables workforce.<kind>
python tools/drishti.py workforce build --lake <name or folder> --as-of 2026-12-01   # the date when a file name carries none
```

The test data is JSONL under `data/testdata/workforce/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, written by `tools/generate_data.py` (seeded; the same seed gives the same files).
`build` writes the Delta tables partitioned by `business_date`. Your own data goes in the same layout (one JSONL file per kind and date). The lake is the
one you name (declared in your `.ini`, or a folder); the module names no folder.

## 6. Use it

**UI.** Open the Workforce home: headcount and FTE by unit (drill down the tree), joiners and leavers by month, attrition, absence days per head,
pay-band mix. Pick the as-of month in the date picker.

**CLI:**

```
python tools/drishti.py cmd WFHC --filter "ORG_UNIT_ID=OU-ENG" --date 2026-11-30
python tools/drishti.py cmd WFMV --filter "MOVEMENT_TYPE=leave,YEAR=2026"
```

**Rachana (planned):** `join headcount to org-unit on ORG_UNIT_ID`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Workforce home (landing) | headcount, movement, absence, band mix |
| Organisation tree | the hierarchy with headcount at each node |
| Movement and absence | pivots with minimum-group-size protection |

## 8. Troubleshooting

An empty unit means no snapshot on or before the date: the message names the date and kind. Groups under the minimum size are suppressed
(planned). The module never ranks, scores or predicts individuals.

## COMMANDS

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `WFOU` | `org-unit` | Organisation unit: A unit of the organisation tree. |
| `WFHC` | `headcount` | Headcount: One person (pseudonymous) on one month end. |
| `WFMV` | `movement` | Movement: A join, leave, transfer or promotion. |
| `WFAB` | `absence` | Absence: A period of absence (coarse type only, no medical detail). |
| `WFPB` | `pay-band` | Pay band: A pay band limits table (policy, not a person pay). |
| `WRK` | pack | the pack overview |

Examples: `WFOU`, `WFHC where JOB_FAMILY = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py workforce kinds
python tools/drishti.py workforce lookup org-unit <id>
python tools/drishti.py workforce verify
python tools/drishti.py workforce build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join org-unit to workforce.headcount on ORG_UNIT_ID` where a link exists.
- Pivot: the BI model `workforce` (`bi/tables/workforce/`) gives sums and counts such as `Organisation unit · Units`, `Headcount · Headcount`, `Movement · Movements`, `Absence · Absence days`, `Pay band · Bands`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `workforce`). Its data is read through the framework's `GET /api/v1/search?q=WFOU` and `GET /api/v1/views/org-unit/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:workforce`. UI: module switcher. CLI: `module workforce`. If not installed, not entitled or not activated, the reason is given.
