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


"""Seeded synthetic JSONL for public_finance: jurisdictions, budget lines, spending, debt and awards. Names are clearly fictional; no real source is read."""
FUNCTIONS = [("010", "General government"), ("050", "National defence"), ("150", "International affairs"), ("270", "Energy"), ("300", "Natural resources"),
             ("370", "Commerce and housing"), ("400", "Transportation"), ("500", "Education"), ("550", "Health"), ("600", "Income security"), ("700", "Veterans")]
INSTRUMENTS = ["bills", "notes", "bonds", "inflation-linked", "savings"]


def main():
    a = parser("public_finance", "public_finance").parse_args()
    rnd = random.Random(a.seed)
    day = a.date
    today = date.fromisoformat(day)
    js = [{"JURISDICTION_ID": "PF-J-US-FED", "NAME": "Example federal government (US)", "LEVEL": "national", "COUNTRY_ISO2": "US", "CURRENCY": "USD", "FISCAL_YEAR_START_MMDD": "1001"},
          {"JURISDICTION_ID": "PF-J-CA-FED", "NAME": "Example federal government (Canada)", "LEVEL": "national", "COUNTRY_ISO2": "CA", "CURRENCY": "CAD", "FISCAL_YEAR_START_MMDD": "0401"}]
    for st in ("US-NY", "US-CA", "US-TX", "US-OH"):
        js.append({"JURISDICTION_ID": f"PF-J-{st}", "NAME": f"Example state {st}", "LEVEL": "state-province", "COUNTRY_ISO2": "US", "ADMIN1_ISO": st,
                   "CURRENCY": "USD", "FISCAL_YEAR_START_MMDD": "0701"})
    for st in ("CA-ON", "CA-QC", "CA-BC", "CA-AB"):
        js.append({"JURISDICTION_ID": f"PF-J-{st}", "NAME": f"Example province {st}", "LEVEL": "state-province", "COUNTRY_ISO2": "CA", "ADMIN1_ISO": st,
                   "CURRENCY": "CAD", "FISCAL_YEAR_START_MMDD": "0401"})
    write_kind(a.out, "public_finance", "pf-jurisdiction", day, js)
    bl, sp, db, aw = [], [], [], []
    for j in js:
        jid, cur = j["JURISDICTION_ID"], j["CURRENCY"]
        scale = 1e11 if j["LEVEL"] == "national" else 5e9
        for fy in (2023, 2024, 2025):
            for fc, fn in FUNCTIONS:
                for lt in ("appropriation", "outlay"):
                    bl.append({"BL_ID": f"PF-BL-{jid[5:]}-{fy}-{fc}-{lt}", "JURISDICTION_ID": jid, "FISCAL_YEAR": fy, "FUNCTION_CODE": fc, "FUNCTION_NAME": fn,
                               "LINE_TYPE": lt, "VERSION": "actual" if fy < 2025 else "enacted", "AMOUNT": round(scale * rnd.uniform(0.01, 0.2), 0), "CURRENCY": cur})
        for m in range(1, 13):
            for ag in range(1, 4):
                sp.append({"SPEND_ID": f"PF-SP-{jid[5:]}-A{ag}-2025{m:02d}", "JURISDICTION_ID": jid, "AGENCY_CODE": f"AGY-{ag:02d}", "AGENCY_NAME": f"Synthetic Agency {ag}",
                           "PERIOD": f"2025-{m:02d}-01", "OBLIGATED_AMOUNT": round(scale * rnd.uniform(0.001, 0.02), 0), "OUTLAYED_AMOUNT": round(scale * rnd.uniform(0.001, 0.02), 0), "CURRENCY": cur})
        if j["LEVEL"] == "national":
            for ins in INSTRUMENTS:
                d0 = rnd.uniform(1e11, 8e12)
                for k in range(0, 30, 3):
                    dd = (today - timedelta(days=k)).isoformat()
                    db.append({"DEBT_ID": f"PF-DB-{jid[5:]}-{ins}-{dd}", "JURISDICTION_ID": jid, "INSTRUMENT": ins, "HOLDER_CLASS": "total",
                               "OUTSTANDING_AMOUNT": round(d0 * (1 + k * 0.0001), 0), "CURRENCY": cur})
    for n in range(3000):
        j = rnd.choice(js)
        iso, _, regs = next(c for c in COUNTRIES if c[0] == j["COUNTRY_ISO2"])
        ad = today - timedelta(days=rnd.randint(1, 700))
        for mod in range(0, rnd.choice([1, 1, 1, 2])):
            aw.append({"AWARD_KEY": f"PF-AW-SYN-{n:06d}-{mod}", "AWARD_ID": f"SYN-{n:06d}", "MODIFICATION_NO": mod, "JURISDICTION_ID": j["JURISDICTION_ID"],
                       "AWARD_DATE": (ad + timedelta(days=30 * mod)).isoformat(), "AWARD_YEAR": ad.year, "AGENCY_CODE": f"AGY-{rnd.randint(1, 12):02d}", "AGENCY_NAME": f"Synthetic Agency {rnd.randint(1, 12)}",
                       "AWARDEE_NAME": f"Example {rnd.choice(['Roadworks', 'Software', 'Medical', 'Logistics', 'Energy'])} {rnd.randint(1, 400)} Ltd",
                       "AWARD_CLASS": rnd.choice(["contract", "contract", "grant", "loan"]), "PRODUCT_CODE": rnd.choice(["236220", "541512", "621111", "484110"]),
                       "PLACE_COUNTRY_ISO2": iso, "PLACE_ADMIN1_ISO": rnd.choice(regs), "AMOUNT": round(rnd.uniform(1e5, 5e7), 0), "CURRENCY": j["CURRENCY"]})
    write_kind(a.out, "public_finance", "budget-line", day, bl)
    write_kind(a.out, "public_finance", "spending", day, sp)
    write_kind(a.out, "public_finance", "debt", day, db)
    write_kind(a.out, "public_finance", "award", day, aw)


if __name__ == "__main__":
    main()
