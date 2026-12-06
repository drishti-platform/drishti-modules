# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Refresh script of the IANA time zone database (public domain): writes ``time-zone`` as JSONL.gz from the machine's tz database
(``zone.tab`` and ``tzdata.zi`` of the zoneinfo folder, ``--zoneinfo`` / ``$DRISHTI_ZONEINFO``, default the system's) and Python's
``zoneinfo`` for the offsets. The standard offset is the smaller of the January and July offsets of ``--year``, the daylight offset the
larger one when they differ. No rule text is invented: DST_RULE only says whether the zone observes daylight time that year.

    python refresh_tzdb.py [--out <folder>] [--zoneinfo <folder>] [--year 2026] [--date YYYY-MM-DD]
"""
from __future__ import annotations

import argparse
import os
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import sys as _sys
from pathlib import Path as _Path

_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools"))   # the repository's shared helpers (tools/geo_common.py)
from geo_common import out_root, today, write_jsonl


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out"); ap.add_argument("--date", default=today())
    ap.add_argument("--zoneinfo", default=os.environ.get("DRISHTI_ZONEINFO", "/usr/share/zoneinfo")); ap.add_argument("--year", type=int, default=2026)
    a = ap.parse_args()
    zi = Path(a.zoneinfo)
    version = "unknown"
    for line in (zi / "tzdata.zi").read_text(encoding="utf-8").splitlines()[:3]:
        if line.startswith("# version"):
            version = line.split()[-1]
    zones: dict[str, list[str]] = {}
    for line in (zi / "zone.tab").read_text(encoding="utf-8").splitlines():
        if line and not line.startswith("#"):
            c = line.split("\t")
            zones.setdefault(c[2], []).append(c[0])
    rows = []
    for name, countries in sorted(zones.items()):
        z = ZoneInfo(name)
        jan = z.utcoffset(datetime(a.year, 1, 15, 12)).total_seconds() // 60
        jul = z.utcoffset(datetime(a.year, 7, 15, 12)).total_seconds() // 60
        rows.append({"TZ_NAME": name, "COUNTRY_ISO2_LIST": sorted(countries), "STD_OFFSET_MIN": int(min(jan, jul)),
                     "DST_OFFSET_MIN": int(max(jan, jul)) if jan != jul else None,
                     "DST_RULE": f"observes daylight time in {a.year}" if jan != jul else None, "TZDB_VERSION": version,
                     "business_date": a.date, "source": "iana-tzdb"})
    write_jsonl(out_root(a.out), "time-zone", a.date, rows)


if __name__ == "__main__":
    main()
