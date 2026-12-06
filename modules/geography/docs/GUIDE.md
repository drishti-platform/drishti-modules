<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography: guide

> **Planned design.** Nothing in this guide is built yet; commands and screens are the intended shape and will be corrected when the
> module is coded. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use
> `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

Same as the framework's guides: a Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.geo]
root = ${site.dir}/lakes/geo
```

## 2. Install

**In the UI (Shell or app):** Admin, Modules, "Available" tab, pick the catalogue release, select `geography`, Install. It is
installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file geography-0.1.0.dmod
python tools/drishti.py module list
```

An application that always needs it lists `geography` in its distribution file and lock file instead.

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, geography, Roles). Each entitled user then switches it on under their
module list; it has no menu of its own, so it appears as the Reference browser and as the region source of maps in other modules.

## 4. Configure through the app's `.ini`

```ini
[module.geography]
enabled         = true
lake            = lake.geo            # the named lake section above
postal-countries = US,CA,GB,DE,FR,AU  # which countries' postal areas to load (postal data is large)
city-min-population = 15000           # GeoNames cities above this population (cities15000 file)
boundary-detail = 50m                 # Natural Earth detail: 110m | 50m | 10m
```

Every key above is a planned setting and will be listed in the generated CONFIGURATION document.

## 5. Load the data

```
python tools/drishti.py module data geography build --lake lake.geo        # JSONL test data -> Delta
python tools/drishti.py module data geography refresh --source natural-earth
python tools/drishti.py module data geography verify                       # contracts: presence, types, patterns
```

`refresh` runs the module's per-source script (planned `refresh_natural_earth.py`, `refresh_geonames.py`, `refresh_tzdb.py`),
which writes JSONL into the test-data layout; `build` loads it into Delta. See the DATA_GUIDE.

## 6. Use it

**In the UI.** Open the Reference browser: filter countries by region, click a country to see its admin-1 regions and largest
cities on the map. In any other module's map (for example retail stores), the region colouring uses the key columns documented
in the DATA_GUIDE.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd GEOC --filter "REGION=Europe"
python tools/drishti.py cmd GEOA --filter "COUNTRY_ISO2=CA"
python tools/drishti.py cmd GEOT --filter "COUNTRY_ISO2=US,POPULATION>1000000"
```

**From Rachana (planned):** a join to a country by its ISO2 key:

```
join <your-kind> to geography.country on COUNTRY_ISO2
```

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Reference browser | grid and map of the five kinds, with as-of date picker |
| Map bindings (Admin, read only) | which kinds feed which Elements map level, with the resolved absolute paths |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Troubleshooting

If a screen says "geography.country not found for date ...", the lake is not bound or no snapshot exists on or before that date:
run `verify`, then check the binding map. The module never invents places; a missing region is reported as missing.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:geography-reference   # the Reference browser` (a Sutra, route or Home). To open it:

- **UI:** pick `geography` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module geography`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module geography` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
