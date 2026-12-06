# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""lab-operations synthetic data generator

Seeded and deterministic: the same --seed and --start give the same files. Writes JSONL only
(one gzip file per kind and business date) into <out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz, never more than
MAX_ROWS rows per file. Every row is synthetic: invented names and figures, no real person, patient or customer.

    python generate_data.py --out <module>/data/testdata --days 3 --seed 1
"""
import argparse, datetime as dt, gzip, json, os, random

DOMAIN = "lab"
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


ITYPES = ["SEQUENCER", "MASS_SPEC", "ANALYSER", "PCR", "ANALYSER"]
ASSAYS = [("GLU", "Glucose", "CHEMISTRY", "SERUM"), ("HBA1C", "HbA1c", "CHEMISTRY", "BLOOD"), ("CBC", "Full blood count", "HAEMATOLOGY", "BLOOD"), ("CRP", "C-reactive protein", "CHEMISTRY", "SERUM"),
          ("PCRFLU", "Influenza PCR", "MOLECULAR", "SWAB"), ("WGS", "Whole genome sequencing", "SEQUENCING", "DNA"), ("CULT", "Urine culture", "MICROBIOLOGY", "URINE"), ("TROP", "Troponin", "CHEMISTRY", "SERUM")]
SITES = ["Lab A", "Lab B", "Lab C"]


def build(rnd):
    inst = [{"INSTRUMENT_ID": "LAB-I-I%02d" % (i + 1), "NAME": "Synthetic instrument %d" % (i + 1), "INSTRUMENT_TYPE": ITYPES[i % len(ITYPES)], "LAB_SITE": SITES[i % 3],
             "COUNTRY_ISO2": "CA", "COMMISSIONED": "2022-%02d-01" % (i % 12 + 1), "NEXT_CALIBRATION": "2027-%02d-15" % (i % 12 + 1)} for i in range(25)]
    assays = [{"ASSAY_ID": "LAB-A-" + c, "ASSAY_CODE": c, "NAME": n, "CATEGORY": cat, "SAMPLE_TYPE": st, "TARGET_TAT_H": rnd.choice([4, 8, 24, 48, 72]),
               "INSTRUMENT_TYPE": ITYPES[i % 4]} for i, (c, n, cat, st) in enumerate(ASSAYS)]
    return inst, assays


def day(rnd, inst, assays, date, seq):
    samples, runs, qcs = [], [], []
    for n in range(150):
        seq["s"] += 1
        a = rnd.choice(assays)
        rec = dt.datetime.combine(date, dt.time(rnd.randrange(6, 20), rnd.randrange(0, 60)))
        samples.append({"SAMPLE_ID": "LAB-S-%07d" % seq["s"], "SUBJECT_REF": "S%08x" % rnd.getrandbits(32), "STUDY_REF": None, "SAMPLE_TYPE": a["SAMPLE_TYPE"],
                        "COLLECTED_DATE": date.isoformat(), "RECEIVED_TS": rec.isoformat(), "PRIORITY": rnd.choice(["ROUTINE", "ROUTINE", "URGENT", "STAT"]),
                        "STATUS": rnd.choice(["RECEIVED", "IN_PROCESS", "REPORTED", "REPORTED", "REJECTED"]), "REJECT_REASON": None, "GENOMICS_SAMPLE_ID": None})
    for n in range(100):
        seq["r"] += 1
        a = rnd.choice(assays)
        ins = rnd.choice([i for i in inst if i["INSTRUMENT_TYPE"] == a["INSTRUMENT_TYPE"]])
        t0 = dt.datetime.combine(date, dt.time(rnd.randrange(0, 22), rnd.randrange(0, 60)))
        st = rnd.choice(["COMPLETE"] * 8 + ["FAILED", "RUNNING"])
        rid = "LAB-R-%07d" % seq["r"]
        runs.append({"RUN_ID": rid, "INSTRUMENT_ID": ins["INSTRUMENT_ID"], "ASSAY_CODE": a["ASSAY_CODE"], "SAMPLE_COUNT": rnd.randrange(8, 96), "START_TS": t0.isoformat(),
                     "END_TS": None if st == "RUNNING" else (t0 + dt.timedelta(minutes=rnd.randrange(30, 400))).isoformat(), "STATUS": st,
                     "FAIL_REASON": "reagent lot rejected" if st == "FAILED" else None, "SAMPLE_IDS": []})
        for lvl, tgt in (("LOW", 10.0), ("MID", 50.0), ("HIGH", 90.0)):
            seq["q"] += 1
            sd = tgt * 0.03
            m = rnd.gauss(tgt, sd * 1.1)
            z = (m - tgt) / sd
            qcs.append({"QC_ID": "LAB-Q-%07d" % seq["q"], "RUN_ID": rid, "INSTRUMENT_ID": ins["INSTRUMENT_ID"], "ASSAY_CODE": a["ASSAY_CODE"], "CONTROL_LEVEL": lvl,
                        "MEASURED": round(m, 3), "TARGET": tgt, "SD": round(sd, 3), "UNIT": "mmol/L", "Z_SCORE": round(z, 2),
                        "RESULT": "FAIL" if abs(z) > 3 else ("WARN" if abs(z) > 2 else "PASS")})
    return samples, runs, qcs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--days", type=int, default=3); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", default="2026-12-01")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    start = dt.date.fromisoformat(a.start)
    inst, assays = build(rnd)
    seq = {"s": 0, "r": 0, "q": 0}
    for k in range(a.days):
        d = start + dt.timedelta(days=k)
        if k % 30 == 0:
            write(a.out, "instrument", d, inst); write(a.out, "assay", d, assays)
        s, r, q = day(rnd, inst, assays, d, seq)
        write(a.out, "sample", d, s); write(a.out, "run", d, r); write(a.out, "qc-result", d, q)


if __name__ == "__main__":
    main()
