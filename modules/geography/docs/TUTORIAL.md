<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: data
minutes: 15
level: beginner
needs:
  modules: [geography]
  data: [country, admin1, city]
-->
# geography: tutorial

Hands on, about fifteen minutes: install the module, load its public reference data into a lake, open a country and a city, and join a
kind of your own to a country. Steps marked planned are not built. Locations are yours: replace `<lake folder>` and
`<home>` with your own folders.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `geography`, Install; then your module list, switch `geography` on.

**From the command line:**

```
python tools/drishti.py module add geography-0.1.2.dmod --reason "add geography"
python tools/drishti.py module list
```

You should see `geography 0.1.2` listed as installed.

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: geography
landing: "home:geography"
provides:
  kinds:
    geography: [country, admin1, city, postal-area, time-zone, boundary]
```

## Step 2. Check and load the data

**In the UI:** Admin, Lakes lists the loaded `geography` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py geography verify
python tools/drishti.py geography build --lake <lake folder>
```

Printed:

```
country: 245 rows checked
admin1: 293 rows checked
city: 3194 rows checked
postal-area: 4157 rows checked
time-zone: 418 rows checked
boundary: 468 rows checked
```

`verify` prints one line per kind (245 countries, 293 admin-1 regions, 3,194 cities, 4,157 postal areas, 418 time zones, 468 boundaries)
and returns 0 when every key is present and unique. `build` writes Delta tables `geography.<kind>`, partitioned by `business_date`. The
lake is declared in your `.ini`:

**YAML:** bind the lake in your `.ini`:

```ini
[lake.geo]
root = <lake folder>
```

## Step 3. Open a country

**In the UI:** type `GEOC CA` in the command box, then `<GO>`: the Canada page shows its codes (CA, CAN, 124), region, capital, currency, label
point and a link to its boundary.

**CLI (a running server):**

```
python tools/drishti.py geography lookup country GEO-C-CA
python tools/drishti.py cmd GEOC --filter "REGION=Europe"
```

The `country` record page (example `GEOC CA`) shows: Country, ISO2, ISO3, Region, Capital, Currency.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: country
mnemonic: GEOC
key: [COUNTRY_ISO2]
id-pattern: [^GEO-C-]
dated-by: business_date
fields:
  - {name: COUNTRY_ID, type: id, presence: required}
  - {name: COUNTRY_ISO2, type: text, presence: required}
  - {name: COUNTRY_ISO3, type: text, presence: required}
  - {name: ISO_NUMERIC, type: text, presence: required}
```

## Step 4. Walk to a city, a region and a time zone

**In the UI:** `GEOA US-NY` opens New York; `GEOT GEO-T-6167865` opens Toronto, whose `TIME_ZONE` links to `GEOZ America/Toronto`. Every link is an id of
another kind (`link:` in the contracts), so a click opens the next page.

The `admin1` record page (example `GEOA US-NY`) shows: Region, ISO 3166-2, Country, Type. The `city` record page (example `GEOT GEO-T-6167865`) shows: City, Country, Region, Population, Time zone.

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: admin1
mnemonic: GEOA
key: [ADMIN1_ISO]
id-pattern: [^GEO-A-]
dated-by: business_date
fields:
  - {name: ADMIN1_ID, type: id, presence: required}
  - {name: ADMIN1_ISO, type: text, presence: required}
  - {name: COUNTRY_ISO2, type: text, presence: required, link: country}
  - {name: NAME, type: text, presence: required}
---
kind: city
mnemonic: GEOT
key: [CITY_ID]
id-pattern: [^GEO-T-]
dated-by: business_date
fields:
  - {name: CITY_ID, type: id, presence: required}
  - {name: GEONAME_ID, type: integer, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: ASCII_NAME, type: text, presence: required}
```

**From the command line:**

```
python tools/drishti.py geography kinds
```

## Step 5. Pivot places

**In the UI:** Open the pivot preset `GEOPLACES` (rows: region and subregion; values: population in millions, number of countries) or the BI model
"Places by country" (`tables/geography/`). Population is shown as published by GeoNames, for map scaling only.

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py geography verify`, as in step 2.

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 6. Join your own kind to a country

**In the UI:** Any kind with a `COUNTRY_ISO2` column joins to the country by that key. In a Rachana view:

```
join <your-kind> to geography.country on COUNTRY_ISO2
```

and in a module's contract the column carries `link: country` so the platform knows the join. A value that is not in `country` is
reported, never dropped.

**From the command line:**

```
python tools/drishti.py geography kinds
```

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 7. Refresh from the public sources (build-time)

**In the UI:** From a checkout of this repository, with a download folder of your choice:

```
export DRISHTI_GEO_CACHE=<download folder>
python modules/geography/tools/refresh_natural_earth.py --out <test-data folder>
python modules/geography/tools/refresh_geonames.py --out <test-data folder> --min-population 15000 --postal CA,GB
python modules/geography/tools/refresh_tzdb.py --out <test-data folder>
```

Attribute GeoNames (geonames.org, Creative Commons Attribution 4.0) wherever you show its data.

**From the command line:**

```
python tools/drishti.py geography kinds
```

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## What to try next

The grid-plus-map Reference browser and the Elements map bindings are planned (0.2.0).
