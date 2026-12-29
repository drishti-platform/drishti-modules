# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The sample dates of the Python risk modules (sa_cva_py, sa_ccr_py, large_exposures_py): at a release cut the seed scripts write the last
10 business days ending at the cut date (``--cut YYYY-MM-DD``, or DRISHTI_CUT_DATE). A business day is a Monday to Friday that is not in
HOLIDAYS; the modules report in Canadian dollars, so these are the Canadian bank holidays. Large exposures also writes the two latest quarter
ends, which are reporting dates whether or not they are holidays. tools/test_sample_dates.py holds the rule.

A generator seeds each day by a LABEL, the date of the sample as first written, not by the date itself: moving the sample to a new cut moves
the dates and keeps every figure. Tests read the dates from the data (``written``); tools/cut_samples.py moves them in the documents."""
from __future__ import annotations

import os
import re
from datetime import date, timedelta
from pathlib import Path

DAYS = 10
MAX_AGE = 5                                             # business days the newest sample date may lie before the cut

#: Canadian bank holidays (observed days); a cut in a year this list does not cover is refused
HOLIDAYS = frozenset(date.fromisoformat(d) for d in (
    "2026-01-01", "2026-04-03", "2026-05-18", "2026-07-01", "2026-08-03", "2026-09-07", "2026-09-30", "2026-10-12", "2026-11-11",
    "2026-12-25", "2026-12-28",
    "2027-01-01", "2027-03-26", "2027-05-24", "2027-07-01", "2027-08-02", "2027-09-06", "2027-09-30", "2027-10-11", "2027-11-11",
    "2027-12-27", "2027-12-28"))


def is_business_day(d: date) -> bool:
    if d.year not in {h.year for h in HOLIDAYS}:
        raise ValueError(f"no holiday list for {d.year}: add its Canadian bank holidays to tools/sample_dates.py")
    return d.weekday() < 5 and d not in HOLIDAYS


def business_days(cut: str, count: int = DAYS) -> list[str]:
    """The last ``count`` business days ending at ``cut`` (the cut date itself when it is one), oldest first."""
    out, d = [], date.fromisoformat(cut)
    while len(out) < count:
        if is_business_day(d):
            out.append(d.isoformat())
        d -= timedelta(days=1)
    return out[::-1]


def cut_date(given: str | None) -> str | None:
    """The cut date of this run: ``--cut``, else DRISHTI_CUT_DATE; None outside a cut."""
    return given or os.environ.get("DRISHTI_CUT_DATE") or None


def plan(cut: str | None, labels: list[str]) -> list[tuple[str, str]]:
    """(date, label) of every day a generator writes, oldest first. Outside a cut: the labels are the dates. At a cut: the last 10 business
    days, the newest under the last label; days older than the labels reach get the calendar days before the first one."""
    if not cut:
        return [(d, d) for d in labels]
    days = business_days(cut)
    first = date.fromisoformat(labels[0])
    older = [(first - timedelta(days=k)).isoformat() for k in range(len(days) - len(labels), 0, -1)]
    return list(zip(days, (older + list(labels))[-len(days):]))


def quarter_ends(cut: str, count: int = 2) -> list[str]:
    """The last ``count`` quarter ends up to ``cut`` (a weekend's quarter end is the Friday before), oldest first."""
    end, out = date.fromisoformat(cut), []
    year, month = end.year, (end.month - 1) // 3 * 3 + 3             # the last month of the cut's quarter
    while len(out) < count:
        d = date(year + month // 12, month % 12 + 1, 1) - timedelta(days=1)
        while d.weekday() >= 5:
            d -= timedelta(days=1)
        if d <= end:
            out.append(d.isoformat())
        year, month = (year, month - 3) if month > 3 else (year - 1, 12)
    return out[::-1]


def written(module: Path) -> list[str]:
    """The business dates of the sample data a module's generator wrote, oldest first."""
    names = (f.name for f in (Path(module) / "data" / "testdata").rglob("*.jsonl.gz"))
    return sorted({m.group(1) for n in names if (m := re.search(r"\.(\d{4}-\d{2}-\d{2})\.jsonl\.gz$", n))})


def latest_quarter_end(module: Path) -> str:
    """The newest quarter end among the module's sample dates."""
    days = written(module)
    return max(d for d in quarter_ends(days[-1]) if d in days)


def faults(dates: list[str], cut: str, reporting: tuple[str, ...] | list[str] = ()) -> list[str]:
    """What is wrong with these sample dates for a release cut on ``cut``, in words; empty when they follow the rule. ``reporting``: dates
    that stand whether or not they are business days (quarter ends)."""
    if not dates:
        return ["there are no sample dates"]
    end = date.fromisoformat(cut)
    out = [f"{d} is not a business day" for d in sorted(set(dates) - set(reporting))
           if not is_business_day(date.fromisoformat(d))]
    newest = date.fromisoformat(max(dates))
    if newest > end:
        return out + [f"the newest date {newest} is after the cut date {cut}"]
    age = sum(is_business_day(newest + timedelta(days=i)) for i in range(1, (end - newest).days + 1))
    if age > MAX_AGE:
        out.append(f"the newest date {newest} is {age} business days before the cut date {cut} (at most {MAX_AGE})")
    return out
