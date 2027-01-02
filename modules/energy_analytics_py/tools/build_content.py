# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The energy_analytics_py module's specification and its content generator (tools/modgen.py of this repository). Field tables come from
docs/DATA_GUIDE.md; keys, ids and promoted columns come from the Python package (one source). Run
``python modules/energy_analytics_py/tools/build_content.py`` after changing either; hand-written files (the Python package, the CLI group,
the docs, module.yaml) are not touched except cli/ and data/needs.yaml, which this script writes in the module's own shape."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(MODULE / "python"))
import modgen  # noqa: E402
from energy_analytics.registry import ANALYTICS, IDS, PROMOTE, WORDS  # noqa: E402

SRC = "computed by the energy_analytics_py engines from the energy_markets tables; statistics on supplied data, nothing priced or forecast"
FUELS = ["gas", "coal", "nuclear", "hydro", "wind", "solar", "oil", "biomass", "storage", "other"]
PT = {"PRICE_TYPE": ["DAY_AHEAD", "REAL_TIME", "SETTLEMENT"]}


def kind(label, desc, grain, idp, ex_id, ex_text, strip, form, badge, see, enums=None, ranges=None, links=None, due="daily, after the energy_markets load of the business day",
         name_field=None, examples=None, review=None):
    return {"label": label, "description": desc, "grain": grain, "id_pattern": [idp], "example_id": ex_id, "example_text": ex_text, "strip": strip, "form": form,
            "badge": badge, "see_also": see, "enums": enums or {}, "ranges": ranges or {}, "links": links or {}, "due": due, "name_field": name_field,
            "examples": examples or {}, "review": review or [], "source": SRC, "dated_by": "business_date", "frequency": "daily", "retention": 400}


K = {
    "price-profile": kind("Price profile", "Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold.",
                          "One row per hub, delivery date and price type.", "^PPF-", "PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD", "ERCOT North Hub on 4 December: average, peak, off-peak",
                          [("Hub", "HUB_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Type", "PRICE_TYPE", None), ("Average", "AVG_PRICE", "amount2"), ("Peak", "PEAK_PRICE", "amount2"),
                           ("Off-peak", "OFFPEAK_PRICE", "amount2")],
                          [("PROFILE_ID", "Profile id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("DELIVERY_DATE", "Delivery date", "date", "Time"), ("AVG_PRICE", "Average price", "number", "Price")],
                          "fmt($.AVG_PRICE, 'amount2') + ' avg ' + $.PRICE_TYPE", ["price-volatility", "price-duration"], enums=PT, links={"HUB_ID": "energy-hub"},
                          ranges={"HOURS": (23, 25), "HOURS_ABOVE": (0, 25)}, name_field="HUB_ID", examples={"PROFILE_ID": "PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD", "PRICE_TYPE": "DAY_AHEAD"},
                          review=["PEAK_PRICE uses hours ending 7 to 22 on Monday to Friday and no holiday calendar"]),
    "price-volatility": kind("Price volatility", "Per hub, the annualised volatility of the daily log changes of the daily average price over a rolling window.",
                             "One row per hub and price type for the day the run is for.", "^PVL-", "PVL-ERCOT-HB-NORTH-20261204-DAY_AHEAD", "ERCOT North Hub: 30-day annualised volatility",
                             [("Hub", "HUB_ID", None), ("Type", "PRICE_TYPE", None), ("Window days", "WINDOW_DAYS", None), ("Observations", "OBSERVATIONS", None), ("Volatility", "VOLATILITY", "amount2")],
                             [("VOL_ID", "Volatility id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("PRICE_TYPE", "Price type", "enum", "Identity"), ("VOLATILITY", "Volatility", "number", "Volatility")],
                             "fmt($.VOLATILITY, 'amount2') + ' annualised'", ["price-profile", "hub-correlation"], enums=PT, links={"HUB_ID": "energy-hub"},
                             ranges={"OBSERVATIONS": (5, None), "VOLATILITY": (0, None)}, name_field="HUB_ID", examples={"VOL_ID": "PVL-ERCOT-HB-NORTH-20261204-DAY_AHEAD"}),
    "hub-correlation": kind("Hub correlation", "The pairwise correlation of the hubs' daily average prices over a window, as long-form matrix rows.",
                            "One row per ordered pair of hubs and price type for the day the run is for.", "^HCR-", "HCR-ERCOT-HB-NORTH-PJM-WEST-20261204", "Correlation of ERCOT North Hub with PJM West",
                            [("Hub A", "HUB_A", None), ("Hub B", "HUB_B", None), ("Type", "PRICE_TYPE", None), ("Observations", "OBSERVATIONS", None), ("Correlation", "CORRELATION", "amount2")],
                            [("CORR_ID", "Correlation id", "id", "Identity"), ("HUB_A", "Hub A", "id", "Identity"), ("HUB_B", "Hub B", "id", "Identity"), ("CORRELATION", "Correlation", "number", "Correlation")],
                            "fmt($.CORRELATION, 'amount2') + ' (' + $.OBSERVATIONS + ' days)'", ["price-volatility", "price-profile"], enums=PT, links={"HUB_A": "energy-hub", "HUB_B": "energy-hub"},
                            ranges={"CORRELATION": (-1, 1), "OBSERVATIONS": (5, None)}, name_field="CORR_ID", examples={"CORR_ID": "HCR-ERCOT-HB-NORTH-PJM-WEST-20261204"}),
    "price-duration": kind("Price duration", "A price duration curve per hub and month to date: the price at percentiles 0 to 100 in steps of 5.",
                           "One row per hub, month, price type and percentile.", "^PDC-", "PDC-ERCOT-HB-NORTH-202612-050", "ERCOT North Hub, December to date: the median price",
                           [("Hub", "HUB_ID", None), ("Month", "MONTH", None), ("Percentile", "PERCENTILE", None), ("Exceeded %", "EXCEEDED_PCT", "amount0"), ("Price", "PRICE", "amount2")],
                           [("DUR_ID", "Duration id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("MONTH", "Month", "text", "Time"), ("PRICE", "Price", "number", "Price")],
                           "'P' + $.PERCENTILE + ' ' + fmt($.PRICE, 'amount2')", ["price-profile", "load-price-fit"], enums=PT, links={"HUB_ID": "energy-hub"},
                           ranges={"PERCENTILE": (0, 100), "EXCEEDED_PCT": (0, 100)}, name_field="HUB_ID", examples={"DUR_ID": "PDC-ERCOT-HB-NORTH-202612-050", "MONTH": "2026-12"}),
    "mix-share": kind("Mix share", "Per operator area and day, each fuel's share of the generation and the area's low-carbon share.",
                      "One row per area, delivery date and fuel.", "^MXS-", "MXS-ERCOT-20261204-wind", "ERCOT on 4 December: the share of wind",
                      [("Area", "AREA_ID", None), ("Date", "DELIVERY_DATE", "date"), ("Fuel", "FUEL", None), ("Share %", "SHARE_PCT", "amount2"), ("Low-carbon %", "AREA_LOW_CARBON_SHARE_PCT", "amount2")],
                      [("MIX_ID", "Mix id", "id", "Identity"), ("AREA_ID", "Area", "text", "Identity"), ("FUEL", "Fuel", "enum", "Identity"), ("SHARE_PCT", "Share %", "number", "Share")],
                      "$.FUEL + ' ' + fmt($.SHARE_PCT, 'amount2') + '%'", ["load-price-fit", "price-profile"], enums={"FUEL": FUELS}, ranges={"HOURS": (1, 25)},
                      name_field="AREA_ID", examples={"MIX_ID": "MXS-ERCOT-20261204-wind", "FUEL": "wind"}),
    "load-price-fit": kind("Load price fit", "Per hub and month to date, the straight-line fit of the hourly price on the hourly load of the hub's area.",
                           "One row per hub, month and price type.", "^LPF-", "LPF-ERCOT-HB-NORTH-202612-DAY_AHEAD", "ERCOT North Hub, December to date: price per MW of load",
                           [("Hub", "HUB_ID", None), ("Month", "MONTH", None), ("Observations", "OBSERVATIONS", None), ("Slope", "SLOPE", "amount2"), ("R squared", "R_SQUARED", "amount2")],
                           [("FIT_ID", "Fit id", "id", "Identity"), ("HUB_ID", "Hub", "id", "Identity"), ("MONTH", "Month", "text", "Time"), ("R_SQUARED", "R squared", "number", "Fit")],
                           "'r2 ' + fmt($.R_SQUARED, 'amount2')", ["price-duration", "mix-share"], enums=PT, links={"HUB_ID": "energy-hub"},
                           ranges={"R_SQUARED": (0, 1), "OBSERVATIONS": (24, None)}, name_field="HUB_ID", examples={"FIT_ID": "LPF-ERCOT-HB-NORTH-202612-DAY_AHEAD"},
                           review=["a fit describes how price and load moved together; it is not a cause or a forecast"]),
    "storage-band": kind("Storage band", "The latest weekly gas storage of a region against the min/max/average of earlier years for the same week, with the agency's band beside it.",
                         "One row per region and report date.", "^SBD-", "SBD-Lower48-20261203", "Lower 48 working gas against its band",
                         [("Region", "REGION", None), ("Week ending", "REPORT_DATE", "date"), ("Working gas, Bcf", "WORKING_GAS_BCF", "amount0"), ("Band years", "BAND_YEARS", None), ("Position", "POSITION", None)],
                         [("BAND_ID", "Band id", "id", "Identity"), ("REGION", "Region", "text", "Identity"), ("REPORT_DATE", "Week ending", "date", "Time"), ("POSITION", "Position", "enum", "Position")],
                         "fmt($.WORKING_GAS_BCF, 'amount0') + ' Bcf ' + $.POSITION", ["price-profile"],
                         enums={"POSITION": ["ABOVE", "WITHIN", "BELOW", "NO_BAND"], "AGENCY_POSITION": ["ABOVE", "WITHIN", "BELOW", "NO_BAND"]}, ranges={"BAND_YEARS": (0, 5)},
                         due="weekly data, run daily", name_field="REGION", examples={"BAND_ID": "SBD-Lower48-20261203", "REGION": "Lower48"},
                         review=["the agency's five-year band is copied as published and never recomputed; the module's own band needs earlier years in the lake"]),
}
for kd, v in K.items():
    m = ANALYTICS[kd]
    v.update({"mnemonic": WORDS[kd], "id_field": IDS[kd], "key": m.KEY, "promote": PROMOTE[kd], "patterns": {IDS[kd]: v["id_pattern"][0]}})
    v["examples"].setdefault(IDS[kd], v["example_id"])

#: its command line is its own (it runs the module's Python package, it loads no data): modgen.py cli leaves it as it is
CLI_OWN = True

S = {
    "id": "energy_analytics_py", "domain": "energy_analytics_py", "version": "0.3.1", "kernel": ">=1.1 <2.0", "code": "ENAN", "category": "Energy",
    "title": "Energy analytics", "menu": "energy_analytics_py", "icon": "graph-up",
    "about": "Statistics on the energy_markets tables: price profile, volatility, hub correlation, price duration, mix share, load-price fit, storage band; a module written entirely in Python",
        "home_about": "The statistics computed from the energy_markets tables: freshness by table, loads and what needs you",
    "lens_title": "Drishti Energy analytics", "lens_about": "Statistics on supplied power and gas data, each with its method and inputs on the row. Nothing is forecast or priced here",
    "placeholder": "PPROF <id>, PVOL <id>, SBAND SBD-Lower48-20261203  then <GO>", "stale_days": 2,
    "requires": {"energy_markets": ">=0.1 <1"},
    "refresh_scripts": ["generate_data.py"],
    "sources": [("energy_markets module", "Proprietary (part of Drishti); the inputs are whatever the site loaded into energy_markets", False, "every figure"),
                ("Synthetic sample (tools/generate_data.py)", "Proprietary (part of Drishti); computed from the energy_markets synthetic sample", False, "every committed test file")],
    "licences": "The committed test data is computed from the synthetic energy_markets sample, so its figures describe invented prices. On a site with real data the "
                "statistics inherit the terms of the inputs: real ENTSO-E, AESO and IESO extracts stay internal-only until their terms are confirmed.",
    "presets": [{"id": "mix-by-area-fuel", "title": "Mix share by area and fuel", "word": "EAMIX", "source": "bi.energy_mix_share", "detail": "Fuel share of the area's generation",
                 "rows": ["AREA_ID", "FUEL"], "values": ["Fuel share %"]},
                {"id": "hub-correlation-matrix", "title": "Hub correlation matrix", "word": "EACORR", "source": "bi.energy_hub_correlation", "detail": "Correlation of daily prices, hub against hub",
                 "rows": ["HUB_A"], "columns": ["HUB_B"], "values": ["Correlation"]}],
    "glossary": [("Volatility", "Here: the sample standard deviation of daily log price changes times the square root of the days in a year.", ["realised volatility"], "PVOL"),
                 ("Log change", "The natural log of today's value over yesterday's; for small moves close to the percentage change.", [], None),
                 ("Price duration curve", "The prices of a period sorted from high to low, shown against the share of hours each level is reached or exceeded.", ["duration curve"], "PDUR"),
                 ("Peak and off-peak", "On-peak here: hours ending 7 to 22 Monday to Friday; off-peak: all other hours. No holiday calendar.", [], "PPROF"),
                 ("Correlation", "Pearson coefficient between two series, from -1 to 1. High correlation of price levels does not mean one drives the other.", [], "HCORR"),
                 ("Low-carbon share", "The share of generation from nuclear, hydro, wind and solar in an area's day.", [], "MIXSH"),
                 ("R squared", "The share of the variation of one series a straight-line fit on another accounts for, 0 to 1.", ["r2"], "LPFIT"),
                 ("Storage band", "The minimum, maximum and average of working gas for the same week of earlier years.", [], "SBAND")],
    "kinds": K,
    "bi": {"tables": [
        {"name": "energy_price_profile", "title": "Energy analytics: price profile", "description": "Daily price profile by hub.", "kind": "price-profile",
         "rows": "open", "columns": [("HUB_ID", "string", None), ("DELIVERY_DATE", "date", None), ("PRICE_TYPE", "string", None), ("AVG_PRICE", "decimal", "price2"), ("PEAK_PRICE", "decimal", "price2"),
                     ("OFFPEAK_PRICE", "decimal", "price2"), ("HOURS_ABOVE", "integer", None)]},
        {"name": "energy_price_volatility", "title": "Energy analytics: price volatility", "description": "Rolling volatility by hub.", "kind": "price-volatility",
         "rows": "open", "columns": [("HUB_ID", "string", None), ("PRICE_TYPE", "string", None), ("OBSERVATIONS", "integer", None), ("VOLATILITY", "decimal", "price2")]},
        {"name": "energy_hub_correlation", "title": "Energy analytics: hub correlation", "description": "Pairwise correlation of daily prices.", "kind": "hub-correlation",
         "rows": "open", "columns": [("HUB_A", "string", None), ("HUB_B", "string", None), ("PRICE_TYPE", "string", None), ("OBSERVATIONS", "integer", None), ("CORRELATION", "decimal", "price2")]},
        {"name": "energy_price_duration", "title": "Energy analytics: price duration", "description": "Price duration curve by hub and month.", "kind": "price-duration",
         "rows": "open", "columns": [("HUB_ID", "string", None), ("MONTH", "string", None), ("PERCENTILE", "integer", None), ("EXCEEDED_PCT", "decimal", "amount0"), ("PRICE", "decimal", "price2")]},
        {"name": "energy_mix_share", "title": "Energy analytics: mix share", "description": "Generation share by area, day and fuel.", "kind": "mix-share",
         "rows": "open", "columns": [("AREA_ID", "string", None), ("DELIVERY_DATE", "date", None), ("FUEL", "string", None), ("SHARE_PCT", "decimal", "price2"), ("AREA_LOW_CARBON_SHARE_PCT", "decimal", "price2")]},
        {"name": "energy_load_price_fit", "title": "Energy analytics: load price fit", "description": "Load against price by hub and month.", "kind": "load-price-fit",
         "rows": "open", "columns": [("HUB_ID", "string", None), ("MONTH", "string", None), ("SLOPE", "decimal", "price2"), ("R_SQUARED", "decimal", "price2"), ("OBSERVATIONS", "integer", None)]},
        {"name": "energy_storage_band", "title": "Energy analytics: storage band", "description": "Gas storage against its band by region.", "kind": "storage-band",
         "rows": "open", "columns": [("REGION", "string", None), ("REPORT_DATE", "date", None), ("WORKING_GAS_BCF", "decimal", "amount0"), ("BAND_AVG_BCF", "decimal", "amount0"), ("VS_BAND_AVG_BCF", "decimal", "amount0"),
                     ("POSITION", "string", None)]}],
        "models": [
            {"name": "price-statistics", "title": "Price statistics", "description": "Daily price profile and rolling volatility by hub.",
             "tables": [("profile", "energy_price_profile", "fact"), ("vol", "energy_price_volatility", "fact")],
             "measures": [("Average price", "avg(profile.AVG_PRICE)", "price2", "The mean of the daily average prices, in the hub's price unit."),
                          ("Peak price", "avg(profile.PEAK_PRICE)", "price2", "The mean of the weekday on-peak averages."),
                          ("Hours above threshold", "sum(profile.HOURS_ABOVE)", None, "Hours with a price above the profile's threshold."),
                          ("Volatility", "avg(vol.VOLATILITY)", "price2", "The annualised volatility of daily log changes, as a ratio.")]},
            {"name": "hub-correlation-matrix", "title": "Hub correlation matrix", "description": "Correlation of daily prices, hub against hub.",
             "tables": [("corr", "energy_hub_correlation", "fact")],
             "measures": [("Correlation", "avg(corr.CORRELATION)", "price2", "Pearson coefficient of the daily average prices, -1 to 1."),
                          ("Common days", "avg(corr.OBSERVATIONS)", None, "Days both hubs have a price.")]},
            {"name": "mix-and-fit", "title": "Mix and fit", "description": "Generation share, duration curve and load-price fit.",
             "tables": [("mix", "energy_mix_share", "fact"), ("dur", "energy_price_duration", "fact"), ("fit", "energy_load_price_fit", "fact")],
             "measures": [("Fuel share %", "avg(mix.SHARE_PCT)", "price2", "A fuel's share of the area's generation."),
                          ("Low-carbon share %", "avg(mix.AREA_LOW_CARBON_SHARE_PCT)", "price2", "The area's low-carbon share of the day."),
                          ("Duration price", "avg(dur.PRICE)", "price2", "The price at the chosen percentile of the month."),
                          ("Slope", "avg(fit.SLOPE)", "price2", "Price change per MW of load."),
                          ("R squared", "avg(fit.R_SQUARED)", "price2", "How much of the price variation the load fit accounts for.")]},
            {"name": "storage-position", "title": "Storage position", "description": "Working gas against the same week of earlier years.",
             "tables": [("storage", "energy_storage_band", "fact")],
             "measures": [("Working gas (Bcf)", "sum(storage.WORKING_GAS_BCF)", "amount0", "Working gas in storage, Bcf."),
                          ("Band average (Bcf)", "sum(storage.BAND_AVG_BCF)", "amount0", "The average of earlier years for the same week."),
                          ("Versus band average (Bcf)", "sum(storage.VS_BAND_AVG_BCF)", "amount0", "Working gas minus the band average.")]}]},
}

ENGINES = ("engines:                                           # no Java: each engine is a class of python/energy_analytics; its descriptor is engines/descriptors/<id>.engine.yaml, its settings engines/<id>.yaml\n  python:\n"
           + "".join(f'    - {{id: energy-analytics-{k}, entry: "energy_analytics.engines:{c}"}}\n' for k, c in [('price-profile', 'PriceProfile'), ('price-volatility', 'PriceVolatility'), ('hub-correlation', 'HubCorrelation'), ('price-duration', 'PriceDuration'), ('mix-share', 'MixShare'), ('load-price-fit', 'LoadPriceFit'), ('storage-band', 'StorageBand')]))
MODULE_EXTRA = 'python:\n  version: "3.11"                                  # the least Python on the node\n  path: [python]\n  host-requires:                                   # the node\'s own Python must have these (never installed by Drishti; the PY refusal prints the command)\n    numpy: ">=2.0"\n    pandas: ">=2.2"\n    polars: ">=2.1"\n    scipy: ">=1.13"\n' + ENGINES + 'feeds:\n  refresh:                                         # the old sidecar\'s `30 6 * * *`: the kernel recomputes the seven kinds at this time\n    schedule: {at: "06:30", days: daily}\n    kinds: all\n'

NEEDS = ["energy-hub", "power-price", "power-load", "generation-mix", "gas-storage"]

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    cli_file = MODULE / "cli" / "energy_analytics_py_cli.py"
    cli_text = cli_file.read_text(encoding="utf-8")        # hand-written: modgen's generic group would replace it
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    # data/needs.yaml: the inputs (kinds of energy_markets) and nothing else: this module's own kinds are outputs
    modgen.put(MODULE / "data" / "needs.yaml", "# What the module reads: kinds and contract ranges of the energy_markets module, never where they live (the site binds them).\n"
               + modgen.dump({"needs": [{"kind": k, "contract": ">=1.0 <2", "required": True} for k in NEEDS]}))
    cli_file.write_text(cli_text, encoding="utf-8")
    mf = MODULE / "module.yaml"                                  # the engines run on the engine host: the manifest names the Python package, each engine's class and the daily recompute
    text = mf.read_text(encoding="utf-8")
    text = text.replace("\ncli:", "\n" + MODULE_EXTRA + "cli:", 1) if "\npython:" not in text else text
    text = text.replace("  memory-mb: 64", "  memory-mb: 1024                                  # the worker's own limit (was the sidecar's limits.memory-mb)")
    mf.write_text(text, encoding="utf-8")
    modgen.modlib.write_poms(S["id"], S["version"], base=MODULE)  # engines.python and no java/: no pom, not in the root pom
    import functions_doc
    functions_doc.sync(S["id"], modgen.catalogue(S, MODULE))     # the commands of the hand-written CLI, not the template's
    functions_doc.run([S["id"]], check=False)
    print("energy_analytics_py: content written")
