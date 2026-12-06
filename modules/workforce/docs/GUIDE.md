<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# workforce: guide

> **Planned design.** Commands and screens are the intended shape. Locations come from your app's `.ini` or environment variables.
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
python tools/drishti.py module install --file workforce-0.1.0.dmod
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
python tools/drishti.py module data workforce build --lake lake.workforce     # synthetic JSONL -> Delta
python tools/drishti.py module data workforce verify
```

The first versions have a generator only; a loader for customer files arrives with the masks.

## 6. Use it

**UI.** Open the Workforce home: headcount and FTE by unit (drill down the tree), joiners and leavers by month, attrition, absence days per head,
pay-band mix. Pick the as-of month in the date picker.

**CLI (planned):**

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

## Landing page (planned; framework support comes in i9f)

`landing: home:workforce-overview`. UI: module switcher. CLI: `module workforce`. If not installed, not entitled or not activated, the reason is given.
