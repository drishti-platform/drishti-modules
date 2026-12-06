# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

import argparse, gzip, json, os, random
from datetime import date, timedelta

# (ISO2, name, [admin-1 ISO 3166-2 codes]): a few of the join keys the geography module owns; this generator needs no other module.
COUNTRIES = [
    ("US", "United States", ["US-NY", "US-CA", "US-TX", "US-OH", "US-FL"]), ("CA", "Canada", ["CA-ON", "CA-QC", "CA-BC", "CA-AB"]),
    ("MX", "Mexico", ["MX-CMX", "MX-JAL"]), ("BR", "Brazil", ["BR-SP", "BR-RJ"]), ("GB", "United Kingdom", ["GB-ENG", "GB-SCT"]),
    ("DE", "Germany", ["DE-BY", "DE-NW"]), ("FR", "France", ["FR-IDF", "FR-PAC"]), ("IT", "Italy", ["IT-25", "IT-62"]),
    ("ES", "Spain", ["ES-MD", "ES-CT"]), ("NL", "Netherlands", ["NL-ZH", "NL-NH"]), ("SE", "Sweden", ["SE-AB"]), ("PL", "Poland", ["PL-MZ"]),
    ("TR", "Turkey", ["TR-34"]), ("ZA", "South Africa", ["ZA-GP", "ZA-WC"]), ("NG", "Nigeria", ["NG-LA"]), ("EG", "Egypt", ["EG-C"]),
    ("SA", "Saudi Arabia", ["SA-01"]), ("AE", "United Arab Emirates", ["AE-DU"]), ("IN", "India", ["IN-MH", "IN-KA", "IN-DL"]),
    ("CN", "China", ["CN-SH", "CN-GD", "CN-BJ"]), ("JP", "Japan", ["JP-13", "JP-27"]), ("KR", "South Korea", ["KR-11"]),
    ("ID", "Indonesia", ["ID-JK"]), ("TH", "Thailand", ["TH-10"]), ("VN", "Vietnam", ["VN-SG"]), ("AU", "Australia", ["AU-NSW", "AU-VIC", "AU-QLD"]),
    ("NZ", "New Zealand", ["NZ-AUK"]), ("AR", "Argentina", ["AR-C"]), ("CL", "Chile", ["CL-RM"]), ("CO", "Colombia", ["CO-DC"]),
]
CURRENCY = {"US": "USD", "CA": "CAD", "GB": "GBP", "DE": "EUR", "FR": "EUR", "IT": "EUR", "ES": "EUR", "NL": "EUR", "JP": "JPY", "CN": "CNY", "IN": "INR", "AU": "AUD"}
MAX_ROWS = 10000   # the committed sample never exceeds this per kind


def write_kind(out, domain, kind, day, rows, source="synthetic"):
    """Writes <out>/<domain>/<kind>/<kind>.<day>.jsonl.gz: one JSON object per line, UTF-8 (the data conventions' test-data layout)."""
    rows = rows[:MAX_ROWS]
    folder = os.path.join(out, domain, kind)
    os.makedirs(folder, exist_ok=True)
    with gzip.open(os.path.join(folder, kind + "." + day + ".jsonl.gz"), "wt", encoding="utf-8", newline="\n") as f:
        for r in rows:
            r = dict(r)
            r["business_date"] = day
            r["source"] = source
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"{domain}.{kind}: {len(rows)} rows")


def parser(module, domain):
    p = argparse.ArgumentParser(description=f"Seeded synthetic JSONL for the {module} module (deterministic: the same seed gives the same files).")
    here = os.path.dirname(os.path.abspath(__file__))
    p.add_argument("--out", default=os.path.join(os.path.dirname(here), "data", "testdata"), help="test-data root (default: the module's data/testdata)")
    p.add_argument("--date", default="2026-12-01", help="business date of the snapshot, YYYY-MM-DD")
    p.add_argument("--seed", type=int, default=20261201)
    return p


"""Seeded synthetic JSONL for workforce. Every person is a pseudonymous key; no name, birth date, address or pay amount is ever generated."""
FAMILIES = ["engineering", "sales", "support", "finance", "operations"]
AGES = ["<25", "25-34", "35-44", "45-54", "55+"]


def main():
    a = parser("workforce", "workforce").parse_args()
    rnd = random.Random(a.seed)
    day = a.date
    units = [{"ORG_UNIT_ID": "OU-ROOT", "NAME": "Example Group", "LEVEL_NO": 1, "VALID_FROM": "2020-01-01"}]
    leaves = []
    for d in range(1, 6):
        did = f"OU-D{d}"
        units.append({"ORG_UNIT_ID": did, "NAME": f"Division {d}", "PARENT_UNIT_ID": "OU-ROOT", "LEVEL_NO": 2, "VALID_FROM": "2020-01-01"})
        for p in range(1, 5):
            pid = f"OU-D{d}-P{p}"
            iso, _, regs = rnd.choice(COUNTRIES)
            units.append({"ORG_UNIT_ID": pid, "NAME": f"Department {d}.{p}", "PARENT_UNIT_ID": did, "LEVEL_NO": 3, "COUNTRY_ISO2": iso,
                          "ADMIN1_ISO": rnd.choice(regs), "COST_CENTRE": f"CC{d}{p:02d}", "VALID_FROM": "2020-01-01"})
            leaves.append((pid, iso))
    write_kind(a.out, "workforce", "org-unit", day, units)
    bands = []
    for g in range(1, 9):
        for iso in ("US", "CA", "GB"):
            lo = 30000 + g * 9000
            bands.append({"PAY_BAND_ID": f"PB-G{g}-{iso}", "GRADE": f"G{g}", "BAND_MIN": lo, "BAND_MAX": lo + 14000, "CURRENCY": CURRENCY[iso], "COUNTRY_ISO2": iso})
    write_kind(a.out, "workforce", "pay-band", day, bands)
    people = []
    for i in range(500):
        u, iso = rnd.choice(leaves)
        g = rnd.randint(1, 8)
        people.append(dict(key=f"E{i:05d}", unit=u, iso=iso if iso in ("US", "CA", "GB") else "US", g=g, fam=rnd.choice(FAMILIES), age=rnd.choice(AGES),
                           typ=rnd.choices(["permanent", "fixed-term", "contractor"], [85, 8, 7])[0], fte=rnd.choice([1.0, 1.0, 1.0, 0.8, 0.5]),
                           start=date(2026, 12, 1) - timedelta(days=rnd.randint(30, 3000))))
    head = []
    ends = [date(2026, m, 28) for m in range(1, 12)] + [date(2026, 11, 30)]
    for pe in people:
        mgr = f"E{rnd.randint(0, 40):05d}"
        for ed in ends[-12:]:
            if pe["start"] > ed:
                continue
            head.append({"HC_ID": f"WF-HC-{pe['key']}-{ed.strftime('%Y%m')}", "EMPLOYEE_KEY": pe["key"], "ORG_UNIT_ID": pe["unit"], "JOB_FAMILY": pe["fam"],
                         "GRADE": f"G{pe['g']}", "PAY_BAND_ID": f"PB-G{pe['g']}-{pe['iso']}", "EMPLOYMENT_TYPE": pe["typ"], "FTE": pe["fte"],
                         "WORK_COUNTRY_ISO2": pe["iso"], "AGE_BAND": pe["age"], "TENURE_YEARS": max(0, (ed - pe["start"]).days // 365),
                         "START_DATE": pe["start"].replace(day=1).isoformat(), "MANAGER_KEY": mgr, "_ED": ed.isoformat()})
    # one snapshot file per month end would be 12 files; the sample keeps the latest month end and the cap
    latest = [dict((k, v) for k, v in r.items() if k != "_ED") for r in head if r["_ED"] == ends[-1].isoformat()]
    write_kind(a.out, "workforce", "headcount", day, latest)
    mv = []
    for n in range(300):
        pe = rnd.choice(people)
        t = rnd.choices(["join", "leave", "transfer", "promotion"], [30, 25, 25, 20])[0]
        ev = date(2026, rnd.randint(1, 11), rnd.randint(1, 27))
        other = rnd.choice(leaves)[0]
        mv.append({"MV_ID": f"WF-MV-{pe['key']}-{ev.isoformat()}-{t}", "EMPLOYEE_KEY": pe["key"], "MOVEMENT_TYPE": t, "EVENT_DATE": ev.isoformat(),
                   "FROM_UNIT_ID": None if t == "join" else pe["unit"], "TO_UNIT_ID": None if t == "leave" else other,
                   "LEAVE_REASON": rnd.choice(["voluntary", "involuntary", "retirement", "end-of-contract"]) if t == "leave" else None})
    write_kind(a.out, "workforce", "movement", day, mv)
    ab, seen = [], set()
    for n in range(2000):
        pe = rnd.choice(people)
        st = date(2026, rnd.randint(1, 11), rnd.randint(1, 25))
        days = rnd.choice([1, 1, 2, 3, 5, 10])
        t = rnd.choices(["annual", "sick", "parental", "unpaid", "other"], [55, 30, 4, 3, 8])[0]
        ident = f"WF-AB-{pe['key']}-{st.isoformat()}-{t}"
        if ident in seen:
            continue
        seen.add(ident)
        ab.append({"AB_ID": ident, "EMPLOYEE_KEY": pe["key"], "ABSENCE_TYPE": t, "START_DATE": st.isoformat(),
                   "END_DATE": (st + timedelta(days=days - 1)).isoformat(), "DAYS": float(days), "ORG_UNIT_ID": pe["unit"]})
    write_kind(a.out, "workforce", "absence", day, ab)


if __name__ == "__main__":
    main()
