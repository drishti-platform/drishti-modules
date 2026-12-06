# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the book-library example's synthetic test data (JSONL.gz only; no network, no key).

Every book title, author and borrower is invented. Writes ``<out>/library/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz``, one file per
business date: the book list as a dated snapshot on the first and last day, the loans of each day on that day.

    python gen_book_library_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 7] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen  # noqa: E402

DOMAIN = "library"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
GENRES = ["FICTION", "SCIENCE", "HISTORY", "CHILDREN", "REFERENCE"]
BRANCHES = ["NORTH", "SOUTH", "EAST"]
WORDS = ["Lantern", "Harbour", "Orchard", "Compass", "Meadow", "Cinder", "Atlas", "Willow", "Ledger", "Thistle", "Beacon", "Quarry"]
NOUNS = ["Almanac", "Letters", "Garden", "Voyage", "Tides", "Ember", "Archive", "Season", "Bridge", "Fable"]


def generate(out: Path, end: str = "2026-12-06", days: int = 7, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    books = []
    for i in range(1, 41):
        books.append({"BOOK_ID": f"BK-{i:05d}", "TITLE": f"The {r.choice(WORDS)} {r.choice(NOUNS)}", "AUTHOR": g.person(),
                      "ISBN": f"978{r.randint(10**9, 10**10 - 1)}" if r.random() < 0.8 else None, "GENRE": g.pick(GENRES, [40, 20, 15, 15, 10]),
                      "PUBLISHED_YEAR": r.randint(1950, 2026), "COPIES": r.randint(1, 5)})
    for d in (g.days[0], g.days[-1]):
        g.write("book", d, books)
    n = 0
    for d in g.days:
        rows = []
        for _ in range(r.randint(8, 15)):
            n += 1
            lent = d
            due = lent + timedelta(days=14)
            returned = lent + timedelta(days=r.randint(3, 21)) if r.random() < 0.6 else None
            if returned is not None and returned > g.days[-1]:
                returned = None
            fee = round(0.25 * (returned - due).days, 2) if returned is not None and returned > due else None
            rows.append({"LOAN_ID": f"LN-{n:06d}", "BOOK_ID": r.choice(books)["BOOK_ID"], "BORROWER_NAME": g.person(), "BRANCH": g.pick(BRANCHES),
                         "LOANED_ON": lent.isoformat(), "DUE_ON": due.isoformat(), "RETURNED_ON": returned.isoformat() if returned else None, "LATE_FEE": fee})
        g.write("loan", d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_BOOK_LIBRARY_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
