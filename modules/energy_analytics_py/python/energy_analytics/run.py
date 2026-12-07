# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""All outputs of one day from the frames of the energy_markets tables: the one compute path of the engines, the tests and the sample generator.

``compute_all`` calls each analytic's ``build`` and returns the rows by kind; a kind whose input is missing is *skipped* with the words, one with
too little input is *empty*, any other error is *failed*: one line per kind, the others still run. The kernel writes what the engines return;
nothing here touches a lake or a file."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date

from .base import Context, MissingInput, Params
from .registry import ANALYTICS

OK, PARTIAL, FAILED = 0, 2, 1


@dataclass
class Result:
    kind: str
    status: str            # ok | empty | skipped | failed
    rows: list = field(default_factory=list)
    note: str = ""


def compute_all(frames: dict, as_of: date, only: list[str] | None = None, p: Params | None = None) -> list[Result]:
    ctx = Context(frames=frames, as_of=as_of, p=p or Params())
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
        results.append(Result(kind, "ok", rows))
    return results


def exit_code(results: list[Result]) -> int:
    if any(r.status == "failed" for r in results):
        return FAILED
    if any(r.status in ("skipped", "empty") for r in results):
        return PARTIAL
    return OK
