<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# geography: tutorial

Hands on, about fifteen minutes: install the module, load its public reference data into a lake, open a country and a city, and join a
kind of your own to a country. Built in 0.1.0; steps marked planned are not built. Locations are yours: replace `<lake folder>` and
`<home>` with your own folders.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `geography`, Install; then your module list, switch `geography` on.

**CLI:**

```
python tools/drishti.py module install --file geography-0.1.0.dmod
python tools/drishti.py module list
```

You should see `geography 0.1.0` listed as installed.

## Step 2. Check and load the data

```
python tools/drishti.py geography verify
python tools/drishti.py geography build --lake geo --lake-root <lake folder>
```

`verify` prints one line per kind (245 countries, 293 admin-1 regions, 3,194 cities, 4,157 postal areas, 418 time zones, 468 boundaries)
and returns 0 when every key is present and unique. `build` writes Delta tables `geography.<kind>`, partitioned by `business_date`. The
lake is declared in your `.ini`:

```ini
[lake.geo]
root = <lake folder>
```

## Step 3. Open a country

**UI:** type `GEOC CA` in the command box, then `<GO>`: the Canada page shows its codes (CA, CAN, 124), region, capital, currency, label
point and a link to its boundary.

**CLI (a running server):**

```
python tools/drishti.py geography lookup country GEO-C-CA
python tools/drishti.py cmd GEOC --filter "REGION=Europe"
```

## Step 4. Walk to a city, a region and a time zone

`GEOA US-NY` opens New York; `GEOT GEO-T-6167865` opens Toronto, whose `TIME_ZONE` links to `GEOZ America/Toronto`. Every link is an id of
another kind (`link:` in the contracts), so a click opens the next page.

## Step 5. Pivot places

Open the pivot preset `GEOPLACES` (rows: region and subregion; values: population in millions, number of countries) or the BI model
"Places by country" (`bi/tables/geography/`). Population is shown as published by GeoNames, for map scaling only.

## Step 6. Join your own kind to a country

Any kind with a `COUNTRY_ISO2` column joins to the country by that key. In a Rachana view:

```
join <your-kind> to geography.country on COUNTRY_ISO2
```

and in a module's contract the column carries `link: country` so the platform knows the join. A value that is not in `country` is
reported, never dropped.

## Step 7. Refresh from the public sources (build-time)

From a checkout of this repository, with a download folder of your choice:

```
export DRISHTI_GEO_CACHE=<download folder>
python modules/geography/tools/refresh_natural_earth.py --out <test-data folder>
python modules/geography/tools/refresh_geonames.py --out <test-data folder> --min-population 15000 --postal CA,GB
python modules/geography/tools/refresh_tzdb.py --out <test-data folder>
```

Attribute GeoNames (geonames.org, Creative Commons Attribution 4.0) wherever you show its data.

## What to try next

The grid-plus-map Reference browser and the Elements map bindings are planned (0.2.0).
