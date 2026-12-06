# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh the `study` and `site` kinds from the public ClinicalTrials.gov API v2 (state the source and retrieval date when showing the data).

Writes JSONL only, into <out>/trials/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz. Not run in the build (needs the network); UNTESTED against the live API.

    python refresh_clinicaltrials_gov.py --out <module>/data/testdata --max 500 --condition diabetes
"""
import argparse, datetime as dt, gzip, json, os, urllib.parse, urllib.request

API = "https://clinicaltrials.gov/api/v2/studies"


def fetch(condition, max_n):
    got, token = [], None
    while len(got) < max_n:
        q = {"pageSize": min(100, max_n - len(got)), "query.cond": condition, "format": "json"}
        if token:
            q["pageToken"] = token
        with urllib.request.urlopen(API + "?" + urllib.parse.urlencode(q), timeout=60) as r:
            page = json.load(r)
        got += page.get("studies", [])
        token = page.get("nextPageToken")
        if not token:
            break
    return got


def rows(studies, day):
    st, si = [], []
    for s in studies:
        p = s.get("protocolSection", {})
        ident, status, design = p.get("identificationModule", {}), p.get("statusModule", {}), p.get("designModule", {})
        nct = ident.get("nctId")
        if not nct:
            continue
        conds = p.get("conditionsModule", {}).get("conditions", [])
        sp = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
        st.append({"STUDY_ID": "TRL-S-" + nct, "NCT_ID": nct, "TITLE": ident.get("briefTitle"), "SPONSOR": sp.get("name"), "SPONSOR_CLASS": sp.get("class"),
                   "PHASE": (design.get("phases") or ["NA"])[0], "STUDY_TYPE": design.get("studyType"), "STATUS": status.get("overallStatus"),
                   "CONDITION_MAIN": conds[0] if conds else None, "CONDITIONS": conds, "START_DATE": (status.get("startDateStruct", {}).get("date") or "")[:10] + ("-01" if len(status.get("startDateStruct", {}).get("date") or "") == 7 else "") or None,
                   "PRIMARY_COMPLETION_DATE": None, "ENROLMENT_TARGET": design.get("enrollmentInfo", {}).get("count"), "ENROLMENT_TARGET_TYPE": design.get("enrollmentInfo", {}).get("type"),
                   "LAST_UPDATE_POSTED": status.get("lastUpdatePostDateStruct", {}).get("date"), "business_date": day, "source": "clinicaltrials-gov"})
        for j, loc in enumerate(p.get("contactsLocationsModule", {}).get("locations", [])):
            si.append({"SITE_ID": "TRL-L-%s-%02d" % (nct, j + 1), "NCT_ID": nct, "FACILITY": loc.get("facility"), "CITY": loc.get("city"), "COUNTRY_ISO2": None,
                       "ADMIN1_ISO": None, "LAT": loc.get("geoPoint", {}).get("lat"), "LON": loc.get("geoPoint", {}).get("lon"), "SITE_STATUS": loc.get("status"),
                       "INVESTIGATOR_ROLE": None, "business_date": day, "source": "clinicaltrials-gov", "COUNTRY_NAME": loc.get("country")})   # COUNTRY_ISO2 is mapped through geography at load
    return st, si


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--max", type=int, default=500); ap.add_argument("--condition", default="diabetes")
    a = ap.parse_args()
    day = dt.date.today().isoformat()
    st, si = rows(fetch(a.condition, a.max), day)
    for kind, rs in (("study", st), ("site", si)):
        d = os.path.join(a.out, "trials", kind); os.makedirs(d, exist_ok=True)
        with gzip.open(os.path.join(d, kind + "." + day + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
            for r in rs[:10000]:
                f.write(json.dumps(r, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
