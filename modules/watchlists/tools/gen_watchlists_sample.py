# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the watchlists module's synthetic test data (JSONL.gz only; no network, no key).

Lists, entries, identifiers and aliases are invented (no real sanctions or watch-list data is committed). The party listings are made by the
module's own rule, an EXACT join on a normalised identifier (type and value); no name is ever matched. Writes
``<out>/watchlists/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` per business date; every table stays under 10,000 rows.

    python gen_watchlists_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 14] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen  # noqa: E402

DOMAIN = "watchlists"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
LISTS = [("SANC-A", "Synthetic sanctions list A", "SANCTIONS", "Synthetic Authority A", "US"), ("SANC-B", "Synthetic sanctions list B", "SANCTIONS", "Synthetic Authority B", "EU"),
         ("SANC-C", "Synthetic sanctions list C", "SANCTIONS", "Synthetic Authority C", "CA"), ("PEP-1", "Synthetic politically exposed persons", "PEP", "Synthetic Registry", "GB"),
         ("INT-1", "Synthetic internal watch list", "INTERNAL", "Synthetic Bank", "US")]
ID_TYPES = ["PASSPORT", "NATIONAL_ID", "LEI", "IMO", "TAX_ID", "REGISTRATION_NO"]


def norm(v: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", str(v).upper())


def generate(out: Path, end: str = "2026-12-06", days: int = 14, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    first, last = g.days[0], g.days[-1]
    lists = [{"LIST_ID": f"WLS-{c}", "NAME": n, "LIST_TYPE": t, "AUTHORITY": a, "JURISDICTION": j, "PUBLISHED_ON": f"2026-{r.randint(9, 12):02d}-{r.randint(1, 5):02d}", "VERSION": f"{r.randint(1, 9)}.{r.randint(0, 9)}"}
             for c, n, t, a, j in LISTS]
    entries, idents, aliases = [], [], []
    ni = na = 0
    for i in range(1, 61):
        lst = r.choice(lists)
        typ = g.pick(["INDIVIDUAL", "ENTITY", "VESSEL", "AIRCRAFT"], [45, 40, 10, 5])
        name = g.person() if typ == "INDIVIDUAL" else g.company() if typ == "ENTITY" else f"MV Synthetic {i}"
        delisted = r.random() < 0.1
        entries.append({"ENTRY_ID": f"WLE-{i:05d}", "LIST_ID": lst["LIST_ID"], "ENTRY_TYPE": typ, "PRIMARY_NAME": name, "PROGRAMME": g.pick(["REGIME-1", "REGIME-2", "TERRORISM", "PROLIFERATION", "PEP"]),
                        "COUNTRY_ISO2": g.pick(["US", "CA", "GB", "DE", "FR", "SG", "AE", "IN"]), "LISTED_ON": f"{r.randint(2015, 2026)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}",
                        "DELISTED_ON": f"2026-{r.randint(6, 11):02d}-{r.randint(1, 28):02d}" if delisted else None, "STATUS": "DELISTED" if delisted else "ACTIVE"})
        for _ in range(r.randint(1, 2)):
            ni += 1
            t = {"INDIVIDUAL": g.pick(["PASSPORT", "NATIONAL_ID", "TAX_ID"]), "ENTITY": g.pick(["LEI", "REGISTRATION_NO", "TAX_ID"]), "VESSEL": "IMO", "AIRCRAFT": "REGISTRATION_NO"}[typ]
            v = f"{g.pick(['AB', 'CD', 'XK', 'ZQ'])}-{r.randint(100000, 999999)}"
            idents.append({"IDENTIFIER_ID": f"WLI-{ni:06d}", "ENTRY_ID": f"WLE-{i:05d}", "ID_TYPE": t, "ID_VALUE": v, "ID_KEY": norm(v), "ISSUING_COUNTRY": entries[-1]["COUNTRY_ISO2"]})
        for _ in range(r.randint(0, 2)):
            na += 1
            aliases.append({"ALIAS_ID": f"WLA-{na:06d}", "ENTRY_ID": f"WLE-{i:05d}", "ALIAS_NAME": g.person() if typ == "INDIVIDUAL" else g.company(), "QUALITY": g.pick(["STRONG", "WEAK"])})
    for d in (first, last):
        g.write("watchlist", d, lists)
        g.write("watchlist-entry", d, entries)
        g.write("watchlist-identifier", d, idents)
        g.write("watchlist-alias", d, aliases)
    # parties: some carry an identifier that is on a list (exact key), the rest do not
    active = {e["ENTRY_ID"] for e in entries if e["STATUS"] == "ACTIVE"}
    index = {(x["ID_TYPE"], x["ID_KEY"]): x for x in idents if x["ENTRY_ID"] in active}
    listed = list(index.values())
    nm = 0
    for d in g.days:
        rows = []
        for _ in range(r.randint(2, 6)):
            nm += 1
            x = r.choice(listed)
            sloppy = x["ID_VALUE"].lower().replace("-", " ") if r.random() < 0.5 else x["ID_VALUE"]
            hit = index[(x["ID_TYPE"], norm(sloppy))]
            rows.append({"MATCH_ID": f"WLM-{nm:06d}", "PARTY_ID": f"PARTY-SYN-{r.randint(1, 900):05d}", "ENTRY_ID": hit["ENTRY_ID"], "ID_TYPE": x["ID_TYPE"], "ID_VALUE": sloppy,
                         "MATCH_BASIS": "IDENTIFIER_EXACT", "MATCHED_ON": d.isoformat(), "REVIEW_STATUS": g.pick(["UNDER_REVIEW", "CONFIRMED_LISTED", "CLEARED"], [30, 40, 30]),
                         "REVIEWER_ID": r.choice(["WLR-01", "WLR-02", "WLR-03"]) if r.random() < 0.7 else None})
        g.write("party-listing", d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_WATCHLISTS_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
