# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""clinical_trials synthetic data generator

Seeded and deterministic: the same --seed and --start give the same files. Writes JSONL only
(one gzip file per kind and business date) into <out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz, never more than
MAX_ROWS rows per file. Every row is synthetic: invented names and figures, no real person, patient or customer.

    python generate_data.py --out <module>/data/testdata --days 3 --seed 1
"""
import argparse, datetime as dt, gzip, json, os, random

DOMAIN = "trials"
MAX_ROWS = 10000
SOURCE = "synthetic"


def write(out, kind, date, rows):
    if len(rows) > MAX_ROWS:
        raise SystemExit("%s %s: %d rows is above the %d-row cap for committed data" % (kind, date, len(rows), MAX_ROWS))
    d = os.path.join(out, DOMAIN, kind)
    os.makedirs(d, exist_ok=True)
    loaded = dt.datetime.combine(date, dt.time(6, 0)).isoformat() + "Z"
    with gzip.open(os.path.join(d, kind + "." + date.isoformat() + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
        for r in rows:
            r = dict(r, business_date=date.isoformat(), source=SOURCE, loaded_at=loaded)
            f.write(json.dumps(r, separators=(",", ":"), sort_keys=False) + "\n")
    return len(rows)


SPONSORS = [("Northwind Therapeutics (synthetic)", "INDUSTRY"), ("Contoso Biologics (synthetic)", "INDUSTRY"), ("Fabrikam Pharma (synthetic)", "INDUSTRY"),
            ("Example University (synthetic)", "OTHER"), ("Sample National Institute (synthetic)", "NIH"), ("Demo Health Trust (synthetic)", "OTHER_GOV")]
PHASES = ["EARLY_PHASE1", "PHASE1", "PHASE1_PHASE2", "PHASE2", "PHASE2_PHASE3", "PHASE3", "PHASE4", "NA"]
STATUS = ["RECRUITING"] * 5 + ["COMPLETED", "COMPLETED", "TERMINATED", "NOT_YET_RECRUITING", "ACTIVE_NOT_RECRUITING"]
CONDS = ["Type 2 diabetes", "Asthma", "Breast cancer", "Hypertension", "Migraine", "Rheumatoid arthritis", "Depression", "Influenza", "Chronic kidney disease", "Psoriasis"]
PLACES = [("US", "US-NY", "New York", 40.7, -74.0), ("US", "US-CA", "San Diego", 32.7, -117.2), ("CA", "CA-ON", "Toronto", 43.7, -79.4), ("GB", None, "London", 51.5, -0.1),
          ("DE", None, "Berlin", 52.5, 13.4), ("FR", None, "Lyon", 45.8, 4.8), ("JP", None, "Osaka", 34.7, 135.5), ("AU", None, "Melbourne", -37.8, 145.0), ("IN", None, "Pune", 18.5, 73.9)]
ARMS = [("Experimental", "EXPERIMENTAL"), ("Placebo", "PLACEBO_COMPARATOR"), ("Standard of care", "ACTIVE_COMPARATOR")]


def build(rnd, n):
    studies, sites, arms = [], [], []
    for i in range(n):
        nct = "NCT%08d" % (10000000 + i * 37)
        sp, cls = rnd.choice(SPONSORS)
        cond = rnd.choice(CONDS)
        st = rnd.choice(STATUS)
        start = dt.date(2023, 1, 1) + dt.timedelta(days=rnd.randrange(0, 1000))
        tgt = rnd.choice([60, 120, 240, 400, 800])
        studies.append({"STUDY_ID": "TRL-S-" + nct, "NCT_ID": nct, "TITLE": "A synthetic study of %s in %s" % (rnd.choice(["Drug A", "Drug B", "Device C"]), cond.lower()),
                        "SPONSOR": sp, "SPONSOR_CLASS": cls, "PHASE": rnd.choice(PHASES), "STUDY_TYPE": "INTERVENTIONAL", "STATUS": st, "CONDITION_MAIN": cond,
                        "CONDITIONS": [cond], "START_DATE": start.isoformat(), "PRIMARY_COMPLETION_DATE": (start + dt.timedelta(days=rnd.randrange(300, 1000))).isoformat(),
                        "ENROLMENT_TARGET": tgt, "ENROLMENT_TARGET_TYPE": "ESTIMATED", "LAST_UPDATE_POSTED": "2026-11-20"})
        for j in range(rnd.randrange(2, 7)):
            c, a1, city, lat, lon = rnd.choice(PLACES)
            sites.append({"SITE_ID": "TRL-L-%s-%02d" % (nct, j + 1), "NCT_ID": nct, "FACILITY": "%s Clinical Research Centre %d (synthetic)" % (city, j + 1), "CITY": city,
                          "COUNTRY_ISO2": c, "ADMIN1_ISO": a1, "LAT": lat, "LON": lon, "SITE_STATUS": st, "INVESTIGATOR_ROLE": "Principal Investigator"})
        for j, (lab, typ) in enumerate(ARMS[: rnd.randrange(2, 4)]):
            arms.append({"ARM_ID": "TRL-A-%s-%02d" % (nct, j + 1), "NCT_ID": nct, "ARM_LABEL": lab, "ARM_TYPE": typ,
                         "INTERVENTIONS": [{"type": "DRUG", "name": "Synthetic %s" % lab}]})
    return studies, sites, arms


def enrolment(rnd, studies, sites, date, start):
    by = {s["NCT_ID"]: s for s in studies}
    rows = []
    k = (date - start).days
    for s in sites:
        st = by[s["NCT_ID"]]
        if st["STATUS"] != "RECRUITING":
            continue
        r = random.Random("%s%s" % (s["SITE_ID"], 1))
        target = max(5, st["ENROLMENT_TARGET"] // 4)
        rate = r.uniform(0.2, 1.4)
        enrolled = min(target, int(r.randrange(0, target // 2 + 1) + rate * k))
        rows.append({"ENROLMENT_ID": "TRL-E-%s-%s" % (s["SITE_ID"][6:], date.isoformat()), "NCT_ID": s["NCT_ID"], "SITE_ID": s["SITE_ID"],
                     "SCREENED": int(enrolled * 1.6), "ENROLLED": enrolled, "RANDOMISED": int(enrolled * 0.9), "COMPLETED": int(enrolled * 0.3), "WITHDRAWN": int(enrolled * 0.05),
                     "SITE_TARGET": target})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--days", type=int, default=3); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", default="2026-12-01"); ap.add_argument("--studies", type=int, default=300)
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    start = dt.date.fromisoformat(a.start)
    studies, sites, arms = build(rnd, a.studies)
    for k in range(a.days):
        d = start + dt.timedelta(days=k)
        if k % 7 == 0:   # the registry kinds are weekly snapshots
            write(a.out, "study", d, studies); write(a.out, "site", d, sites); write(a.out, "arm", d, arms)
        write(a.out, "enrolment", d, enrolment(rnd, studies, sites, d, start))


if __name__ == "__main__":
    main()
