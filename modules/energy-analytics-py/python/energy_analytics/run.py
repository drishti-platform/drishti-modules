# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The worker: read the energy-markets tables of a lake, compute the outputs, write JSONL, load it into this module's own Delta tables.

Reads ``<lake>/energy/<kind>``; writes JSONL under ``<out>/<kind>/<kind>.<date>.jsonl.gz`` and loads it into ``<lake>/energy-analytics-py/<kind>``
through the Drishti Lake Python loader. It writes nothing else: no framework file, no energy-markets table."""
from __future__ import annotations

import io
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .base import OUT_DOMAIN, Context, MissingInput, Params, jsonl_path, write_jsonl
from .registry import ANALYTICS, IDS, PROMOTE

OK, PARTIAL, FAILED = 0, 2, 1


@dataclass
class Result:
    kind: str
    status: str            # ok | empty | skipped | failed
    rows: int = 0
    file: str | None = None
    note: str = ""


def default_out(lake: str | Path) -> Path:
    return Path(lake) / "energy-analytics-py-results"


def load_jsonl(path: Path, lake: Path, kind: str, as_of: date) -> tuple[int, str]:
    """Loads one JSONL file into <lake>/energy-analytics-py/<kind> with the Lake Python loader (replace-date: a rerun replaces the day)."""
    try:
        from drishti_lake import load
    except ImportError as e:
        return 1, f"the Drishti Lake loader is not importable ({e}); put the drishti_lake wheel on PYTHONPATH (check prints the command)"
    q = json.dumps
    argv = ["--set", f"source.files=[{q(str(path))}]", "--set", f"target.path={q(str(lake / OUT_DOMAIN / kind))}", "--set", f"source.id={IDS[kind]}",
            "--set", f"source.promote=[{', '.join(PROMOTE[kind])}]", "--as-of", as_of.isoformat(), "--mode", "replace-date", "--no-run-log", "-q"]
    buf = io.StringIO()
    rc = load.main(argv, out=buf)
    return rc, buf.getvalue().strip().splitlines()[-1] if buf.getvalue().strip() else ""


def run(lake: str | Path, as_of: date, out: str | Path | None = None, do_load: bool = True, only: list[str] | None = None, p: Params | None = None) -> list[Result]:
    lake = Path(lake)
    if not lake.is_absolute():
        raise ValueError(f"--lake {lake}: give the lake root as an absolute folder (a bare name is never looked up)")
    out = Path(out) if out else default_out(lake)
    ctx = Context(lake=lake, as_of=as_of, p=p or Params())
    results = []
    for kind, mod in ANALYTICS.items():
        if only and kind not in only:
            continue
        try:
            rows = mod.build(ctx)
        except MissingInput as e:
            results.append(Result(kind, "skipped", note=str(e)))
            continue
        except Exception as e:                      # noqa: BLE001 - one line per kind, the others still run
            results.append(Result(kind, "failed", note=f"{type(e).__name__}: {e}"))
            continue
        if not rows:
            results.append(Result(kind, "empty", note="no rows for this day (not enough input; see METHOD for the minimum)"))
            continue
        path = write_jsonl(out, kind, as_of, rows)
        res = Result(kind, "ok", len(rows), str(path))
        if do_load:
            rc, line = load_jsonl(path, lake, kind, as_of)
            if rc != 0:
                res.status, res.note = "failed", f"load exit {rc}: {line}"
        results.append(res)
    return results


def exit_code(results: list[Result]) -> int:
    if any(r.status == "failed" for r in results):
        return FAILED
    if any(r.status in ("skipped", "empty") for r in results):
        return PARTIAL
    return OK
