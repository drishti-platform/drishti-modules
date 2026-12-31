# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The cat_exposure module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/cat_exposure/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

PERIL = gen.PERILS
K_ = {
    "cat-location": K("CATLC", "Insured location", "An insured location with its coordinates, occupancy, construction and total insured value as the policy system supplied them.", "LOCATION_ID", "CLC", """
LOCATION_ID id R Location id: CLC- and a number
POLICY_ID text R The policy it belongs to (an id of the insurance module, supplied)
LOCATION_NAME text R Location name (invented in the sample)
COUNTRY_ISO2 code R Country (joins to geography.country)
ADMIN1_ISO code R ISO 3166-2 region (joins to geography.admin1)
LAT amount(degrees) R Latitude
LON amount(degrees) R Longitude
OCCUPANCY code R RESIDENTIAL, COMMERCIAL, INDUSTRIAL or AGRICULTURAL
CONSTRUCTION code R WOOD_FRAME, MASONRY, CONCRETE, STEEL or MOBILE_HOME
YEAR_BUILT integer R Year of construction
STOREYS integer R Number of storeys
TIV_USD amount(USD) R Total insured value in US dollars as supplied
""", dated="dated snapshot", enums={"OCCUPANCY": gen.OCC, "CONSTRUCTION": gen.CONS}, ranges={"LAT": (-90, 90), "LON": (-180, 180), "TIV_USD": (0, None), "YEAR_BUILT": (1500, 2100)}, name="LOCATION_NAME",
                    see=["cat-location-zone", "cat-accumulation"], bi=["COUNTRY_ISO2", "ADMIN1_ISO", "OCCUPANCY", "CONSTRUCTION", "TIV_USD"], retention=40),
    "cat-peril-zone": K("CATZN", "Peril zone", "A zone of one peril with the hazard class the hazard-data provider supplied and a reference to its boundary.", "ZONE_ID", "CZN", """
ZONE_ID id R Zone id: CZN- and a number
PERIL code R FLOOD, EARTHQUAKE, WINDSTORM, WILDFIRE or HAIL
ZONE_CODE text R The provider's zone code
ZONE_NAME text R Zone name (invented in the sample)
COUNTRY_ISO2 code R Country
ADMIN1_ISO code R ISO 3166-2 region
HAZARD_CLASS code R Hazard class 1 (low) to 5 (high) as the provider supplied it; never modelled here
HAZARD_SOURCE text R The hazard-data provider
BOUNDARY_REF geometry-ref R A reference to the zone's boundary in the geography module (not inline geometry)
""", dated="dated snapshot", enums={"PERIL": PERIL, "HAZARD_CLASS": ["1", "2", "3", "4", "5"]}, name="ZONE_NAME", see=["cat-location-zone", "cat-accumulation"], bi=["PERIL", "HAZARD_CLASS", "ADMIN1_ISO", "HAZARD_SOURCE"], retention=40, rows_open=True),
    "cat-location-zone": K("CATLZ", "Location zone", "The assignment of a location to the zone of a peril, with who geocoded it and how precisely.", "ASSIGNMENT_ID", "CLZ", """
ASSIGNMENT_ID id R Assignment id: CLZ- and a number
LOCATION_ID id R The location
ZONE_ID id R The zone it falls in
PERIL code R The peril
ASSIGNED_BY text R The geocoder or hazard tool that assigned it
GEOCODE_QUALITY code R ROOFTOP, STREET, POSTAL or REGION
""", dated="dated snapshot", links={"LOCATION_ID": "cat-location", "ZONE_ID": "cat-peril-zone"}, enums={"PERIL": PERIL, "GEOCODE_QUALITY": ["ROOFTOP", "STREET", "POSTAL", "REGION"]}, name="PERIL",
                         see=["cat-location", "cat-peril-zone"], bi=["PERIL", "GEOCODE_QUALITY"], retention=40),
    "cat-accumulation": K("CATAC", "Zone accumulation", "The sum of the supplied insured values in a zone against its capacity, as the accumulation system supplied it.", "ACCUMULATION_ID", "CAC", """
ACCUMULATION_ID id R Accumulation id: CAC-, the zone number and the date
AS_OF_DATE date R The business date
ZONE_ID id R The zone
PERIL code R The peril
LOCATION_COUNT integer R Locations in the zone
TIV_USD amount(USD) R Sum of the supplied total insured values
CAPACITY_USD amount(USD) R The capacity or appetite for the zone as set by underwriting
UTILISATION_PCT amount R Accumulation over capacity in percent as supplied
""", links={"ZONE_ID": "cat-peril-zone"}, enums={"PERIL": PERIL}, ranges={"UTILISATION_PCT": (0, None), "TIV_USD": (0, None)}, name="PERIL", see=["cat-peril-zone", "cat-location"],
                          bi=["PERIL", "ZONE_ID", "AS_OF_DATE", "LOCATION_COUNT", "TIV_USD", "CAPACITY_USD", "UTILISATION_PCT"]),
    "cat-model-loss": K("CATML", "Model loss", "A loss at a return period as a catastrophe model produced it elsewhere and supplied it; shown, never modelled here.", "MODEL_LOSS_ID", "CML", """
MODEL_LOSS_ID id R Model loss id: CML- and a number
PORTFOLIO text R The portfolio the run covered
PERIL code R The peril
MODEL_NAME text R The catastrophe model that produced it
RETURN_PERIOD_YEARS integer R The return period in years
LOSS_USD amount(USD) R The modelled loss in US dollars as supplied
RUN_DATE date R Date of the model run
""", enums={"PERIL": PERIL}, ranges={"RETURN_PERIOD_YEARS": (1, None), "LOSS_USD": (0, None)}, name="MODEL_NAME", see=["cat-accumulation"], bi=["PERIL", "MODEL_NAME", "RETURN_PERIOD_YEARS", "LOSS_USD"]),
    "cat-event": K("CATEV", "Catastrophe event", "A named catastrophe event with its peril, date and region, for filtering locations and losses.", "EVENT_ID", "CEV", """
EVENT_ID id R Event id: CEV- and a number
NAME text R Event name (invented in the sample)
PERIL code R The peril
EVENT_DATE date R Date of the event
ADMIN1_ISO code R The main region affected
STATUS code R ACTIVE or CLOSED
""", enums={"PERIL": PERIL, "STATUS": ["ACTIVE", "CLOSED"]}, see=["cat-location", "cat-peril-zone"], bi=["PERIL", "STATUS", "ADMIN1_ISO"], rows_open=True),
}

S = {
    "version": "0.1.2", "changes": [("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them.'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "cat_exposure", "domain": "cat", "code": "CAT", "title": "Catastrophe exposure", "menu": "cat", "icon": "geo-alt",     "about": "Insured locations by peril zone on maps, accumulation against capacity, and model losses shown as supplied",
    "intro": "Insured locations placed in the peril zones a hazard-data provider supplies, the accumulation of insured values by zone against capacity, the events, and the losses a catastrophe model produced elsewhere. "
             "**The module does not model catastrophes.** Hazard classes, zone assignments and model losses are as the providers and the model supplied them; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models, an add-on of `insurance` and `geography`. Locations carry coordinates and country and region codes that join to geography; zones carry a reference to a geography boundary; "
            "the accumulation is a plain sum of supplied insured values by zone, shown beside capacity. Map boards are planned (Elements maps); until they are built the kinds and BI work as tables and pivots. "
            "`cat_utilisation` and `cat_tiv_share` (calc) are plain arithmetic.",
    "conf_extra": ", with the `insurance` and `geography` packages beside it",
    "requires": {"insurance": ">=0.1 <1", "geography": ">=0.1 <1"}, "requires_kinds": {},
    "optional": {"climate_and_emissions": ">=0.1 <1"}, "optional_kinds": {},
    "lens_title": "Drishti Cat exposure", "lens_about": "Insured locations, peril zones, accumulation and supplied model losses. Nothing is modelled here",
    "home_about": "Accumulation against capacity by peril, zones near capacity, model losses as supplied: freshness by table and what needs you",
    "placeholder": "CATLC <location id>, CATZN <zone id>, CATAC <accumulation id>  then <GO>",
    "dep_required": "`insurance` (policies and exposures a location belongs to) and `geography` (countries, regions and the boundaries zones refer to).",
    "dep_optional": "`climate_and_emissions` (hazard zones from public climate data can be added as zones); without it nothing is lost.",
    "customer_source": "The policy and exposure system, the hazard-data provider's zones and the catastrophe model's result files (exports as JSONL)",
    "sources_text": "No public source is built in. A site loads its location schedule from the policy system, the hazard provider's zone table and each geocoding's assignment, the accumulation system's sums and the catastrophe model's loss tables, one JSONL file per table and business date. "
                    "Public hazard zones (for example from `climate_and_emissions`) may be added as zones later.",
    "joins": "- `POLICY_ID` is an id of the `insurance` module (`INS-P-...`); `COUNTRY_ISO2` and `ADMIN1_ISO` join to `geography.country` and `geography.admin1`; `BOUNDARY_REF` names a `geography.boundary` row.\n- A map board draws locations and zones from these keys (planned).",
    "as_supplied": "HAZARD_CLASS, the zone assignment, CAPACITY_USD, UTILISATION_PCT and every model loss are the providers', underwriting's and the model's own; the module never models a hazard or a loss, and the accumulation is a plain sum of supplied values.",
    "safety": ["**Hazard classes and model losses are as supplied.** The module does not model hazards or losses.", "**The accumulation is a plain sum** of supplied insured values by zone.", "**Synthetic data only** is committed."],
    "roles": [("cat-viewer", list(K_), {}), ("cat-underwriter", list(K_), {})],
    "use_text": "**From location to zone.** `CATLC <id>` shows a location with its coordinates and insured value; `CATLZ <id>` the zone it was assigned to for a peril and how precisely it was geocoded; `CATZN <id>` the zone with its hazard class and boundary reference; "
                "`CATAC <id>` the zone's accumulation against capacity; `CATML <id>` a model loss as supplied; `CATEV <id>` an event.",
    "tutorial_goal": "place a location in its peril zones and read the zone's accumulation against capacity.",
    "scenarios": [
        ("Locations", "`CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.", "python tools/drishti.py cat_exposure tally cat-location --by COUNTRY_ISO2 --sum TIV_USD"),
        ("Zones and assignments", "`CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.", "python tools/drishti.py cat_exposure tally cat-peril-zone --by PERIL\npython tools/drishti.py cat_exposure tally cat-location-zone --by GEOCODE_QUALITY"),
        ("Accumulation against capacity", "`CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.", "python tools/drishti.py cat_exposure tally cat-accumulation --by PERIL --sum TIV_USD"),
        ("Model losses and events", "`CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.", "python tools/drishti.py cat_exposure tally cat-model-loss --by PERIL --sum LOSS_USD"),
    ],
    "next_text": "Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps.",
    "tally": ("cat-location", "COUNTRY_ISO2", "TIV_USD"),
    "rachana_text": "locations join to geography and insurance: `join cat-location to geography.admin1 on ADMIN1_ISO`; `join cat-location to insurance.policy on POLICY_ID`.",
    "genui": [("cat_location_view", "a location with its zone assignments", ["cat-location", "cat-location-zone", "cat-peril-zone"]), ("cat_accumulation", "accumulation against capacity by zone", ["cat-accumulation", "cat-peril-zone"]),
              ("cat_model_losses", "model losses as supplied", ["cat-model-loss", "cat-event"])],
    "presets": [{"id": "tiv-by-peril", "title": "Accumulation by peril", "word": "CATACP", "source": "bi.cat_cat_accumulation", "detail": "Insured value by peril", "rows": ["PERIL"], "values": ["Insured value (USD)"]},
                {"id": "locations-by-region", "title": "Locations by region and occupancy", "word": "CATLCP", "source": "bi.cat_cat_location", "detail": "Insured value by region and occupancy", "rows": ["ADMIN1_ISO"], "columns": ["OCCUPANCY"], "values": ["Insured value (USD)"]},
                {"id": "losses-by-return-period", "title": "Model loss by peril and return period", "word": "CATMLP", "source": "bi.cat_cat_model_loss", "detail": "Supplied model loss by peril and return period", "rows": ["PERIL"], "columns": ["RETURN_PERIOD_YEARS"], "values": ["Model loss (USD)"]}],
    "models": [
        {"name": "location-schedule", "title": "Location schedule", "description": "Locations by country, region, occupancy and construction with insured values.", "tables": [("loc", "cat_cat_location", "fact")],
         "measures": [("Locations", "count(loc)", None, "How many locations."), ("Insured value (USD)", "sum(loc.TIV_USD)", "amount0", "Sum of the supplied total insured values.")]},
        {"name": "zone-accumulation", "title": "Zone accumulation", "description": "Accumulation against capacity by peril and zone.", "tables": [("acc", "cat_cat_accumulation", "fact"), ("zone", "cat_cat_peril_zone", "fact")],
         "measures": [("Insured value (USD)", "sum(acc.TIV_USD)", "amount0", "Sum of the supplied accumulation."), ("Capacity (USD)", "sum(acc.CAPACITY_USD)", "amount0", "Sum of the capacities."), ("Average utilisation (%)", "avg(acc.UTILISATION_PCT)", None, "Simple average of the supplied utilisation."), ("Zones", "count(zone)", None, "How many zones.")]},
        {"name": "model-loss-review", "title": "Model loss review", "description": "Supplied model losses by peril and return period.", "tables": [("ml", "cat_cat_model_loss", "fact")],
         "measures": [("Model loss (USD)", "sum(ml.LOSS_USD)", "amount0", "Sum of the supplied model losses."), ("Runs", "count(ml)", None, "How many loss rows.")]}],
    "glossary": [("Peril", "A cause of catastrophe loss: flood, earthquake, windstorm, wildfire, hail.", [], None), ("Accumulation", "The sum of insured values exposed to one peril in one zone.", [], "CATAC"), ("TIV", "Total insured value of a location, as supplied.", ["total insured value"], "CATLC"),
                 ("Hazard class", "A provider's rating of how exposed a zone is, as supplied.", [], "CATZN"), ("Return period", "The average years between losses of at least a given size, as a model reports it.", [], "CATML"), ("Geocoding", "Turning an address into coordinates and a zone.", [], "CATLZ"), ("Capacity", "The accumulation underwriting is willing to hold in a zone.", ["appetite"], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `cat_exposure`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add cat_exposure-<version>.dmod --reason "add cat_exposure"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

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
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `cat_exposure` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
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
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.cat]
root = <lake folder>
```

`verify` prints the rows per kind (320 cat-location, 114 cat-peril-zone, 600 cat-location-zone, 114 cat-accumulation, 20 cat-model-loss, 6 cat-event). `build` writes Delta tables `cat.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Locations',
     "parts": [
         ('ui', """`CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.

The `cat-location` record page (example `CATLC CLC-00001`) shows: Policy id, Location name, Country iso2, Admin1 iso, Lat."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Zones and assignments',
     "parts": [
         ('ui', """`CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.

The `cat-peril-zone` record page (example `CATZN CZN-0001`) shows: Peril, Zone code, Zone name, Country iso2, Admin1 iso. The `cat-location-zone` record page (example `CATLZ CLZ-00001`) shows: Peril, Assigned by, Geocode quality."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Accumulation against capacity',
     "parts": [
         ('ui', """`CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.

The `cat-accumulation` record page (example `CATAC CAC-0001-20261123`) shows: As of date, Peril, Location count, Tiv usd, Capacity usd."""),
         ('cli', """```
python tools/drishti.py cat_exposure tally cat-accumulation --by PERIL --sum TIV_USD
```

Printed:

```
FLOOD                             36   2,197,100,000.00
WINDSTORM                         24   1,296,800,000.00
EARTHQUAKE                        18   1,610,600,000.00
WILDFIRE                          18   1,537,680,000.00
HAIL                              18   1,205,860,000.00
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Model losses and events',
     "parts": [
         ('ui', """`CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.

The `cat-model-loss` record page (example `CATML CML-00001`) shows: Portfolio, Peril, Model name, Return period years, Loss usd. The `cat-event` record page (example `CATEV CEV-0001`) shows: Name, Peril, Event date, Admin1 iso, Status."""),
         ('cli', """```
python tools/drishti.py cat_exposure tally cat-model-loss --by PERIL --sum LOSS_USD
```

Printed:

```
FLOOD                              4     622,427,880.69
EARTHQUAKE                         4   1,102,219,031.33
WINDSTORM                          4     146,622,426.74
WILDFIRE                           4     300,671,683.40
HAIL                               4     510,449,807.40
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `CATACP` (insured value by peril); `CATLCP` (insured value by region and occupancy); `CATMLP` (supplied model loss by peril and return period). The BI models are "Location schedule", "Zone accumulation", "Model loss review" (`tables/cat/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py cat_exposure tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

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
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/cat_exposure/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
