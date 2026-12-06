# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the cat-exposure module's synthetic test data (JSONL.gz only; no network, no key).

Insured locations (invented, with look-alike coordinates), peril zones with supplied hazard classes, the assignment of locations to zones, the
accumulation of supplied insured values by zone (a plain sum), model losses (made-up values standing in for a catastrophe model's output) and
events are all made up by a fixed-seed model. Writes ``<out>/cat/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_cat_exposure_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen, FIRST  # noqa: E402

DOMAIN = "cat"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
PERILS = ["FLOOD", "EARTHQUAKE", "WINDSTORM", "WILDFIRE", "HAIL"]
# country, admin-1, centre lat, lon, perils that matter there
PLACES = [("US", "US-FL", 27.8, -81.7, ["FLOOD", "WINDSTORM"]), ("US", "US-CA", 36.7, -119.7, ["EARTHQUAKE", "WILDFIRE"]), ("US", "US-TX", 31.0, -99.0, ["HAIL", "FLOOD", "WINDSTORM"]),
          ("US", "US-LA", 31.0, -91.8, ["FLOOD", "WINDSTORM"]), ("CA", "CA-BC", 53.7, -127.6, ["EARTHQUAKE", "WILDFIRE"]), ("CA", "CA-AB", 53.9, -116.6, ["HAIL", "WILDFIRE"]),
          ("JP", "JP-13", 35.7, 139.7, ["EARTHQUAKE"]), ("GB", "GB-ENG", 52.4, -1.5, ["FLOOD"]), ("DE", "DE-NW", 51.4, 7.5, ["FLOOD", "HAIL"]), ("AU", "AU-QLD", -20.9, 142.7, ["FLOOD", "WINDSTORM"])]
OCC = ["RESIDENTIAL", "COMMERCIAL", "INDUSTRIAL", "AGRICULTURAL"]
CONS = ["WOOD_FRAME", "MASONRY", "CONCRETE", "STEEL", "MOBILE_HOME"]


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.bdays()[0], g.bdays()[-1]
    zones = []
    for pi, p in enumerate(PLACES):
        for peril in p[4]:
            for k in range(1, 4):
                zones.append({"ZONE_ID": f"CZN-{len(zones) + 1:04d}", "PERIL": peril, "ZONE_CODE": f"{p[1]}-{peril[:3]}-{k}", "ZONE_NAME": f"{p[1]} {peril.title()} zone {k} (invented)", "COUNTRY_ISO2": p[0], "ADMIN1_ISO": p[1],
                              "HAZARD_CLASS": str(r.randint(1, 5)), "HAZARD_SOURCE": g.pick(["hazard-provider-a", "hazard-provider-b"]), "BOUNDARY_REF": f"GEO-B-SYN-{len(zones) + 1:05d}", "_pi": pi})
    locs, assign = [], []
    for i in range(1, 161):
        pi = r.randrange(len(PLACES))
        p = PLACES[pi]
        tiv = round(g.amt(0.2, 60) * 1_000_000, 2)
        locs.append({"LOCATION_ID": f"CLC-{i:05d}", "POLICY_ID": f"INS-P-P{r.randint(9000000, 9000040)}", "LOCATION_NAME": f"{r.choice(FIRST)} {g.pick(['Warehouse', 'Plant', 'Store', 'Farm', 'House', 'Office'])} (invented)",
                     "COUNTRY_ISO2": p[0], "ADMIN1_ISO": p[1], "LAT": round(p[2] + r.uniform(-2, 2), 4), "LON": round(p[3] + r.uniform(-2, 2), 4), "OCCUPANCY": g.pick(OCC, [35, 30, 20, 15]),
                     "CONSTRUCTION": g.pick(CONS, [25, 30, 25, 15, 5]), "YEAR_BUILT": r.randint(1950, 2024), "STOREYS": r.randint(1, 12), "TIV_USD": tiv, "_pi": pi})
        for peril in p[4]:
            z = r.choice([z for z in zones if z["_pi"] == pi and z["PERIL"] == peril])
            assign.append({"ASSIGNMENT_ID": f"CLZ-{len(assign) + 1:05d}", "LOCATION_ID": f"CLC-{i:05d}", "ZONE_ID": z["ZONE_ID"], "PERIL": peril, "ASSIGNED_BY": g.pick(["geocoder-a", "geocoder-b"]),
                           "GEOCODE_QUALITY": g.pick(["ROOFTOP", "STREET", "POSTAL", "REGION"], [40, 30, 20, 10])})
    for z in zones:
        z.pop("_pi")
    for l in locs:
        l.pop("_pi")
    zone_of = {(a["LOCATION_ID"], a["PERIL"]): a["ZONE_ID"] for a in assign}
    for d in (first, last):
        g.write("cat-location", d, locs)
        g.write("cat-peril-zone", d, zones)
        g.write("cat-location-zone", d, assign)
        agg = {}
        for a in assign:
            l = locs[int(a["LOCATION_ID"][4:]) - 1]
            s = agg.setdefault(a["ZONE_ID"], [a["PERIL"], 0, 0.0])
            s[1] += 1
            s[2] += l["TIV_USD"]
        rows = []
        for zid, (peril, n, tiv) in sorted(agg.items()):
            cap = round(tiv * r.uniform(0.8, 2.0), 2)
            rows.append({"ACCUMULATION_ID": f"CAC-{zid[4:]}-{d:%Y%m%d}", "AS_OF_DATE": d.isoformat(), "ZONE_ID": zid, "PERIL": peril, "LOCATION_COUNT": n, "TIV_USD": round(tiv, 2), "CAPACITY_USD": cap,
                         "UTILISATION_PCT": round(tiv / cap * 100, 2)})
        g.write("cat-accumulation", d, rows)
    ml = []
    for peril in PERILS:
        for rp in (10, 50, 100, 250):
            ml.append({"MODEL_LOSS_ID": f"CML-{len(ml) + 1:05d}", "PORTFOLIO": "ALL", "PERIL": peril, "MODEL_NAME": g.pick(["cat-model-a", "cat-model-b"]), "RETURN_PERIOD_YEARS": rp, "LOSS_USD": round(g.amt(5, 400) * 1_000_000 * (rp / 50) ** 0.5, 2),
                       "RUN_DATE": last.isoformat()})
    g.write("cat-model-loss", last, ml)
    ev = [{"EVENT_ID": f"CEV-{i:04d}", "NAME": n, "PERIL": p, "EVENT_DATE": f"2026-{m:02d}-{r.randint(1, 28):02d}", "ADMIN1_ISO": a1, "STATUS": g.pick(["ACTIVE", "CLOSED"], [30, 70])}
          for i, (n, p, m, a1) in enumerate([("Synthetic storm Alpha", "WINDSTORM", 9, "US-FL"), ("Synthetic flood Beta", "FLOOD", 10, "GB-ENG"), ("Synthetic quake Gamma", "EARTHQUAKE", 8, "JP-13"),
                                             ("Synthetic fire Delta", "WILDFIRE", 11, "CA-BC"), ("Synthetic hail Epsilon", "HAIL", 6, "US-TX"), ("Synthetic flood Zeta", "FLOOD", 11, "AU-QLD")], 1)]
    g.write("cat-event", last, ev)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_CAT_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
