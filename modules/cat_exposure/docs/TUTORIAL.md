<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat_exposure: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and place a location in its peril zones and read the zone's accumulation against capacity. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `cat_exposure`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add cat_exposure-0.1.0.dmod --reason "add cat_exposure"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py cat_exposure verify
python tools/drishti.py cat_exposure build --lake <lake folder>
```

```ini
[lake.cat]
root = <lake folder>
```

`verify` prints the rows per kind (320 cat-location, 114 cat-peril-zone, 600 cat-location-zone, 114 cat-accumulation, 20 cat-model-loss, 6 cat-event). `build` writes Delta tables `cat.<kind>` partitioned by `business_date`.

## Step 3. Locations

`CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.

**CLI:**

```
python tools/drishti.py cat_exposure tally cat-location --by COUNTRY_ISO2 --sum TIV_USD
```

## Step 4. Zones and assignments

`CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.

**CLI:**

```
python tools/drishti.py cat_exposure tally cat-peril-zone --by PERIL
python tools/drishti.py cat_exposure tally cat-location-zone --by GEOCODE_QUALITY
```

## Step 5. Accumulation against capacity

`CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.

**CLI:**

```
python tools/drishti.py cat_exposure tally cat-accumulation --by PERIL --sum TIV_USD
```

## Step 6. Model losses and events

`CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.

**CLI:**

```
python tools/drishti.py cat_exposure tally cat-model-loss --by PERIL --sum LOSS_USD
```

## Step 7. Pivot and BI

Open a pivot preset: `CATACP` (insured value by peril); `CATLCP` (insured value by region and occupancy); `CATMLP` (supplied model loss by peril and return period). The BI models are "Location schedule", "Zone accumulation", "Model loss review" (`bi/tables/cat/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/cat_exposure/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps.
