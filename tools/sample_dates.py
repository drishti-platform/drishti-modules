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
HOLIDAYS; the modules report in Canadian dollars, so these are the Canadian bank holidays. tools/test_sample_dates.py holds the rule."""
from __future__ import annotations

import os
from datetime import date, timedelta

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


def faults(dates: list[str], cut: str) -> list[str]:
    """What is wrong with these sample dates for a release cut on ``cut``, in words; empty when they follow the rule."""
    if not dates:
        return ["there are no sample dates"]
    end = date.fromisoformat(cut)
    out = [f"{d} is not a business day" for d in sorted(set(dates)) if not is_business_day(date.fromisoformat(d))]
    newest = date.fromisoformat(max(dates))
    if newest > end:
        return out + [f"the newest date {newest} is after the cut date {cut}"]
    age = sum(is_business_day(newest + timedelta(days=i)) for i in range(1, (end - newest).days + 1))
    if age > MAX_AGE:
        out.append(f"the newest date {newest} is {age} business days before the cut date {cut} (at most {MAX_AGE})")
    return out
