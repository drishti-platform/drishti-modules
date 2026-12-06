# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""hospital-operations synthetic data generator

Seeded and deterministic: the same --seed and --start give the same files. Writes JSONL only
(one gzip file per kind and business date) into <out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz, never more than
MAX_ROWS rows per file. Every row is synthetic: invented names and figures, no real person, patient or customer.

    python generate_data.py --out <module>/data/testdata --days 3 --seed 1
"""
import argparse, datetime as dt, gzip, json, os, random

DOMAIN = "hospital"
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


SPEC = ["MEDICINE", "SURGERY", "ICU", "MATERNITY", "PAEDIATRICS", "EMERGENCY", "ORTHOPAEDICS", "CARDIOLOGY"]
REGIONS = [("US", "US-NY"), ("US", "US-CA"), ("CA", "CA-ON"), ("CA", "CA-BC"), ("GB", None), ("DE", None), ("AU", None)]
DIAG = ["CIRCULATORY", "RESPIRATORY", "DIGESTIVE", "INJURY", "NEOPLASM", "OTHER"]
AGES = ["0-17", "18-39", "40-64", "65-79", "80+"]


def build(rnd):
    fac, wards = [], []
    for i, (c, a1) in enumerate(REGIONS):
        code = "H%02d" % (i + 1)
        fac.append({"FACILITY_ID": "HOS-F-" + code, "NAME": "Synthetic General Hospital %d" % (i + 1), "FACILITY_TYPE": "ACUTE", "COUNTRY_ISO2": c, "ADMIN1_ISO": a1,
                    "LAT": None, "LON": None, "LICENSED_BEDS": 0, "TZ_NAME": None})
        total = 0
        for j in range(17):
            sp = SPEC[j % len(SPEC)]
            beds = rnd.choice([12, 16, 20, 24, 30]) if sp != "ICU" else rnd.choice([8, 10, 12])
            total += beds
            wards.append({"WARD_ID": "HOS-W-%s-W%02d" % (code, j + 1), "FACILITY_ID": "HOS-F-" + code, "NAME": "%s %d" % (sp.title(), j // len(SPEC) + 1), "SPECIALTY": sp,
                          "BED_COUNT": beds, "ISOLATION_BEDS": beds // 8})
        fac[-1]["LICENSED_BEDS"] = total
    return fac, wards


def day(rnd, fac, wards, date, seq):
    census, adm, wait, theatre, staff = [], [], [], [], []
    for w in wards:
        open_ = w["BED_COUNT"] - rnd.randrange(0, 3)
        occ = min(open_, int(open_ * rnd.uniform(0.6, 1.0)))
        census.append({"CENSUS_ID": "HOS-C-%s-%s" % (w["WARD_ID"][6:], date.isoformat()), "WARD_ID": w["WARD_ID"], "BEDS_OPEN": open_, "BEDS_OCCUPIED": occ,
                       "PEAK_OCCUPIED": min(open_, occ + rnd.randrange(0, 3)), "ADMISSIONS": rnd.randrange(0, 6), "DISCHARGES": rnd.randrange(0, 6), "BLOCKED_BEDS": rnd.randrange(0, 2)})
        for sh in ("DAY", "NIGHT"):
            for grp, per in (("NURSE", 4), ("DOCTOR", 1.5), ("ALLIED", 1), ("SUPPORT", 1)):
                planned = round(w["BED_COUNT"] / 8 * per * (1 if sh == "DAY" else 0.7), 1)
                staff.append({"STAFFING_ID": "HOS-R-%s-%s-%s-%s" % (w["WARD_ID"][6:], date.isoformat(), sh, grp), "WARD_ID": w["WARD_ID"], "SHIFT_DATE": date.isoformat(), "SHIFT": sh,
                              "ROLE_GROUP": grp, "PLANNED_FTE": planned, "ACTUAL_FTE": round(planned * rnd.uniform(0.8, 1.05), 1), "AGENCY_FTE": round(planned * rnd.uniform(0, 0.15), 1)})
    for f in fac:
        code = f["FACILITY_ID"][6:]
        for n in range(rnd.randrange(20, 40)):
            seq[0] += 1
            w = rnd.choice([x for x in wards if x["FACILITY_ID"] == f["FACILITY_ID"]])
            t0 = dt.datetime.combine(date, dt.time(rnd.randrange(0, 24), rnd.randrange(0, 60)))
            los = rnd.randrange(6, 240)
            adm.append({"ADMISSION_ID": "HOS-A-%07d" % seq[0], "PATIENT_REF": "P%08x" % rnd.getrandbits(32), "FACILITY_ID": f["FACILITY_ID"], "WARD_ID": w["WARD_ID"],
                        "ADMIT_TS": t0.isoformat(), "DISCHARGE_TS": (t0 + dt.timedelta(hours=los)).isoformat() if rnd.random() < 0.5 else None,
                        "ADMIT_TYPE": rnd.choice(["EMERGENCY", "EMERGENCY", "ELECTIVE", "TRANSFER", "MATERNITY"]), "AGE_BAND": rnd.choice(AGES), "SEX": rnd.choice(["F", "M", "X", "U"]),
                        "RESIDENCE_REGION": f["ADMIN1_ISO"], "DIAGNOSIS_GROUP": rnd.choice(DIAG), "LENGTH_OF_STAY_H": float(los)})
        for sp in SPEC:
            for pw in ("ELECTIVE", "EMERGENCY_DEPT", "DIAGNOSTIC", "CANCER"):
                cnt = rnd.randrange(20, 900)
                tgt = {"ELECTIVE": 126, "EMERGENCY_DEPT": 1, "DIAGNOSTIC": 42, "CANCER": 62}[pw]
                med = rnd.uniform(3, 150)
                wait.append({"WAIT_ID": "HOS-T-%s-%s-%s-%s" % (code, sp, pw, date.isoformat()), "FACILITY_ID": f["FACILITY_ID"], "SPECIALTY": sp, "PATHWAY": pw, "WAITING_COUNT": cnt,
                             "MEDIAN_WAIT_DAYS": round(med, 1), "P90_WAIT_DAYS": round(med * 2.2, 1), "OVER_TARGET_COUNT": int(cnt * min(1, med / 200)), "TARGET_DAYS": tgt})
        for th in range(4):
            for slot in ("AM", "PM"):
                planned = 240
                used = int(planned * rnd.uniform(0.6, 1.05))
                theatre.append({"SESSION_ID": "HOS-S-%s-T%d-%s-%s" % (code, th + 1, date.isoformat(), slot), "FACILITY_ID": f["FACILITY_ID"], "THEATRE": "T%d" % (th + 1),
                                "SESSION_DATE": date.isoformat(), "SLOT": slot, "PLANNED_MIN": planned, "USED_MIN": used, "CASES_PLANNED": rnd.randrange(2, 6),
                                "CASES_DONE": rnd.randrange(1, 6), "LATE_START_MIN": rnd.randrange(0, 40)})
    return census, adm, wait, theatre, staff


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--days", type=int, default=3); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", default="2026-12-01")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    start = dt.date.fromisoformat(a.start)
    fac, wards = build(rnd)
    seq = [0]
    for k in range(a.days):
        d = start + dt.timedelta(days=k)
        if k % 30 == 0:   # reference kinds: a monthly snapshot
            write(a.out, "facility", d, fac); write(a.out, "ward", d, wards)
        c, ad, w, t, s = day(rnd, fac, wards, d, seq)
        write(a.out, "bed-census", d, c); write(a.out, "admission", d, ad); write(a.out, "waiting-time", d, w)
        write(a.out, "theatre-session", d, t); write(a.out, "staffing", d, s)


if __name__ == "__main__":
    main()
