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


"""Seeded synthetic JSONL for supply_chain: suppliers, items, nodes, order lines, shipments and stock. Every row is invented."""
GROUPS = ["raw", "components", "packaging", "finished", "spares"]
MODES = ["road", "rail", "sea", "air"]


def main():
    a = parser("supply_chain", "supply_chain").parse_args()
    rnd = random.Random(a.seed)
    day = a.date
    today = date.fromisoformat(day)
    sup = [{"SUPPLIER_ID": f"SUP-{i:04d}", "NAME": f"Example Supplier {i}", "COUNTRY_ISO2": rnd.choice(COUNTRIES)[0], "TIER": rnd.choice([1, 1, 2]),
            "CATEGORY": rnd.choice(GROUPS), "ACTIVE_FLAG": rnd.random() > 0.05} for i in range(60)]
    for s in sup:
        s["ADMIN1_ISO"] = rnd.choice(next(c[2] for c in COUNTRIES if c[0] == s["COUNTRY_ISO2"]))
    items = [{"ITEM_ID": f"ITM-{i:04d}", "DESCRIPTION": f"Synthetic item {i}", "ITEM_GROUP": rnd.choice(GROUPS), "UOM": rnd.choice(["EA", "KG", "L"]),
              "UNIT_COST": round(rnd.uniform(0.5, 400), 2), "COST_CCY": "USD", "SHELF_LIFE_DAYS": rnd.choice([None, 90, 365])} for i in range(400)]
    nodes = []
    for i in range(40):
        iso, _, regs = rnd.choice(COUNTRIES)
        nodes.append({"NODE_ID": f"ND-{i:03d}", "NAME": f"Node {i}", "NODE_TYPE": rnd.choice(["plant", "dc", "dc", "store", "port"]), "COUNTRY_ISO2": iso,
                      "ADMIN1_ISO": rnd.choice(regs), "LAT": round(rnd.uniform(-40, 60), 3), "LON": round(rnd.uniform(-120, 140), 3)})
    write_kind(a.out, "supply_chain", "supplier", day, sup)
    write_kind(a.out, "supply_chain", "item", day, items)
    write_kind(a.out, "supply_chain", "node", day, nodes)
    lines, ships = [], []
    for n in range(2500):
        oid = f"PO{1000 + n}"
        od = today - timedelta(days=rnd.randint(10, 90))
        sp = rnd.choice(sup)
        for ln in range(1, rnd.randint(2, 4)):
            qty = rnd.choice([50, 100, 200, 500, 1000])
            promised = od + timedelta(days=rnd.randint(7, 25))
            status = rnd.choices(["delivered", "partial", "open", "cancelled"], [70, 8, 20, 2])[0]
            late = rnd.choices([0, 1, 3, 7], [60, 20, 12, 8])[0]
            dq = qty if status == "delivered" and rnd.random() > 0.1 else (int(qty * 0.8) if status in ("delivered", "partial") else None)
            dd = (promised + timedelta(days=late)).isoformat() if status in ("delivered", "partial") and promised + timedelta(days=late) <= today else None
            if dd is None and status in ("delivered", "partial"):
                status, dq = "open", None
            ol = f"OL-{oid}-{ln}"
            frm, to = rnd.choice(nodes), rnd.choice(nodes)
            lines.append({"ORDER_LINE_ID": ol, "ORDER_ID": oid, "LINE_NO": ln, "ORDER_TYPE": "purchase", "SUPPLIER_ID": sp["SUPPLIER_ID"],
                          "ITEM_ID": rnd.choice(items)["ITEM_ID"], "SHIP_FROM_NODE_ID": frm["NODE_ID"], "SHIP_TO_NODE_ID": to["NODE_ID"],
                          "ORDER_DATE": od.isoformat(), "PROMISED_DATE": promised.isoformat() if rnd.random() > 0.03 else None, "ORDERED_QTY": qty,
                          "DELIVERED_QTY": dq, "DELIVERED_DATE": dd, "STATUS": status, "UNIT_PRICE": round(rnd.uniform(1, 300), 2), "PRICE_CCY": "USD",
                          "INCOTERM": rnd.choice(["FOB", "CIF", "DAP", "EXW"])})
            if status != "cancelled" and rnd.random() < 0.8:
                dep = od + timedelta(days=rnd.randint(1, 8))
                ships.append({"SHIPMENT_ID": f"SH-{len(ships):05d}", "ORDER_LINE_ID": ol, "CARRIER": f"Carrier {rnd.randint(1, 8)}", "MODE": rnd.choice(MODES),
                              "ORIGIN_NODE_ID": frm["NODE_ID"], "DEST_NODE_ID": to["NODE_ID"], "DEPARTED_AT": dep.isoformat() + "T08:00:00Z",
                              "SHIPPED_QTY": qty, "STATUS": "arrived" if status == "delivered" else rnd.choice(["in-transit", "planned", "exception"])})
    write_kind(a.out, "supply_chain", "order-line", day, lines)
    write_kind(a.out, "supply_chain", "shipment", day, ships)
    stock = []
    for nd in nodes:
        for it in rnd.sample(items, 200):
            dem = round(rnd.uniform(1, 40), 1)
            stock.append({"STOCK_ID": f"ST-{nd['NODE_ID']}-{it['ITEM_ID']}", "NODE_ID": nd["NODE_ID"], "ITEM_ID": it["ITEM_ID"],
                          "ON_HAND_QTY": round(dem * rnd.uniform(1, 40), 0), "ON_ORDER_QTY": rnd.choice([0, 100, 500]), "DAILY_DEMAND_QTY": dem})
    write_kind(a.out, "supply_chain", "stock", day, stock)


if __name__ == "__main__":
    main()
