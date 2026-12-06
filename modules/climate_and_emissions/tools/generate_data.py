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


"""Seeded synthetic JSONL for climate_and_emissions: country and sector emissions, facility emissions, hazard ratings, corporate and financed emissions.
Every figure is invented; the module shows emissions as supplied and never models them."""
SECTORS = ["power", "industry", "transport", "buildings", "agriculture", "waste"]
GASES = ["CO2", "CH4", "CO2E"]
PERILS = ["flood", "cyclone", "wildfire", "heat", "drought", "sea-level", "earthquake"]
ASSET_SECTORS = ["power", "steel", "cement", "oil-gas"]


def main():
    a = parser("climate_and_emissions", "climate").parse_args()
    rnd = random.Random(a.seed)
    day = a.date
    # emission-country
    rows = []
    for iso, _, _ in COUNTRIES:
        base = rnd.uniform(0.5, 1.0) * (6000 if iso in ("US", "CN", "IN") else 400)
        for y in (2021, 2022, 2023):
            for s in SECTORS:
                for g in GASES:
                    share = rnd.uniform(0.02, 0.35) * (0.2 if g == "CH4" else 1.0)
                    rows.append({"EC_ID": f"CLM-EC-{iso}-{s.upper()}-{g}-{y}", "COUNTRY_ISO2": iso, "YEAR": y, "SECTOR": s, "GAS": g,
                                 "EMISSIONS_KT": round(base * share, 1), "SOURCE_VERSION": "synthetic-v1"})
    write_kind(a.out, "climate", "emission-country", day, rows)
    # emission-asset: 500 facilities x 4 months
    rows = []
    for i in range(500):
        iso, _, regs = rnd.choice(COUNTRIES)
        sec = rnd.choice(ASSET_SECTORS)
        lat, lon = round(rnd.uniform(-40, 60), 3), round(rnd.uniform(-120, 140), 3)
        for m in (8, 9, 10, 11):
            rows.append({"EA_ID": f"CLM-EA-A{i:04d}-2026{m:02d}-CO2", "ASSET_ID": f"A{i:04d}", "NAME": f"Synthetic {sec} plant {i}", "SECTOR": sec,
                         "SUBSECTOR": rnd.choice(["coal", "gas", "oil", "blast-furnace", "kiln"]), "COUNTRY_ISO2": iso, "ADMIN1_ISO": rnd.choice(regs), "LAT": lat, "LON": lon,
                         "OWNER_NAME": f"Example Holdings {rnd.randint(1, 60)}", "PERIOD": f"2026-{m:02d}-01", "GAS": "CO2",
                         "EMISSIONS_T": round(rnd.uniform(2000, 90000), 1), "CONFIDENCE": rnd.choice(["high", "medium", "low"])})
    write_kind(a.out, "climate", "emission-asset", day, rows)
    # hazard-zone
    rows = []
    for iso, _, regs in COUNTRIES:
        for p in PERILS:
            for sc, hy in (("current", 2026), ("high-emissions", 2050)):
                rows.append({"HZ_ID": f"CLM-HZ-{iso}-{p}-{sc}-{hy}", "COUNTRY_ISO2": iso, "PERIL": p, "SCENARIO": sc, "HORIZON_YEAR": hy,
                             "RATING": round(rnd.uniform(0, 10), 1), "RATING_SCALE": "0-10", "INDEX_NAME": "synthetic-hazard-index"})
                if sc == "current" and rnd.random() < 0.4:
                    r = rnd.choice(regs)
                    rows.append({"HZ_ID": f"CLM-HZ-{r}-{p}-{sc}-{hy}", "COUNTRY_ISO2": iso, "ADMIN1_ISO": r, "PERIL": p, "SCENARIO": sc, "HORIZON_YEAR": hy,
                                 "RATING": round(rnd.uniform(0, 10), 1), "RATING_SCALE": "0-10", "INDEX_NAME": "synthetic-hazard-index"})
    write_kind(a.out, "climate", "hazard-zone", day, rows)
    # corporate-emission: 150 parties x 3 years
    rows = []
    parties = [(f"CP{i:04d}", f"Example Corp {i}", rnd.choice(COUNTRIES)[0], rnd.choice(SECTORS + ["finance", "retail"])) for i in range(150)]
    for pid, name, iso, sec in parties:
        rev = rnd.uniform(1e8, 5e10)
        for y in (2023, 2024, 2025):
            scopes = [("1", None), ("2-LOCATION", None), ("2-MARKET", None)] + [("3", c) for c in rnd.sample(range(1, 16), 3)]
            for sc, cat in scopes:
                key = f"CLM-CE-{pid}-{y}-{sc}" + (f"-{cat}" if cat else "")
                rows.append({"CE_ID": key, "PARTY_ID": pid, "PARTY_NAME": name, "PERIOD_YEAR": y, "SCOPE": sc, "SCOPE3_CATEGORY": cat,
                             "EMISSIONS_TCO2E": round(rnd.uniform(1e3, 8e5) * (3 if sc == "3" else 1), 1), "ASSURANCE": rnd.choice(["none", "limited", "reasonable"]),
                             "REVENUE_AMOUNT": round(rev, 0), "REVENUE_CCY": CURRENCY.get(iso, "USD"), "SECTOR": sec, "COUNTRY_ISO2": iso})
    write_kind(a.out, "climate", "corporate-emission", day, rows)
    # financed-emission: 3 portfolios x 150 counterparties (as of the month before the business date)
    rows = []
    asof = (date.fromisoformat(day) - timedelta(days=1)).isoformat()
    for pf in ("CORP-BOOK", "PROJECT-BOOK", "MORTGAGE-BOOK"):
        for pid, _, iso, sec in parties:
            if rnd.random() < 0.2:
                continue
            out_amt = round(rnd.uniform(1e6, 9e7), 0)
            af = round(rnd.uniform(0.001, 0.08), 4)
            rows.append({"FE_ID": f"CLM-FE-{pf}-{pid}-{asof}", "PORTFOLIO_ID": pf, "COUNTERPARTY_ID": pid, "AS_OF": asof,
                         "ASSET_CLASS": {"CORP-BOOK": "loans", "PROJECT-BOOK": "project-finance", "MORTGAGE-BOOK": "mortgages"}[pf], "SECTOR": sec, "COUNTRY_ISO2": iso,
                         "OUTSTANDING_AMOUNT": out_amt, "CURRENCY": CURRENCY.get(iso, "USD"), "ATTRIBUTION_FACTOR": af,
                         "FINANCED_TCO2E": round(af * rnd.uniform(1e4, 9e5), 1), "DATA_QUALITY_SCORE": rnd.randint(1, 5), "METHOD_NOTE": "synthetic"})
    write_kind(a.out, "climate", "financed-emission", day, rows)


if __name__ == "__main__":
    main()
