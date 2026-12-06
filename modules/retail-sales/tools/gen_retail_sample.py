#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded, deterministic generator of the retail-sales module's synthetic data (JSONL only).

Writes ``<out>/retail/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` (docs/DATA_GUIDE.md, "Loading"): one JSON object per line, one small file per
business date. Sales lines and stock positions are written per day; the reference kinds are dated snapshots (one per window start);
the retail calendar is one file. Two windows of days are generated: the current one ending at ``--end`` and the same weekdays one
year (364 days) earlier, so like-for-like growth has something to compare with.

The output folder is never fixed: give ``--out`` or set DRISHTI_RETAIL_OUT. Profiles: sample (committed; every table under 10,000
rows), small, standard, large (generated on demand, never committed).

    python gen_retail_sample.py --profile sample --out <folder> [--end 2026-11-30] [--seed 20261130]
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import random
import sys
from datetime import date, timedelta

PROFILES = {
    #            stores skus  customers days prior  baskets per store-day
    "sample":   dict(stores=6,   skus=60,    customers=200,    days=7,  prior=7, baskets=14),
    "small":    dict(stores=40,  skus=1500,  customers=5000,   days=28, prior=7, baskets=75),
    "standard": dict(stores=200, skus=5000,  customers=50000,  days=90, prior=7, baskets=95),
    "large":    dict(stores=600, skus=20000, customers=500000, days=365, prior=7, baskets=60),
}
LFL_MIN_DAYS = 364
# real ISO 3166-2 regions with a representative city centre (lat, lon)
REGIONS = [
    ("US", "US-NY", 40.71, -74.00), ("US", "US-CA", 34.05, -118.24), ("US", "US-TX", 29.76, -95.37), ("US", "US-IL", 41.88, -87.63),
    ("US", "US-WA", 47.61, -122.33), ("CA", "CA-ON", 43.65, -79.38), ("CA", "CA-QC", 45.50, -73.57), ("CA", "CA-BC", 49.28, -123.12),
    ("GB", "GB-ENG", 51.51, -0.13), ("GB", "GB-SCT", 55.95, -3.19),
]
COUNTRY_WEIGHT = {"US": 0.6, "CA": 0.25, "GB": 0.15}
CURRENCY = {"US": "USD", "CA": "CAD", "GB": "GBP"}
UTC_OFFSET = {"US": "-05:00", "CA": "-05:00", "GB": "+00:00"}      # standard time at the end of November: the local time carries its offset
CATALOGUE = {
    "Grocery": {"Dairy": ["Milk", "Cheese", "Yoghurt"], "Bakery": ["Bread", "Pastry"], "Produce": ["Fruit", "Vegetables"]},
    "Household": {"Cleaning": ["Detergent", "Surface cleaner"], "Paper": ["Tissue", "Kitchen roll"]},
    "Health and beauty": {"Personal care": ["Shampoo", "Soap"], "Wellness": ["Vitamins"]},
    "Apparel": {"Basics": ["T-shirts", "Socks"], "Outerwear": ["Jackets"]},
    "Electronics": {"Accessories": ["Cables", "Chargers"], "Audio": ["Headphones"]},
}
PRICE_BAND = {"Grocery": (0.8, 9), "Household": (2, 18), "Health and beauty": (2, 25), "Apparel": (6, 70), "Electronics": (5, 120)}
UOM = {"Milk": "l", "Fruit": "kg", "Vegetables": "kg"}
HOLIDAYS = {(1, 1): "New Year's Day", (7, 4): "Independence Day (US)", (12, 25): "Christmas Day", (12, 26): "Boxing Day", (11, 11): "Remembrance Day"}


def dump(path: str, rows) -> int:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    n = 0
    with gzip.open(path, "wt", encoding="utf-8", compresslevel=6) as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":"), ensure_ascii=False) + "\n")
            n += 1
    return n


class Gen:
    def __init__(self, profile: str, end: date, seed: int):
        p = PROFILES[profile]
        self.p, self.end, self.rng = p, end, random.Random(seed)
        self.cur_start = end - timedelta(days=p["days"] - 1)
        self.prior_end = self.cur_start - timedelta(days=364 - (p["days"] - 1)) + timedelta(days=p["prior"] - 1)
        self.prior_start = self.cur_start - timedelta(days=364)
        self.prior_end = self.prior_start + timedelta(days=p["prior"] - 1)
        self.stores = self.make_stores()
        self.products = self.make_products()
        self.promos = self.make_promos()
        self.customers = self.make_customers()
        w = [1.0 / (i + 3) for i in range(len(self.products))]       # a long tail of sales over the range
        s = sum(w)
        self.cum = []
        t = 0.0
        for x in w:
            t += x / s
            self.cum.append(t)

    # -- reference kinds --------------------------------------------------------------------------------------------------------
    def make_stores(self):
        r, out = self.rng, []
        for i in range(1, self.p["stores"] + 1):
            online = i == 1
            country = r.choices(list(COUNTRY_WEIGHT), list(COUNTRY_WEIGHT.values()))[0]
            region = r.choice([x for x in REGIONS if x[0] == country])
            fmt = "online" if online else r.choices(["hyper", "super", "convenience"], [2, 5, 5])[0]
            if i in (2, 3):                                   # two long-established stores, certainly comparable
                opened = self.end - timedelta(days=r.randint(2000, 3500))
            elif i == self.p["stores"] and self.p["stores"] > 4:       # a new store, not comparable yet
                opened = self.end - timedelta(days=r.randint(40, 200))
            else:
                opened = self.end - timedelta(days=r.randint(380, 4000))
            closed = None
            if self.p["stores"] > 5 and i == self.p["stores"] - 1:      # one store that closed inside the current window
                closed = self.cur_start + timedelta(days=self.p["days"] // 2)
            area = None if online else {"hyper": r.randint(5000, 9000), "super": r.randint(1500, 3500), "convenience": r.randint(150, 400)}[fmt]
            out.append({
                "STORE_ID": "RSTO-%04d" % i, "NAME": ("Online store" if online else f"{region[1][3:]} {r.choice(['Riverside','Central','Parkway','Harbour','Greenfield','Lakeside','Westgate','Northpoint'])} {fmt.capitalize()}"),
                "FORMAT": fmt, "COUNTRY_ISO2": country, "ADMIN1_ISO": region[1], "CITY_ID": None, "POSTAL_CODE": None,
                "LAT": None if online else round(region[2] + r.uniform(-0.3, 0.3), 4), "LON": None if online else round(region[3] + r.uniform(-0.3, 0.3), 4),
                "SELLING_AREA_M2": area, "OPENED_ON": opened.isoformat(), "CLOSED_ON": closed.isoformat() if closed else None,
                "COMPARABLE_FROM": (opened + timedelta(days=LFL_MIN_DAYS)).isoformat(),
                "REGION_MANAGER": r.choice(["R. Alvarez", "S. Okafor", "M. Tremblay", "J. Whitfield", "P. Nair"]),
            })
        return out

    def make_products(self):
        r, out, i = self.rng, [], 0
        leaves = [(a, b, c) for a, d in CATALOGUE.items() for b, cs in d.items() for c in cs]
        while len(out) < self.p["skus"]:
            a, b, c = leaves[i % len(leaves)]
            i += 1
            lo, hi = PRICE_BAND[a]
            price = round(r.uniform(lo, hi), 2)
            sku = "RPRD-%06d" % (100000 + len(out) + 1)
            out.append({
                "SKU": sku, "NAME": f"{c} {r.choice(['classic','select','family','value','premium'])} {len(out) + 1}", "BRAND": r.choice(["Meadowfield", "Northbay", "Oakline", "Brightwell", "Fairhaven"]),
                "SUPPLIER": r.choice(["Supplier A", "Supplier B", "Supplier C"]), "CATEGORY_L1": a, "CATEGORY_L2": b, "CATEGORY_L3": c,
                "LIST_PRICE": price, "UNIT_COST": round(price * r.uniform(0.55, 0.8), 2), "CURRENCY": "USD", "UOM": UOM.get(c, "each"),
                "LAUNCHED_ON": (self.end - timedelta(days=r.randint(60, 3000))).isoformat(), "DELISTED_ON": None,
            })
        return out

    def make_promos(self):
        r, out = self.rng, []
        n = max(3, self.p["skus"] // 10)
        cats = sorted({(p["CATEGORY_L1"], p["CATEGORY_L2"]) for p in self.products})
        for i in range(1, n + 1):
            mech = r.choice(["percent_off", "percent_off", "multibuy", "price_cut", "coupon"])
            span_from = r.choice([self.cur_start - timedelta(days=r.randint(0, 5)), self.prior_start - timedelta(days=r.randint(0, 3))])
            start = span_from + timedelta(days=r.randint(0, 3))
            end = start + timedelta(days=r.randint(3, 9))
            if r.random() < 0.5:
                scope_type = "category"
                ref = [{"REF": r.choice(cats)[1]}]
            else:
                scope_type = "sku"
                ref = [{"REF": p["SKU"]} for p in r.sample(self.products, min(len(self.products), r.randint(2, 6)))]
            pct = r.choice([5, 10, 15, 20, 25])
            out.append({"PROMO_ID": "RPRM-%04d" % i, "NAME": f"{pct}% off {ref[0]['REF']}" if scope_type == "category" else f"{mech.replace('_', ' ')} {i}",
                        "MECHANIC": mech, "DISCOUNT_PCT": float(pct), "START_DATE": start.isoformat(), "END_DATE": end.isoformat(),
                        "SCOPE_TYPE": scope_type, "SCOPE_REF": ref})
        return out

    def make_customers(self):
        r, out = self.rng, []
        stores = [s["STORE_ID"] for s in self.stores if s["FORMAT"] != "online"]
        for i in range(1, self.p["customers"] + 1):
            out.append({"CUSTOMER_ID": "RCUS-%06d" % i, "LOYALTY_TIER": r.choices(["none", "silver", "gold", "platinum"], [5, 3, 2, 1])[0],
                        "JOINED_ON": (self.end - timedelta(days=r.randint(30, 2500))).isoformat(),
                        "HOME_STORE_ID": r.choice(stores), "AGE_BAND": r.choice(["18-24", "25-34", "35-44", "45-54", "55-64", "65+"])})
        return out

    # -- the calendar -----------------------------------------------------------------------------------------------------------
    def calendar(self, fiscal_start=(2, 1)):
        d, last, out = self.prior_start - timedelta(days=7), self.end + timedelta(days=7), []
        while d <= last:
            fy_start = date(d.year if (d.month, d.day) >= fiscal_start else d.year - 1, *fiscal_start)
            fy = fy_start.year + (1 if fiscal_start != (1, 1) else 0)
            period = (d.year - fy_start.year) * 12 + d.month - fiscal_start[0] + 1
            hol = HOLIDAYS.get((d.month, d.day))
            out.append({"CAL_DATE": d.isoformat(), "DAY_OF_WEEK": d.isoweekday(), "ISO_WEEK": d.isocalendar()[1], "MONTH": d.month,
                        "FISCAL_YEAR": fy, "FISCAL_PERIOD": period, "FISCAL_WEEK": (d - fy_start).days // 7 + 1,
                        "SAME_DAY_LAST_YEAR": (d - timedelta(days=364)).isoformat(), "SAME_DAY_NEXT_YEAR": (d + timedelta(days=364)).isoformat(),
                        "IS_HOLIDAY": hol is not None, "HOLIDAY_NAME": hol})
            d += timedelta(days=1)
        return out

    # -- transactions -----------------------------------------------------------------------------------------------------------
    def pick_sku(self, r):
        x = r.random()
        lo, hi = 0, len(self.cum) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if self.cum[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        return self.products[lo]

    def active_promos(self, d: date):
        return [p for p in self.promos if p["START_DATE"] <= d.isoformat() <= p["END_DATE"]]

    def promo_for(self, product, promos):
        for p in promos:
            refs = {x["REF"] for x in p["SCOPE_REF"]}
            if (p["SCOPE_TYPE"] == "sku" and product["SKU"] in refs) or (p["SCOPE_TYPE"] == "category" and product["CATEGORY_L2"] in refs):
                return p
        return None

    def sales_day(self, d: date):
        r = random.Random(f"{self.rng.random() if False else ''}{d.isoformat()}-{self.p['stores']}-{self.p['skus']}")
        promos = self.active_promos(d)
        trend = 1.0 + 0.04 * ((d - self.prior_start).days // 364)          # the current year trades a few per cent above the prior one
        dow = {1: 0.85, 2: 0.85, 3: 0.9, 4: 1.0, 5: 1.25, 6: 1.45, 7: 1.1}[d.isoweekday()]
        for s in self.stores:
            if d < date.fromisoformat(s["OPENED_ON"]) or (s["CLOSED_ON"] and d > date.fromisoformat(s["CLOSED_ON"])):
                continue
            cur = CURRENCY[s["COUNTRY_ISO2"]]
            scale = {"hyper": 1.6, "super": 1.0, "convenience": 0.6, "online": 1.2}[s["FORMAT"]]
            n = max(1, int(self.p["baskets"] * dow * scale * trend * r.uniform(0.85, 1.15)))
            for b in range(1, n + 1):
                txn = "RSAL-%s-%s-%06d" % (s["STORE_ID"][5:], d.strftime("%Y%m%d"), b)
                cust = r.choice(self.customers)["CUSTOMER_ID"] if r.random() < 0.6 else None
                hh, mm, ss = r.choices(range(8, 22), [2, 3, 4, 6, 7, 5, 4, 4, 5, 7, 8, 6, 3, 2])[0], r.randint(0, 59), r.randint(0, 59)
                ts = f"{d.isoformat()}T{hh:02d}:{mm:02d}:{ss:02d}{UTC_OFFSET[s['COUNTRY_ISO2']]}"
                channel = "online" if s["FORMAT"] == "online" else ("click_collect" if r.random() < 0.05 else "store")
                is_return = r.random() < 0.015
                for ln in range(1, r.choices([1, 2, 3, 4, 5, 6], [3, 4, 4, 3, 2, 1])[0] + 1):
                    p = self.pick_sku(r)
                    qty = r.choices([1, 2, 3, 4], [6, 3, 1, 1])[0] * (-1 if is_return else 1)
                    gross = round(abs(qty) * p["LIST_PRICE"], 2) * (-1 if is_return else 1)
                    promo = None if is_return else self.promo_for(p, promos)
                    disc = round(abs(gross) * promo["DISCOUNT_PCT"] / 100.0, 2) if promo else 0.0
                    disc = -disc if (is_return and disc) else disc
                    yield {"ROW_ID": f"{txn}-{ln}", "TXN_ID": txn, "LINE_NO": ln, "STORE_ID": s["STORE_ID"], "SKU": p["SKU"], "CUSTOMER_ID": cust,
                           "SALE_TS": ts, "SALE_DATE": d.isoformat(), "CHANNEL": channel, "QTY": qty, "GROSS_AMOUNT": round(gross, 2),
                           "DISCOUNT_AMOUNT": round(disc, 2), "NET_AMOUNT": round(gross - disc, 2), "PROMO_ID": promo["PROMO_ID"] if promo else None,
                           "CURRENCY": cur, "business_date": d.isoformat(), "source": "synthetic"}

    def stock_day(self, d: date):
        r = random.Random(f"stock-{d.isoformat()}-{self.p['stores']}-{self.p['skus']}")
        step = max(1, len(self.products) // 400)               # a stock position for a sample of the range per store keeps large profiles bounded
        for s in self.stores:
            if s["FORMAT"] == "online":
                continue
            if d < date.fromisoformat(s["OPENED_ON"]) or (s["CLOSED_ON"] and d > date.fromisoformat(s["CLOSED_ON"])):
                continue
            for i in range(0, len(self.products), step):
                p = self.products[i]
                base = int(40 / (1 + i / 15.0)) + 2
                on_hand = max(0, int(r.gauss(base, base / 3)))
                oos = on_hand == 0 or r.random() < 0.01
                if oos:
                    on_hand = 0
                yield {"ROW_ID": "RSTK-%s-%s-%s" % (s["STORE_ID"][5:], p["SKU"][5:], d.strftime("%Y%m%d")), "STORE_ID": s["STORE_ID"], "SKU": p["SKU"],
                       "SNAPSHOT_DATE": d.isoformat(), "ON_HAND": float(on_hand), "ON_ORDER": float(r.choice([0, 0, 12, 24])), "IS_OUT_OF_STOCK": oos,
                       "business_date": d.isoformat(), "source": "synthetic"}


def stamp(rows, d: date):
    for r in rows:
        x = dict(r)
        x["business_date"] = d.isoformat()
        x["source"] = "synthetic"
        yield x


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--profile", choices=sorted(PROFILES), default="sample")
    ap.add_argument("--out", default=os.environ.get("DRISHTI_RETAIL_OUT"), help="the folder that receives retail/<kind>/<kind>.<date>.jsonl.gz (or DRISHTI_RETAIL_OUT)")
    ap.add_argument("--end", default="2026-11-30", help="the last business date of the current window")
    ap.add_argument("--seed", type=int, default=20261130)
    a = ap.parse_args(argv)
    if not a.out:
        print("gen_retail_sample: give --out FOLDER (or set DRISHTI_RETAIL_OUT): no output folder is fixed", file=sys.stderr)
        return 2
    g = Gen(a.profile, date.fromisoformat(a.end), a.seed)
    out = os.path.join(a.out, "retail")
    counts = {}
    for kind, rows in (("store", g.stores), ("product", g.products), ("customer", g.customers), ("promotion", g.promos)):
        for snap in (g.prior_start, g.cur_start):                                    # a dated snapshot at the start of each window
            counts[kind] = counts.get(kind, 0) + dump(os.path.join(out, kind, f"{kind}.{snap.isoformat()}.jsonl.gz"), stamp(rows, snap))
    counts["retail-calendar"] = dump(os.path.join(out, "retail-calendar", f"retail-calendar.{g.prior_start.isoformat()}.jsonl.gz"), stamp(g.calendar(), g.prior_start))
    for start, n in ((g.prior_start, g.p["prior"]), (g.cur_start, g.p["days"])):
        for k in range(n):
            d = start + timedelta(days=k)
            counts["sales-line"] = counts.get("sales-line", 0) + dump(os.path.join(out, "sales-line", f"sales-line.{d.isoformat()}.jsonl.gz"), g.sales_day(d))
            if start == g.cur_start:
                counts["stock-position"] = counts.get("stock-position", 0) + dump(os.path.join(out, "stock-position", f"stock-position.{d.isoformat()}.jsonl.gz"), g.stock_day(d))
    for k, v in counts.items():
        print(f"{k:16s} {v:>10,d} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
