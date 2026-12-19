<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat_exposure: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and place a location in its peril zones and read the zone's accumulation against capacity. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `cat_exposure`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add cat_exposure-0.1.0.dmod --reason "add cat_exposure"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: cat_exposure
landing: "home:cat_exposure"
requires:
  insurance: ">=0.1 <1"
  geography: ">=0.1 <1"
  optional:
    climate_and_emissions: ">=0.1 <1"
provides:
  kinds:
    cat_exposure: [cat-location, cat-peril-zone, cat-location-zone, cat-accumulation, cat-model-loss, cat-event]
```

## Step 2. Check and load the sample

```
python tools/drishti.py cat_exposure verify
python tools/drishti.py cat_exposure build --lake <lake folder>
```

Printed:

```
cat-location: 320 rows checked
cat-peril-zone: 114 rows checked
cat-location-zone: 600 rows checked
cat-accumulation: 114 rows checked
cat-model-loss: 20 rows checked
cat-event: 6 rows checked
```

```ini
[lake.cat]
root = <lake folder>
```

`verify` prints the rows per kind (320 cat-location, 114 cat-peril-zone, 600 cat-location-zone, 114 cat-accumulation, 20 cat-model-loss, 6 cat-event). `build` writes Delta tables `cat.<kind>` partitioned by `business_date`.

## Step 3. Locations

`CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.

**From the command line:**

```
python tools/drishti.py cat_exposure tally cat-location --by COUNTRY_ISO2 --sum TIV_USD
```

Printed:

```
US                               122   1,734,780,000.00
CA                                64     913,760,000.00
JP                                40     366,500,000.00
DE                                38     610,560,000.00
GB                                32     289,740,000.00
AU                                24     185,940,000.00
```

## Step 4. Zones and assignments

`CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.

**From the command line:**

```
python tools/drishti.py cat_exposure tally cat-peril-zone --by PERIL
python tools/drishti.py cat_exposure tally cat-location-zone --by GEOCODE_QUALITY
```

Printed:

```
$ python tools/drishti.py cat_exposure tally cat-peril-zone --by PERIL
FLOOD                             36
WINDSTORM                         24
EARTHQUAKE                        18
WILDFIRE                          18
HAIL                              18

$ python tools/drishti.py cat_exposure tally cat-location-zone --by GEOCODE_QUALITY
ROOFTOP                          250
POSTAL                           150
STREET                           148
REGION                            52
```

## Step 5. Accumulation against capacity

`CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.

**From the command line:**

```
python tools/drishti.py cat_exposure tally cat-accumulation --by PERIL --sum TIV_USD
```

Printed:

```
FLOOD                             36   2,197,100,000.00
WINDSTORM                         24   1,296,800,000.00
EARTHQUAKE                        18   1,610,600,000.00
WILDFIRE                          18   1,537,680,000.00
HAIL                              18   1,205,860,000.00
```

## Step 6. Model losses and events

`CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.

**From the command line:**

```
python tools/drishti.py cat_exposure tally cat-model-loss --by PERIL --sum LOSS_USD
```

Printed:

```
FLOOD                              4     622,427,880.69
EARTHQUAKE                         4   1,102,219,031.33
WINDSTORM                          4     146,622,426.74
WILDFIRE                           4     300,671,683.40
HAIL                               4     510,449,807.40
```

## Step 7. Pivot and BI

Open a pivot preset: `CATACP` (insured value by peril); `CATLCP` (insured value by region and occupancy); `CATMLP` (supplied model loss by peril and return period). The BI models are "Location schedule", "Zone accumulation", "Model loss review" (`tables/cat/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  tiv-by-peril:
    title: Accumulation by peril
    word: CATACP
    source: bi.cat_cat_accumulation
    views:
    - id: tiv-by-peril-default
      rows: [PERIL]
      columns: []
      values:
      - {measure: Insured value (USD), as: Insured value (USD)}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/cat_exposure/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps.
