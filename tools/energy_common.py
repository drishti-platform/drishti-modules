# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Shared helpers of the energy_markets module's refresh scripts (build-time only, never packed into the .dmod): JSONL.gz writing in the
test-data layout, HTTP, hour-ending arithmetic. No fixed folder and no key in code: a location comes from an argument or
``$DRISHTI_ENERGY_OUT``, a key from the environment variable the script names."""
from __future__ import annotations

import gzip
import json
import os
import sys
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DOMAIN = "energy"
MODULE_DIR = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent / "modules" / "energy_markets"))
UTC_FMT = "%Y-%m-%dT%H:%M:%SZ"


def out_root(arg: str | None) -> Path:
    """``--out`` or ``$DRISHTI_ENERGY_OUT`` or ``<module>/data/testdata``."""
    return Path(arg or os.environ.get("DRISHTI_ENERGY_OUT") or MODULE_DIR / "data" / "testdata")


def need_key(name: str) -> str:
    """The value of an environment variable that holds a key or token; the script stops with the name when it is not set (the key is never printed)."""
    v = os.environ.get(name)
    if not v:
        sys.exit(f"set the environment variable {name} (the key is never written to a file by this script)")
    return v


def today() -> str:
    return date.today().isoformat()


def window(start: str | None, end: str | None, days: int = 3) -> tuple[date, date]:
    """``--start`` / ``--end`` as dates; the default is the last ``days`` days ending today."""
    e = date.fromisoformat(end) if end else date.today()
    return (date.fromisoformat(start) if start else e - timedelta(days=days - 1)), e


def http(url: str, params: dict | None = None, headers: dict | None = None, timeout: int = 120) -> bytes:
    full = url + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
    with urllib.request.urlopen(urllib.request.Request(full, headers=headers or {}), timeout=timeout) as r:
        return r.read()


def http_json(url: str, params: dict | None = None, headers: dict | None = None):
    return json.loads(http(url, params, headers).decode("utf-8"))


def utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime(UTC_FMT)


def parse_utc(text: str) -> datetime:
    """``2026-12-06T07:00:00Z``, ``2026-12-06T07:00Z`` or ``2026-12-06T07`` as an aware UTC time."""
    t = text.rstrip("Z")
    for f in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%dT%H", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(t, f).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    raise ValueError(f"not a time: {text}")


def delivery(start_utc: datetime, tz: str) -> tuple[str, int]:
    """The local market date and the hour ending (1 to 24; 25 on a fall-back day) of an interval that starts at ``start_utc``."""
    z = ZoneInfo(tz)
    local = start_utc.astimezone(z)
    midnight = datetime(local.year, local.month, local.day, tzinfo=z).astimezone(timezone.utc)
    return local.date().isoformat(), int((start_utc - midnight).total_seconds() // 3600) + 1


def key_date(day: str) -> str:
    return day.replace("-", "")


def write_jsonl(root: Path, kind: str, rows: list[dict], source: str) -> None:
    """One ``<root>/energy/<kind>/<kind>.<business_date>.jsonl.gz`` per business date of the rows (``business_date`` is the delivery date)."""
    by_day: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_day[r["business_date"] if "business_date" in r else r["DELIVERY_DATE"]].append(r)
    d = root / DOMAIN / kind
    d.mkdir(parents=True, exist_ok=True)
    for day, rs in sorted(by_day.items()):
        p = d / f"{kind}.{day}.jsonl.gz"
        with gzip.open(p, "wt", encoding="utf-8", compresslevel=9) as f:
            for r in rs[:9999]:
                f.write(json.dumps({**r, "business_date": day, "source": source}, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"{kind}: {len(rs)} rows -> {p}")
    if not by_day:
        print(f"{kind}: no rows")
