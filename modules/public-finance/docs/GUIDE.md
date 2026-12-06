<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# public-finance: guide

> **Planned design.** Commands and screens are the intended shape. Locations come from your app's `.ini` or environment variables.

## 1. Prepare your environment

A Drishti install, a running server, a lake section, and (for refresh) network access to the public portals:

```ini
[lake.pubfin]
root = ${site.dir}/lakes/pubfin
```

## 2. Install

**UI:** Admin, Modules, Available, `public-finance`, Install. **CLI:**

```
python tools/drishti.py module install --file public-finance-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, public-finance, Roles); users activate it. All data is public, so a broad role is fine.

## 4. Configure through the app's `.ini`

```ini
[module.public-finance]
enabled       = true
lake          = lake.pubfin
sources       = usaspending,fiscal-data,open-canada,ted   # which refresh sources are enabled
award-min-amount = 100000        # awards below this (in the award currency) are not loaded
award-years   = 2023-2026
```

## 5. Load the data

```
python tools/drishti.py module data public-finance build --lake lake.pubfin           # test JSONL -> Delta
python tools/drishti.py module data public-finance refresh --source fiscal-data      # one source at a time
python tools/drishti.py module data public-finance verify
```

Each source has its own script; a refresh writes JSONL for the day, `build` loads it. A source that is off or unreachable simply adds no rows: the module starts without it.

## 6. Use it

**UI.** Open the Public finance home: pick a jurisdiction and fiscal year; see the budget by function, the spending trend, debt by instrument and
the awards on the map (by admin-1). Click an agency or an awardee for its records.

**CLI (planned):**

```
python tools/drishti.py cmd PFAW --filter "JURISDICTION_ID=US-FED,AWARD_YEAR=2025,AMOUNT>10000000"
python tools/drishti.py cmd PFDB --filter "JURISDICTION_ID=US-FED" --date 2026-12-01
```

**Rachana (planned):** `join award to geography.admin1 on ADMIN1_ISO`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Public finance home (landing) | budget, spending, debt, awards map |
| Award explorer | pivot of awards by agency, awardee, class, place and year |
| Debt monitor | outstanding debt by instrument over time |

## 8. Troubleshooting

"No budget lines for jurisdiction X, year Y" means none were loaded: the message names the source that would supply them. Amounts in different
currencies are never added together silently; the grid groups by currency unless a supplied rate kind is bound (this module has none).

## Landing page (planned; framework support comes in i9f)

`landing: home:public-finance-overview`. UI: module switcher. CLI: `module public-finance`. If not installed, not entitled or not activated, the reason is given.
