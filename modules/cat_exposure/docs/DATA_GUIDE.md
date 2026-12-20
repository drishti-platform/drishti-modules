<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat_exposure: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/cat_exposure/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `cat`. **Lake tables:** `cat.cat-location`, `cat.cat-peril-zone`, `cat.cat-location-zone`, `cat.cat-accumulation`, `cat.cat-model-loss`, `cat.cat-event`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## cat-location (key LOCATION_ID; id `CLC-<...>`; dated snapshot)

An insured location with its coordinates, occupancy, construction and total insured value as the policy system supplied them. One row per insured location per business date, keyed by LOCATION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LOCATION_ID | id | R | Location id: CLC- and a number |
| POLICY_ID | text | R | The policy it belongs to (an id of the insurance module, supplied) |
| LOCATION_NAME | text | R | Location name (invented in the sample) |
| COUNTRY_ISO2 | code | R | Country (joins to geography.country) |
| ADMIN1_ISO | code | R | ISO 3166-2 region (joins to geography.admin1) |
| LAT | amount(degrees) | R | Latitude |
| LON | amount(degrees) | R | Longitude |
| OCCUPANCY | code | R | RESIDENTIAL, COMMERCIAL, INDUSTRIAL or AGRICULTURAL (one of `RESIDENTIAL`, `COMMERCIAL`, `INDUSTRIAL`, `AGRICULTURAL`) |
| CONSTRUCTION | code | R | WOOD_FRAME, MASONRY, CONCRETE, STEEL or MOBILE_HOME (one of `WOOD_FRAME`, `MASONRY`, `CONCRETE`, `STEEL`, `MOBILE_HOME`) |
| YEAR_BUILT | integer | R | Year of construction |
| STOREYS | integer | R | Number of storeys |
| TIV_USD | amount(USD) | R | Total insured value in US dollars as supplied |

## cat-peril-zone (key ZONE_ID; id `CZN-<...>`; dated snapshot)

A zone of one peril with the hazard class the hazard-data provider supplied and a reference to its boundary. One row per peril zone per business date, keyed by ZONE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ZONE_ID | id | R | Zone id: CZN- and a number |
| PERIL | code | R | FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE or HAIL (one of `FLOOD`, `EARTHQUAKE`, `WINDSTORM`, `WILDFIRE`, `HAIL`) |
| ZONE_CODE | text | R | The provider's zone code |
| ZONE_NAME | text | R | Zone name (invented in the sample) |
| COUNTRY_ISO2 | code | R | Country |
| ADMIN1_ISO | code | R | ISO 3166-2 region |
| HAZARD_CLASS | code | R | Hazard class 1 (low) to 5 (high) as the provider supplied it; never modelled here (one of `1`, `2`, `3`, `4`, `5`) |
| HAZARD_SOURCE | text | R | The hazard-data provider |
| BOUNDARY_REF | geometry-ref | R | A reference to the zone's boundary in the geography module (not inline geometry) |

## cat-location-zone (key ASSIGNMENT_ID; id `CLZ-<...>`; dated snapshot)

The assignment of a location to the zone of a peril, with who geocoded it and how precisely. One row per location zone per business date, keyed by ASSIGNMENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ASSIGNMENT_ID | id | R | Assignment id: CLZ- and a number |
| LOCATION_ID | id | R | The location (link to `cat-location`) |
| ZONE_ID | id | R | The zone it falls in (link to `cat-peril-zone`) |
| PERIL | code | R | The peril (one of `FLOOD`, `EARTHQUAKE`, `WINDSTORM`, `WILDFIRE`, `HAIL`) |
| ASSIGNED_BY | text | R | The geocoder or hazard tool that assigned it |
| GEOCODE_QUALITY | code | R | ROOFTOP, STREET, POSTAL or REGION (one of `ROOFTOP`, `STREET`, `POSTAL`, `REGION`) |

## cat-accumulation (key ACCUMULATION_ID; id `CAC-<...>`; business_date)

The sum of the supplied insured values in a zone against its capacity, as the accumulation system supplied it. One row per zone accumulation per business date, keyed by ACCUMULATION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ACCUMULATION_ID | id | R | Accumulation id: CAC-, the zone number and the date |
| AS_OF_DATE | date | R | The business date |
| ZONE_ID | id | R | The zone (link to `cat-peril-zone`) |
| PERIL | code | R | The peril (one of `FLOOD`, `EARTHQUAKE`, `WINDSTORM`, `WILDFIRE`, `HAIL`) |
| LOCATION_COUNT | integer | R | Locations in the zone |
| TIV_USD | amount(USD) | R | Sum of the supplied total insured values |
| CAPACITY_USD | amount(USD) | R | The capacity or appetite for the zone as set by underwriting |
| UTILISATION_PCT | amount | R | Accumulation over capacity in percent as supplied |

## cat-model-loss (key MODEL_LOSS_ID; id `CML-<...>`; business_date)

A loss at a return period as a catastrophe model produced it elsewhere and supplied it; shown, never modelled here. One row per model loss per business date, keyed by MODEL_LOSS_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| MODEL_LOSS_ID | id | R | Model loss id: CML- and a number |
| PORTFOLIO | text | R | The portfolio the run covered |
| PERIL | code | R | The peril (one of `FLOOD`, `EARTHQUAKE`, `WINDSTORM`, `WILDFIRE`, `HAIL`) |
| MODEL_NAME | text | R | The catastrophe model that produced it |
| RETURN_PERIOD_YEARS | integer | R | The return period in years |
| LOSS_USD | amount(USD) | R | The modelled loss in US dollars as supplied |
| RUN_DATE | date | R | Date of the model run |

## cat-event (key EVENT_ID; id `CEV-<...>`; business_date)

A named catastrophe event with its peril, date and region, for filtering locations and losses. One row per catastrophe event per business date, keyed by EVENT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EVENT_ID | id | R | Event id: CEV- and a number |
| NAME | text | R | Event name (invented in the sample) |
| PERIL | code | R | The peril (one of `FLOOD`, `EARTHQUAKE`, `WINDSTORM`, `WILDFIRE`, `HAIL`) |
| EVENT_DATE | date | R | Date of the event |
| ADMIN1_ISO | code | R | The main region affected |
| STATUS | code | R | ACTIVE or CLOSED (one of `ACTIVE`, `CLOSED`) |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: HAZARD_CLASS, the zone assignment, CAPACITY_USD, UTILISATION_PCT and every model loss are the providers', underwriting's and the model's own; the module never models a hazard or a loss, and the accumulation is a plain sum of supplied values.

## Joins to other modules

- `POLICY_ID` is an id of the `insurance` module (`INS-P-...`); `COUNTRY_ISO2` and `ADMIN1_ISO` join to `geography.country` and `geography.admin1`; `BOUNDARY_REF` names a `geography.boundary` row.
- A map board draws locations and zones from these keys (planned).

## Sources and refresh

No public source is built in. A site loads its location schedule from the policy system, the hazard provider's zone table and each geocoding's assignment, the accumulation system's sums and the catastrophe model's loss tables, one JSONL file per table and business date. Public hazard zones (for example from `climate_and_emissions`) may be added as zones later.

## Loading

The generator writes `<test-data folder>/cat/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/cat/<kind>/`. `python tools/drishti.py cat_exposure build --lake <folder>` loads the Delta tables `cat.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `cat_exposure_store` serves them. Tested with the demo connector off. Example line (`cat-location`, from the shipped data):

```json
{"LOCATION_ID":"CLC-00001","POLICY_ID":"INS-P-P9000023","LOCATION_NAME":"Kestrel Store (invented)","COUNTRY_ISO2":"US","ADMIN1_ISO":"US-FL","LAT":28.0358,"LON":-81.6881,"OCCUPANCY":"INDUSTRIAL","CONSTRUCTION":"MASONRY","YEAR_BUILT":1995,"STOREYS":8,"TIV_USD":10780000.0,"business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| cat-location | 320 | 2 (2026-11-23 to 2026-12-04) |
| cat-peril-zone | 114 | 2 (2026-11-23 to 2026-12-04) |
| cat-location-zone | 600 | 2 (2026-11-23 to 2026-12-04) |
| cat-accumulation | 114 | 2 (2026-11-23 to 2026-12-04) |
| cat-model-loss | 20 | 1 (2026-12-04 to 2026-12-04) |
| cat-event | 6 | 1 (2026-12-04 to 2026-12-04) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
