# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The cat-exposure module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/cat-exposure/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_cat_exposure_sample as gen  # noqa: E402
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
""", dated="dated snapshot", enums={"PERIL": PERIL, "HAZARD_CLASS": ["1", "2", "3", "4", "5"]}, name="ZONE_NAME", see=["cat-location-zone", "cat-accumulation"], bi=["PERIL", "HAZARD_CLASS", "ADMIN1_ISO", "HAZARD_SOURCE"], retention=40),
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
""", enums={"PERIL": PERIL, "STATUS": ["ACTIVE", "CLOSED"]}, see=["cat-location", "cat-peril-zone"], bi=["PERIL", "STATUS", "ADMIN1_ISO"]),
}

S = {
    "id": "cat-exposure", "domain": "cat", "code": "CAT", "title": "Catastrophe exposure", "menu": "cat", "icon": "geo-alt", "home": "cat",
    "about": "Insured locations by peril zone on maps, accumulation against capacity, and model losses shown as supplied",
    "intro": "Insured locations placed in the peril zones a hazard-data provider supplies, the accumulation of insured values by zone against capacity, the events, and the losses a catastrophe model produced elsewhere. "
             "**The module does not model catastrophes.** Hazard classes, zone assignments and model losses are as the providers and the model supplied them; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models, an add-on of `insurance` and `geography`. Locations carry coordinates and country and region codes that join to geography; zones carry a reference to a geography boundary; "
            "the accumulation is a plain sum of supplied insured values by zone, shown beside capacity. Map boards are planned (Elements maps); until they are built the kinds and BI work as tables and pivots. "
            "`cat_utilisation` and `cat_tiv_share` (calc) are plain arithmetic.",
    "conf_extra": ", with the `insurance` and `geography` packages beside it",
    "requires": {"insurance": ">=0.1 <1", "geography": ">=0.1 <1"}, "requires_kinds": {},
    "optional": {"climate-and-emissions": ">=0.1 <1"}, "optional_kinds": {},
    "lens_title": "Drishti Cat exposure", "lens_about": "Insured locations, peril zones, accumulation and supplied model losses. Nothing is modelled here",
    "home_about": "Accumulation against capacity by peril, zones near capacity, model losses as supplied: freshness by table and what needs you",
    "placeholder": "CATLC <location id>, CATZN <zone id>, CATAC <accumulation id>  then <GO>",
    "dep_required": "`insurance` (policies and exposures a location belongs to) and `geography` (countries, regions and the boundaries zones refer to).",
    "dep_optional": "`climate-and-emissions` (hazard zones from public climate data can be added as zones); without it nothing is lost.",
    "customer_source": "The policy and exposure system, the hazard-data provider's zones and the catastrophe model's result files (exports as JSONL)",
    "sources_text": "No public source is built in. A site loads its location schedule from the policy system, the hazard provider's zone table and each geocoding's assignment, the accumulation system's sums and the catastrophe model's loss tables, one JSONL file per table and business date. "
                    "Public hazard zones (for example from `climate-and-emissions`) may be added as zones later.",
    "joins": "- `POLICY_ID` is an id of the `insurance` module (`INS-P-...`); `COUNTRY_ISO2` and `ADMIN1_ISO` join to `geography.country` and `geography.admin1`; `BOUNDARY_REF` names a `geography.boundary` row.\n- A map board draws locations and zones from these keys (planned).",
    "as_supplied": "HAZARD_CLASS, the zone assignment, CAPACITY_USD, UTILISATION_PCT and every model loss are the providers', underwriting's and the model's own; the module never models a hazard or a loss, and the accumulation is a plain sum of supplied values.",
    "safety": ["**Hazard classes and model losses are as supplied.** The module does not model hazards or losses.", "**The accumulation is a plain sum** of supplied insured values by zone.", "**Synthetic data only** is committed."],
    "roles": [("cat-viewer", list(K_), {}), ("cat-underwriter", list(K_), {})],
    "use_text": "**From location to zone.** `CATLC <id>` shows a location with its coordinates and insured value; `CATLZ <id>` the zone it was assigned to for a peril and how precisely it was geocoded; `CATZN <id>` the zone with its hazard class and boundary reference; "
                "`CATAC <id>` the zone's accumulation against capacity; `CATML <id>` a model loss as supplied; `CATEV <id>` an event.",
    "tutorial_goal": "place a location in its peril zones and read the zone's accumulation against capacity.",
    "scenarios": [
        ("Locations", "`CATLC CLC-00001` shows an insured location: where it is, what it is and its insured value as supplied.", "python tools/drishti.py cat-exposure tally cat-location --by COUNTRY_ISO2 --sum TIV_USD"),
        ("Zones and assignments", "`CATZN <id>` shows a zone with its hazard class as supplied. `CATLZ <id>` shows which zone a location was assigned to for a peril and the geocode quality.", "python tools/drishti.py cat-exposure tally cat-peril-zone --by PERIL\npython tools/drishti.py cat-exposure tally cat-location-zone --by GEOCODE_QUALITY"),
        ("Accumulation against capacity", "`CATAC <id>` shows the sum of insured values in a zone, its capacity and the utilisation as supplied. Zones near capacity are what the Home counts.", "python tools/drishti.py cat-exposure tally cat-accumulation --by PERIL --sum TIV_USD"),
        ("Model losses and events", "`CATML <id>` shows a loss at a return period as the catastrophe model supplied it; `CATEV <id>` an event.", "python tools/drishti.py cat-exposure tally cat-model-loss --by PERIL --sum LOSS_USD"),
    ],
    "next_text": "Install `insurance` and `geography` and open the policy of a location and the boundary of a zone; bind your hazard provider's zones. Map boards arrive with the Elements maps.",
    "tally": ("cat-location", "COUNTRY_ISO2", "TIV_USD"),
    "rachana_text": "locations join to geography and insurance: `join cat-location to geography.admin1 on ADMIN1_ISO`; `join cat-location to insurance.policy on POLICY_ID`.",
    "genui": [("cat_location_view", "a location with its zone assignments", ["cat-location", "cat-location-zone", "cat-peril-zone"]), ("cat_accumulation", "accumulation against capacity by zone", ["cat-accumulation", "cat-peril-zone"]),
              ("cat_model_losses", "model losses as supplied", ["cat-model-loss", "cat-event"])],
    "calc": [("cat_utilisation", "cat_utilisation(accumulation, capacity)", "accumulation over capacity, in percent", "cat_utilisation(TIV_USD, CAPACITY_USD)"), ("cat_tiv_share", "cat_tiv_share(zone_tiv, total_tiv)", "a zone's share of the total insured value, in percent", "cat_tiv_share(TIV_USD, TOTAL_TIV_USD)"),
             ("cat_headroom", "cat_headroom(capacity, accumulation)", "capacity minus accumulation", "cat_headroom(CAPACITY_USD, TIV_USD)")],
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

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
