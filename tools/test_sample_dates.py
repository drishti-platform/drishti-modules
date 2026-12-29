# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The sample data of the Python risk modules is recent at a release: every date a business day, the newest within 5 business days of the cut.
The data is regenerated at the cut (each module's tools/generate_data.py --cut), so the data check runs when DRISHTI_CUT_DATE names the cut."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

import sample_dates

MODULES = Path(__file__).resolve().parent.parent / "modules"
RISK_MODULES = ["sa_cva_py", "sa_ccr_py", "large_exposures_py"]


@pytest.mark.parametrize("module", RISK_MODULES)
def test_the_sample_dates_are_recent_business_days(module):
    cut = sample_dates.cut_date(None)
    if not cut:
        pytest.skip("no release cut: set DRISHTI_CUT_DATE")
    files = (MODULES / module / "data" / "testdata").rglob("*.jsonl.gz")
    dates = [m.group(1) for f in files if (m := re.search(r"\.(\d{4}-\d{2}-\d{2})\.jsonl\.gz$", f.name))]
    assert not sample_dates.faults(dates, cut)


def test_ten_business_days_skip_weekends_and_holidays():
    days = sample_dates.business_days("2027-01-03")                 # a Sunday
    assert len(days) == 10 and days[-1] == "2026-12-31" and "2026-12-25" not in days and "2026-12-28" not in days
    assert not sample_dates.faults(days, "2027-01-03")


def test_the_rule_names_a_weekend_and_an_old_newest_date():
    assert sample_dates.faults(["2026-12-05"], "2026-12-07") == ["2026-12-05 is not a business day"]
    assert not sample_dates.faults(["2026-12-04"], "2026-12-11")                    # 5 business days
    assert "6 business days" in sample_dates.faults(["2026-12-04"], "2026-12-14")[0]
    assert "after the cut" in sample_dates.faults(["2026-12-08"], "2026-12-07")[0]
    with pytest.raises(ValueError, match="no holiday list"):
        sample_dates.business_days("2029-01-05")
