# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh `indicator` and `indicator-value` from the WHO Global Health Observatory OData API.

WHO data is CC BY-NC-SA 3.0 IGO: internal demos only until the terms are cleared (rows carry source=who-gho so a bundle can exclude them).
Writes JSONL only, into <out>/phealth/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz. Not run in the build (needs the network); UNTESTED against the live API.

    python refresh_who_gho.py --out <module>/data/testdata --indicator WHOSIS_000001
"""
import argparse, datetime as dt, gzip, json, os, urllib.request

BASE = "https://ghoapi.azureedge.net/api"


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.load(r).get("value", [])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--indicator", default="WHOSIS_000001")
    a = ap.parse_args()
    day = dt.date.today().isoformat()
    meta = [m for m in get("/Indicator?$filter=IndicatorCode eq '%s'" % a.indicator)]
    ind = [{"INDICATOR_ID": "PH-I-" + m["IndicatorCode"], "INDICATOR_CODE": m["IndicatorCode"], "NAME": m.get("IndicatorName"), "THEME": "MORTALITY", "UNIT": "as published",
            "DEFINITION": None, "SOURCE_URL": BASE + "/" + m["IndicatorCode"], "business_date": day, "source": "who-gho"} for m in meta]
    vals = []
    for v in get("/%s?$filter=SpatialDimType eq 'COUNTRY'" % a.indicator):
        iso3 = v.get("SpatialDim")   # ISO3 here; mapped to ISO2 through geography.country at load time
        if v.get("NumericValue") is None:
            continue
        vals.append({"VALUE_ID": "PH-V-%s-%s-%s-%s" % (a.indicator, iso3, v.get("TimeDim"), v.get("Dim1") or "ALL"), "INDICATOR_CODE": a.indicator, "COUNTRY_ISO2": None,
                     "COUNTRY_ISO3": iso3, "ADMIN1_ISO": None, "PERIOD": str(v.get("TimeDim")), "PERIOD_START": "%s-01-01" % v.get("TimeDim"), "DIMENSION": v.get("Dim1") or "ALL",
                     "VALUE": v.get("NumericValue"), "LOW": v.get("Low"), "HIGH": v.get("High"), "SUPPRESSED": False, "business_date": day, "source": "who-gho"})
    for kind, rs in (("indicator", ind), ("indicator-value", vals)):
        d = os.path.join(a.out, "phealth", kind); os.makedirs(d, exist_ok=True)
        with gzip.open(os.path.join(d, kind + "." + day + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
            for r in rs[:10000]:
                f.write(json.dumps(r, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
