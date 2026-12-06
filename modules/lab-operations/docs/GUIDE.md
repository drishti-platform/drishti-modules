<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# lab-operations: guide

> **Planned design.** Commands and screens are the intended shape and will be corrected when the module is coded. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.lab]
root = ${site.dir}/lakes/lab
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `lab-operations`, Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file lab-operations-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, lab-operations, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.lab-operations]
enabled   = true
lake      = lake.lab        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python tools/drishti.py module data lab-operations generate --seed 1 --days 30     # synthetic JSONL (seeded, deterministic)
python tools/drishti.py module data lab-operations build --lake lake.lab          # JSONL test data -> Delta
python tools/drishti.py module data lab-operations verify                         # contracts: presence, types, patterns, links
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Switch to the `Lab` lens and open the home (the landing page). Pivot any kind, open the BI model, and use the live tables where listed.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd LBIN --filter "business_date=2026-12-01"        # instrument
python tools/drishti.py cmd LBAS --filter "business_date=2026-12-01"        # assay
python tools/drishti.py cmd LBSM --filter "business_date=2026-12-01"        # sample
```

**From Rachana (planned):**

```
lab.instrument | group by NAME | count
```

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Lab operations home | the landing page: key figures, a map or chart per theme |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Troubleshooting

If a screen says "lab.instrument not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:lab-throughput   # the Lab throughput board`.

- **UI:** pick `lab-operations` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module lab-operations`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module lab-operations` answers with the reason instead of opening anything.
