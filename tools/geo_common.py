# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Shared helpers of the geography module's build-time tools (never packed into the .dmod): JSONL.gz writing in the test-data layout,
cached downloads, no fixed folders (every location comes from an argument or an environment variable)."""
from __future__ import annotations

import gzip
import json
import os
import shutil
import sys
import urllib.request
from datetime import date
from pathlib import Path

MODULE_DIR = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
DOMAIN = "geography"


def out_root(arg: str | None) -> Path:
    """``--out`` or ``$DRISHTI_GEO_OUT`` or ``<module>/data/testdata``."""
    return Path(arg or os.environ.get("DRISHTI_GEO_OUT") or MODULE_DIR / "data" / "testdata")


def cache_dir(arg: str | None) -> Path:
    """Where downloads are kept: ``--cache`` or ``$DRISHTI_GEO_CACHE`` (required: no fixed folder)."""
    v = arg or os.environ.get("DRISHTI_GEO_CACHE")
    if not v:
        sys.exit("name a download folder with --cache or DRISHTI_GEO_CACHE")
    p = Path(v)
    p.mkdir(parents=True, exist_ok=True)
    return p


def fetch(url: str, cache: Path) -> Path:
    """Download ``url`` into the cache once (a file already there is reused)."""
    target = cache / url.rsplit("/", 1)[-1]
    if not target.exists():
        with urllib.request.urlopen(url, timeout=180) as r, open(target, "wb") as f:
            shutil.copyfileobj(r, f)
    return target


def write_jsonl(root: Path, kind: str, business_date: str, rows: list[dict]) -> Path:
    """``<root>/geography/<kind>/<kind>.<business_date>.jsonl.gz`` (one JSON object per line, UTF-8)."""
    d = root / DOMAIN / kind
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{kind}.{business_date}.jsonl.gz"
    with gzip.open(p, "wt", encoding="utf-8", compresslevel=9) as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"{kind}: {len(rows)} rows -> {p}")
    return p


def today() -> str:
    return date.today().isoformat()


def bbox_of(geometry: dict) -> dict:
    xs, ys = [], []

    def walk(c):
        if c and isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for x in c:
                walk(x)
    walk(geometry["coordinates"])
    return {"west": min(xs), "south": min(ys), "east": max(xs), "north": max(ys)}


def round_geometry(geometry: dict, nd: int = 3) -> dict:
    def r(c):
        return [round(c[0], nd), round(c[1], nd)] if c and isinstance(c[0], (int, float)) else [r(x) for x in c]
    return {"type": geometry["type"], "coordinates": r(geometry["coordinates"])}


def point_count(geometry: dict) -> int:
    n = 0

    def walk(c):
        nonlocal n
        if c and isinstance(c[0], (int, float)):
            n += 1
        else:
            for x in c:
                walk(x)
    walk(geometry["coordinates"])
    return n
