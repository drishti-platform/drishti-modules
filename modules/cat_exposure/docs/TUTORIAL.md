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
python tools/drishti.py module add cat_exposure-<version>.dmod --reason "add cat_exposure"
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

**In the UI:** Admin, Lakes lists the loaded `cat_exposure` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.cat]
root = <lake folder>
```

`verify` prints the rows per kind (320 cat-location, 114 cat-peril-zone, 600 cat-location-zone, 114 cat-accumulation, 20 cat-model-loss, 6 cat-event). `build` writes Delta tables `cat.<kind>` partitioned by `business_date`.

## Step 3. Locations

**In the UI:** `CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.

The `cat-location` record page (example `CATLC CLC-00001`) shows: Policy id, Location name, Country iso2, Admin1 iso, Lat.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: cat-location
mnemonic: CATLC
key: [LOCATION_ID]
id-pattern: [^CLC-]
dated-by: business_date
fields:
  - {name: LOCATION_ID, type: id, presence: required}
  - {name: POLICY_ID, type: text, presence: required}
  - {name: LOCATION_NAME, type: text, presence: required}
  - {name: COUNTRY_ISO2, type: text, presence: required}
```

## Step 4. Zones and assignments

**In the UI:** `CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.

The `cat-peril-zone` record page (example `CATZN CZN-0001`) shows: Peril, Zone code, Zone name, Country iso2, Admin1 iso. The `cat-location-zone` record page (example `CATLZ CLZ-00001`) shows: Peril, Assigned by, Geocode quality.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: cat-peril-zone
mnemonic: CATZN
key: [ZONE_ID]
id-pattern: [^CZN-]
dated-by: business_date
fields:
  - {name: ZONE_ID, type: id, presence: required}
  - {name: PERIL, type: text, presence: required, enum: [FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE, HAIL]}
  - {name: ZONE_CODE, type: text, presence: required}
  - {name: ZONE_NAME, type: text, presence: required}
---
kind: cat-location-zone
mnemonic: CATLZ
key: [ASSIGNMENT_ID]
id-pattern: [^CLZ-]
dated-by: business_date
fields:
  - {name: ASSIGNMENT_ID, type: id, presence: required}
  - {name: LOCATION_ID, type: id, presence: required, link: cat-location}
  - {name: ZONE_ID, type: id, presence: required, link: cat-peril-zone}
  - {name: PERIL, type: text, presence: required, enum: [FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE, HAIL]}
```

## Step 5. Accumulation against capacity

**In the UI:** `CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.

The `cat-accumulation` record page (example `CATAC CAC-0001-20261123`) shows: As of date, Peril, Location count, Tiv usd, Capacity usd.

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

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: cat-accumulation
mnemonic: CATAC
key: [ACCUMULATION_ID]
id-pattern: [^CAC-]
dated-by: business_date
fields:
  - {name: ACCUMULATION_ID, type: id, presence: required}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: ZONE_ID, type: id, presence: required, link: cat-peril-zone}
  - {name: PERIL, type: text, presence: required, enum: [FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE, HAIL]}
```

## Step 6. Model losses and events

**In the UI:** `CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.

The `cat-model-loss` record page (example `CATML CML-00001`) shows: Portfolio, Peril, Model name, Return period years, Loss usd. The `cat-event` record page (example `CATEV CEV-0001`) shows: Name, Peril, Event date, Admin1 iso, Status.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: cat-model-loss
mnemonic: CATML
key: [MODEL_LOSS_ID]
id-pattern: [^CML-]
dated-by: business_date
fields:
  - {name: MODEL_LOSS_ID, type: id, presence: required}
  - {name: PORTFOLIO, type: text, presence: required}
  - {name: PERIL, type: text, presence: required, enum: [FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE, HAIL]}
  - {name: MODEL_NAME, type: text, presence: required}
---
kind: cat-event
mnemonic: CATEV
key: [EVENT_ID]
id-pattern: [^CEV-]
dated-by: business_date
fields:
  - {name: EVENT_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: PERIL, type: text, presence: required, enum: [FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE, HAIL]}
  - {name: EVENT_DATE, type: date, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `CATACP` (insured value by peril); `CATLCP` (insured value by region and occupancy); `CATMLP` (supplied model loss by peril and return period). The BI models are "Location schedule", "Zone accumulation", "Model loss review" (`tables/cat/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py cat_exposure tally <kind> --by <FIELD>`, as in the earlier steps.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/cat_exposure/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps.
