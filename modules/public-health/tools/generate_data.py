# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""public-health synthetic data generator

Seeded and deterministic: the same --seed and --start give the same files. Writes JSONL only
(one gzip file per kind and business date) into <out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz, never more than
MAX_ROWS rows per file. Every row is synthetic: invented names and figures, no real person, patient or customer.

    python generate_data.py --out <module>/data/testdata --days 3 --seed 1
"""
import argparse, datetime as dt, gzip, json, os, random

DOMAIN = "phealth"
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


COUNTRIES = ["US", "CA", "GB", "DE", "FR", "IT", "ES", "JP", "AU", "BR", "MX", "IN", "CN", "ZA", "NG", "KE", "EG", "TR", "SE", "NO"]
INDS = [("SYN_LIFE_EXP", "Life expectancy at birth (synthetic)", "MORTALITY", "years", 60, 85), ("SYN_U5_MORT", "Under-five mortality (synthetic)", "MORTALITY", "per 1,000", 2, 80),
        ("SYN_DTP3", "DTP3 immunisation coverage (synthetic)", "IMMUNISATION", "percent", 60, 99), ("SYN_BEDS", "Hospital beds (synthetic)", "SYSTEMS", "per 1,000", 0.5, 12),
        ("SYN_TB", "Tuberculosis incidence (synthetic)", "DISEASE", "per 100,000", 1, 300), ("SYN_BMI", "Adult obesity (synthetic)", "RISK_FACTORS", "percent", 5, 40)]
DIS = [("MEASLES", "Measles"), ("INFLUENZA", "Influenza"), ("COVID19", "COVID-19"), ("PERTUSSIS", "Pertussis"), ("DENGUE", "Dengue"), ("MUMPS", "Mumps")]
VACC = ["DTP3", "MCV1", "HPV", "PCV3", "POL3"]


def build(rnd):
    ind = [{"INDICATOR_ID": "PH-I-" + c, "INDICATOR_CODE": c, "NAME": n, "THEME": th, "UNIT": u, "DEFINITION": "Synthetic stand-in for an open public-health indicator.", "SOURCE_URL": None}
           for c, n, th, u, lo, hi in INDS]
    vals = []
    for c, n, th, u, lo, hi in INDS:
        for iso in COUNTRIES:
            base = rnd.uniform(lo, hi)
            for y in range(2018, 2024):
                v = round(base * (1 + rnd.uniform(-0.03, 0.03) + (y - 2018) * 0.004), 2)
                vals.append({"VALUE_ID": "PH-V-%s-%s-%d-ALL" % (c, iso, y), "INDICATOR_CODE": c, "COUNTRY_ISO2": iso, "ADMIN1_ISO": None, "PERIOD": str(y), "PERIOD_START": "%d-01-01" % y,
                             "DIMENSION": "ALL", "VALUE": v, "LOW": round(v * 0.95, 2), "HIGH": round(v * 1.05, 2), "SUPPRESSED": False})
    vac = [{"VACC_ID": "PH-A-%s-%s-%d" % (v, iso, y), "VACCINE_CODE": v, "COUNTRY_ISO2": iso, "ADMIN1_ISO": None, "YEAR": y, "COVERAGE_PCT": round(min(99.5, rnd.uniform(60, 99)), 1),
            "TARGET_POPULATION": rnd.randrange(100000, 5000000), "COVERAGE_SOURCE": rnd.choice(["ADMINISTRATIVE", "SURVEY", "ESTIMATE"])}
           for v in VACC for iso in COUNTRIES for y in range(2019, 2024)]
    return ind, vals, vac


def week(rnd, date):
    if date.weekday() != 0:
        return []
    rows = []
    for dc, dn in DIS:
        for iso in COUNTRIES:
            cases = rnd.randrange(0, 800)
            sup = 0 < cases < 5
            rows.append({"COUNT_ID": "PH-C-%s-%s-%s" % (dc, iso, date.isoformat()), "DISEASE_CODE": dc, "DISEASE_NAME": dn, "COUNTRY_ISO2": iso, "ADMIN1_ISO": None, "WEEK_START": date.isoformat(),
                         "CASES": None if sup else cases, "DEATHS": None if sup else int(cases * rnd.uniform(0, 0.02)), "SUPPRESSED": sup, "DATA_STATUS": "PROVISIONAL"})
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True); ap.add_argument("--days", type=int, default=8); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--start", default="2026-11-30")   # a Monday: the weekly kind writes on Mondays
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    start = dt.date.fromisoformat(a.start)
    ind, vals, vac = build(rnd)
    for k in range(a.days):
        d = start + dt.timedelta(days=k)
        if k % 90 == 0:
            write(a.out, "indicator", d, ind); write(a.out, "indicator-value", d, vals); write(a.out, "vaccination", d, vac)
        w = week(rnd, d)
        if w:
            write(a.out, "surveillance-count", d, w)


if __name__ == "__main__":
    main()
