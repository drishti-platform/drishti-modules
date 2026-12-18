# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The energy_markets module's specification and its content generator (tools/modgen.py of this repository). Field tables come from
docs/DATA_GUIDE.md; run ``python modules/energy_markets/tools/build_content.py`` after changing either."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
import modgen  # noqa: E402

FUELS = ["gas", "coal", "nuclear", "hydro", "wind", "solar", "oil", "biomass", "storage", "other"]
HOUR = (1, 25)
SRC = "public data: EIA, ENTSO-E, AESO and IESO through tools/refresh_*.py; the committed sample is synthetic (tools/generate_data.py)"


def series(mn, label, desc, grain, idf, key, idp, ex_id, ex_text, strip, promote, form, badge, see, enums=None, ranges=None, links=None, freq="daily",
           due="loaded daily after publication", name_field=None, examples=None, review=None):
    return {"mnemonic": mn, "label": label, "id_field": idf, "key": key, "id_pattern": idp, "name_field": name_field or idf, "description": desc, "grain": grain,
            "source": SRC, "dated_by": "business_date", "frequency": freq, "due": due, "example_id": ex_id, "example_text": ex_text, "strip": strip,
            "promote": promote, "form": form, "badge": badge, "see_also": see, "patterns": {idf: idp[0]}, "enums": enums or {}, "links": links or {},
            "ranges": ranges or {}, "examples": examples or {idf: ex_id}, "review": review or [], "retention": 400,
            "mode": "snapshot"}                   # one row a key a business day (a day replaced whole): the lake reads it as columns, which the engines that read it need


S = {
    "id": "energy_markets", "domain": "energy", "version": "0.1.0", "code": "ENRG", "category": "Energy",
    "title": "Energy markets", "word": "ENERGY", "menu": "energy", "icon": "lightning-charge",
    "about": "Power and gas prices, load, generation mix, storage and outages, as published by market operators and agencies",
    "home_about": "Prices by hub, load against the operator's forecast, generation mix, storage and outages: freshness by table and what needs you",
    "lens_title": "Drishti Energy", "lens_about": "Power and gas markets as the operators publish them: prices, load, mix, storage, outages. Nothing is forecast or priced here",
    "placeholder": "EHUB EHUB-ERCOT-HB-NORTH, PWR <id>, GSTO GST-Lower48-20261203  then <GO>", "stale_days": 2,
    "optional": {"geography": ">=0.1 <1", "market_data": ">=1.0 <2"}, "optional_kinds": {"geography": ["country", "admin1", "time-zone"], "market_data": ["commodity"]},
    "refresh_scripts": ["refresh_eia.py", "refresh_entsoe.py", "refresh_aeso.py", "refresh_ieso.py", "generate_data.py"],
    "sources": [("US Energy Information Administration (EIA) Open Data", "US government work, public domain; free API key in EIA_API_KEY (never committed)", False, "US demand, generation by fuel, prices, gas storage, Henry Hub"),
                ("ENTSO-E Transparency Platform", "free reuse with attribution under the platform's terms; free token in ENTSOE_TOKEN; to be confirmed in the public-data audit", True, "European load, generation, day-ahead prices, outages"),
                ("AESO (Alberta)", "the AESO's published terms of use; to be confirmed in the public-data audit", True, "pool price, load, generation"),
                ("IESO (Ontario)", "IESO open data licence; to be confirmed in the public-data audit", True, "price, demand, generation"),
                ("Synthetic generator (tools/generate_data.py)", "Proprietary (part of Drishti); fictitious figures, look-alike zone names", False, "every committed test file")],
    "licences": "The committed test data is synthetic: look-alike zone names with invented figures from a seeded generator, so tests need no key or network. "
                "Real data is fetched by the refresh scripts on a site that holds the keys. EIA is public domain; ENTSO-E, AESO and IESO terms are to be confirmed "
                "in the public-data audit, and real extracts from those three are internal-only until then.",
    "presets": [{"id": "price-by-hub-by-hour", "title": "Price by hub by hour", "word": "ENPRICE", "source": "bi.energy_power_price", "detail": "Average price by hub and hour ending",
                 "rows": ["HUB_ID"], "columns": ["HOUR_ENDING"], "values": ["Average price"]},
                {"id": "generation-by-fuel", "title": "Generation by fuel by area", "word": "ENMIX", "source": "bi.energy_generation_mix", "detail": "Generation by area and fuel",
                 "rows": ["AREA_ID", "FUEL"], "values": ["Generation (GWh)"]},
                {"id": "outages-by-fuel", "title": "Outages by fuel and type", "word": "ENOUT", "source": "bi.energy_outage", "detail": "Unavailable capacity by fuel and outage type",
                 "rows": ["FUEL", "OUTAGE_TYPE"], "values": ["Outages", "Outage MW"]}],
    "glossary": [("LMP", "Locational marginal price: the price of a megawatt-hour at one node or hub, which can differ by place because of congestion and losses.", ["locational marginal price"], "PWR"),
                 ("Hub", "A reference point or zone a market publishes prices for, for example a trading hub or a bidding zone.", ["zone"], "EHUB"),
                 ("Day-ahead", "A price or forecast fixed the day before delivery, as the operator publishes it.", ["DA"], None),
                 ("Real-time", "A price settled for the interval itself, as the operator publishes it.", ["RT"], None),
                 ("Hour ending", "The hour number 1 to 24 of a delivery day, named by the end of the hour; 25 on the day clocks go back.", ["HE"], None),
                 ("MW", "Megawatt: a rate of power. Load and generation are published in MW per interval.", [], None),
                 ("MWh", "Megawatt-hour: energy. A price is quoted per MWh.", [], None),
                 ("MMBtu", "One million British thermal units: the unit gas is priced in in North America.", [], None),
                 ("Bcf", "Billion cubic feet: the unit gas in storage is reported in.", [], "GSTO"),
                 ("Planned outage", "Capacity taken out of service on a schedule; a forced outage is an unplanned loss of capacity.", ["forced outage"], "OUTG")],
    "kinds": {
        "energy-hub": {
            "mnemonic": "EHUB", "mode": "snapshot", "label": "Energy hub", "id_field": "HUB_ID", "key": ["HUB_ID"], "id_pattern": ["^EHUB-"], "name_field": "NAME",
            "description": "A power hub, zone or balancing area, or a gas hub, with its market, area code, country, time zone and price unit.",
            "grain": "One row per hub per business date (a dated snapshot), keyed by HUB_ID.", "source": SRC, "dated_by": "business_date", "frequency": "static",
            "due": "quarterly refresh; a snapshot per refresh date", "example_id": "EHUB-ERCOT-HB-NORTH", "example_text": "ERCOT North Hub · market, time zone, price unit and position",
            "strip": [("Hub", "NAME", None), ("Kind", "KIND", None), ("Market", "MARKET", None), ("Area", "AREA_ID", None), ("Time zone", "TZ_NAME", None), ("Price unit", "PRICE_UNIT", None)],
            "promote": ["NAME", "KIND", "MARKET", "AREA_ID", "COUNTRY_ISO2", "TZ_NAME", "CURRENCY", "PRICE_UNIT"],
            "form": [("HUB_ID", "Hub id", "id", "Identity"), ("MARKET", "Market", "text", "Identity"), ("KIND", "Kind", "enum", "Identity"), ("AREA_ID", "Area", "text", "Identity")],
            "badge": "$.MARKET + ' · ' + $.PRICE_UNIT", "see_also": ["power-price", "power-load", "gas-price"], "patterns": {"HUB_ID": "^EHUB-"},
            "enums": {"KIND": ["power-hub", "power-zone", "gas-hub", "balancing-area", "storage-region"]}, "links": {}, "ranges": {"LAT": (-90, 90), "LON": (-180, 180)},
            "examples": {"HUB_ID": "EHUB-ERCOT-HB-NORTH", "NAME": "ERCOT North Hub (look-alike)", "PRICE_UNIT": "$/MWh"},
            "review": ["COUNTRY_ISO2, ADMIN1_ISO and TZ_NAME join to the geography module's kinds when it is installed; COMMODITY_REF joins to market_data's commodity"], "retention": 40},
        "power-price": series("PWR", "Power price", "An hourly power price at a hub, day-ahead or real-time, in the hub's price unit.",
                              "One row per hub, delivery date, hour ending and price type.", "PRICE_ID", ["HUB_ID", "DELIVERY_DATE", "HOUR_ENDING", "PRICE_TYPE"], ["^PWR-"],
                              "PWR-ERCOT-HB-NORTH-20261206-07-DA", "One hourly price at ERCOT North Hub",
                              [("Hub", "HUB_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Hour ending", "HOUR_ENDING", None), ("Type", "PRICE_TYPE", None), ("Price", "PRICE", "amount2")],
                              ["HUB_ID", "DELIVERY_DATE", "HOUR_ENDING", "PRICE_TYPE", "PRICE"],
                              [("PRICE_ID", "Price id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("DELIVERY_DATE", "Delivery date", "date", "Time"), ("PRICE", "Price", "number", "Price")],
                              "fmt($.PRICE, 'amount2') + ' ' + $.PRICE_TYPE", ["energy-hub", "power-load"],
                              enums={"PRICE_TYPE": ["DAY_AHEAD", "REAL_TIME", "SETTLEMENT"]}, ranges={"HOUR_ENDING": HOUR}, links={"HUB_ID": "energy-hub"},
                              due="hourly data loaded daily: day-ahead after publication, actuals the next morning", examples={"PRICE_ID": "PWR-ERCOT-HB-NORTH-20261206-07-DA", "PRICE": 38.42, "PRICE_TYPE": "DAY_AHEAD"},
                              review=["a negative PRICE is valid (no lower bound); finite numbers only"]),
        "power-load": series("PLOAD", "Power load", "Hourly demand in an operator area with the operator's own day-ahead forecast beside it.",
                             "One row per area, delivery date and hour ending.", "LOAD_ID", ["AREA_ID", "DELIVERY_DATE", "HOUR_ENDING"], ["^LOAD-"], "LOAD-ERCOT-20261206-07",
                             "One hour of ERCOT load and its forecast",
                             [("Area", "AREA_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Hour ending", "HOUR_ENDING", None), ("Load, MW", "LOAD_MW", "amount0"), ("Forecast, MW", "FORECAST_MW", "amount0")],
                             ["AREA_ID", "HUB_ID", "DELIVERY_DATE", "HOUR_ENDING", "LOAD_MW", "FORECAST_MW"],
                             [("LOAD_ID", "Load id", "id", "Identity"), ("AREA_ID", "Area", "text", "Identity"), ("DELIVERY_DATE", "Delivery date", "date", "Time"), ("LOAD_MW", "Load, MW", "number", "Load")],
                             "fmt($.LOAD_MW, 'amount0') + ' MW'", ["power-price", "generation-mix"], ranges={"HOUR_ENDING": HOUR, "LOAD_MW": (0, None)}, links={"HUB_ID": "energy-hub"},
                             examples={"LOAD_ID": "LOAD-ERCOT-20261206-07", "AREA_ID": "ERCOT"}),
        "generation-mix": series("PGEN", "Generation mix", "Hourly net generation of an area by normalised fuel, with the source's own fuel label kept.",
                                 "One row per area, delivery date, hour ending and fuel.", "GEN_ID", ["AREA_ID", "DELIVERY_DATE", "HOUR_ENDING", "FUEL"], ["^GEN-"], "GEN-DE-LU-20261206-07-wind",
                                 "One hour of wind generation in Germany and Luxembourg",
                                 [("Area", "AREA_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Hour ending", "HOUR_ENDING", None), ("Fuel", "FUEL", None), ("Generation, MW", "GENERATION_MW", "amount0")],
                                 ["AREA_ID", "DELIVERY_DATE", "HOUR_ENDING", "FUEL", "GENERATION_MW"],
                                 [("GEN_ID", "Generation id", "id", "Identity"), ("AREA_ID", "Area", "text", "Identity"), ("FUEL", "Fuel", "enum", "Identity"), ("GENERATION_MW", "Generation, MW", "number", "Generation")],
                                 "$.FUEL + ' ' + fmt($.GENERATION_MW, 'amount0') + ' MW'", ["power-load", "outage"], enums={"FUEL": FUELS}, ranges={"HOUR_ENDING": HOUR},
                                 examples={"GEN_ID": "GEN-DE-LU-20261206-07-wind", "FUEL": "wind"}, review=["storage discharge is positive and charge negative, so GENERATION_MW has no lower bound for storage"]),
        "gas-price": series("GASP", "Gas price", "A gas hub's daily price, spot or day-ahead.", "One row per gas hub and delivery date.", "GASP_ID", ["HUB_ID", "DELIVERY_DATE"],
                            ["^GAS-"], "GAS-EIA-HENRY-HUB-20261204", "Henry Hub spot on one business day",
                            [("Hub", "HUB_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Type", "PRICE_TYPE", None), ("Price", "PRICE", "amount2")],
                            ["HUB_ID", "DELIVERY_DATE", "PRICE_TYPE", "PRICE"],
                            [("GASP_ID", "Gas price id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("DELIVERY_DATE", "Delivery date", "date", "Time"), ("PRICE", "Price", "number", "Price")],
                            "fmt($.PRICE, 'amount2') + ' ' + $.PRICE_TYPE", ["energy-hub", "gas-storage"], enums={"PRICE_TYPE": ["SPOT", "DAY_AHEAD"]}, links={"HUB_ID": "energy-hub"},
                            due="loaded daily on business days", examples={"GASP_ID": "GAS-EIA-HENRY-HUB-20261204", "PRICE_TYPE": "SPOT"}),
        "gas-storage": series("GSTO", "Gas storage", "Weekly working gas in storage by region, with the agency's own five-year band as published.",
                              "One row per region and report date (week ending).", "GST_ID", ["REGION", "REPORT_DATE"], ["^GST-"], "GST-Lower48-20261203", "Lower 48 working gas against its five-year band",
                              [("Region", "REGION", None), ("Week ending", "REPORT_DATE", "date"), ("Working gas, Bcf", "WORKING_GAS_BCF", "amount0"), ("Net change, Bcf", "NET_CHANGE_BCF", "signed0")],
                              ["REGION", "REPORT_DATE", "WORKING_GAS_BCF", "NET_CHANGE_BCF", "FIVE_YEAR_AVG_BCF", "FIVE_YEAR_MIN_BCF", "FIVE_YEAR_MAX_BCF"],
                              [("GST_ID", "Storage id", "id", "Identity"), ("REGION", "Region", "text", "Identity"), ("REPORT_DATE", "Week ending", "date", "Time"), ("WORKING_GAS_BCF", "Working gas, Bcf", "number", "Storage")],
                              "fmt($.WORKING_GAS_BCF, 'amount0') + ' Bcf'", ["gas-price"], ranges={"WORKING_GAS_BCF": (0, None)}, freq="on change",
                              due="weekly, Thursday for the US", examples={"GST_ID": "GST-Lower48-20261203", "REGION": "Lower48"}, review=["the five-year band is the agency's own and is never recomputed here"]),
        "outage": series("OUTG", "Outage", "A plant or unit outage with its capacity, unavailable capacity, type and window; one row per version.",
                         "One row per outage version.", "OUTAGE_ID", ["OUTAGE_ID", "VERSION"], ["^OUT-"], "OUT-PJM-20261206-000", "One outage and its window",
                         [("Area", "AREA_ID", None), ("Unit", "UNIT_NAME", None), ("Fuel", "FUEL", None), ("Outage, MW", "OUTAGE_MW", "amount0"), ("Type", "OUTAGE_TYPE", None), ("State", "STATE", None)],
                         ["AREA_ID", "UNIT_NAME", "FUEL", "OUTAGE_MW", "OUTAGE_TYPE", "STATE"],
                         [("OUTAGE_ID", "Outage id", "id", "Identity"), ("AREA_ID", "Area", "text", "Identity"), ("FUEL", "Fuel", "enum", "Identity"), ("STATE", "State", "enum", "State")],
                         "$.OUTAGE_TYPE + ' ' + fmt($.OUTAGE_MW, 'amount0') + ' MW'", ["generation-mix"],
                         enums={"FUEL": FUELS, "OUTAGE_TYPE": ["PLANNED", "FORCED", "UNKNOWN"], "STATE": ["ACTIVE", "SCHEDULED", "ENDED", "CANCELLED"]}, ranges={"OUTAGE_MW": (0, None)},
                         name_field="UNIT_NAME", examples={"OUTAGE_ID": "OUT-PJM-20261206-000", "OUTAGE_TYPE": "FORCED"},
                         review=["OUTAGE_MW above CAPACITY_MW is a review point, not a rejection"]),
    },
    "bi": {"tables": [
        {"name": "energy_power_price", "title": "Energy: power prices", "description": "Hourly power prices by hub.", "kind": "power-price",
         "columns": [("HUB_ID", "string", None), ("DELIVERY_DATE", "date", None), ("HOUR_ENDING", "integer", None), ("PRICE_TYPE", "string", None), ("PRICE", "decimal", "price2")]},
        {"name": "energy_power_load", "title": "Energy: power load", "description": "Hourly load and the operator's forecast by area.", "kind": "power-load",
         "columns": [("AREA_ID", "string", None), ("DELIVERY_DATE", "date", None), ("HOUR_ENDING", "integer", None), ("LOAD_MW", "decimal", "amount0"), ("FORECAST_MW", "decimal", "amount0")]},
        {"name": "energy_generation_mix", "title": "Energy: generation mix", "description": "Hourly generation by area and fuel.", "kind": "generation-mix",
         "columns": [("AREA_ID", "string", None), ("DELIVERY_DATE", "date", None), ("HOUR_ENDING", "integer", None), ("FUEL", "string", None), ("GENERATION_MW", "decimal", "amount0")]},
        {"name": "energy_gas_storage", "title": "Energy: gas storage", "description": "Weekly working gas by region against the five-year band.", "kind": "gas-storage",
         "columns": [("REGION", "string", None), ("REPORT_DATE", "date", None), ("WORKING_GAS_BCF", "decimal", "amount0"), ("FIVE_YEAR_AVG_BCF", "decimal", "amount0")]},
        {"name": "energy_outage", "title": "Energy: outages", "description": "Outages by area, fuel and type.", "kind": "outage",
         "columns": [("AREA_ID", "string", None), ("FUEL", "string", None), ("OUTAGE_TYPE", "string", None), ("STATE", "string", None), ("OUTAGE_MW", "decimal", "amount0")]}],
        "models": [
            {"name": "power-market-day", "title": "Power market day", "description": "Price, load and mix by hub or area and hour, as the operators publish them.",
             "tables": [("prices", "energy_power_price", "fact"), ("loads", "energy_power_load", "fact"), ("mix", "energy_generation_mix", "fact")],
             "measures": [("Average price", "avg(prices.PRICE)", "price2", "The simple average of the published prices, in the hub's price unit."),
                          ("Price hours", "count(prices)", None, "How many hourly prices."),
                          ("Load (GWh)", "sum(loads.LOAD_MW) / 1000", "amount0", "Actual load, summed over the hours, in gigawatt-hours."),
                          ("Forecast (GWh)", "sum(loads.FORECAST_MW) / 1000", "amount0", "The operator's day-ahead forecast, in gigawatt-hours."),
                          ("Generation (GWh)", "sum(mix.GENERATION_MW) / 1000", "amount0", "Net generation, in gigawatt-hours.")]},
            {"name": "gas-storage-review", "title": "Gas storage review", "description": "Working gas in storage against the agency's five-year average.",
             "tables": [("storage", "energy_gas_storage", "fact")],
             "measures": [("Working gas (Bcf)", "sum(storage.WORKING_GAS_BCF)", "amount0", "Working gas in storage, Bcf."),
                          ("Five-year average (Bcf)", "sum(storage.FIVE_YEAR_AVG_BCF)", "amount0", "The agency's own five-year average, as published.")]},
            {"name": "outage-list", "title": "Outage list", "description": "Outages by area, fuel and type.",
             "tables": [("outages", "energy_outage", "fact")],
             "measures": [("Outages", "count(outages)", None, "How many outage rows."), ("Outage MW", "sum(outages.OUTAGE_MW)", "amount0", "Capacity unavailable, MW.")]}]},
}

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    print("energy_markets: content written")
