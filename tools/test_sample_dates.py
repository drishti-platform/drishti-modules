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

from pathlib import Path

import pytest

import cut_samples
import sample_dates

MODULES = Path(__file__).resolve().parent.parent / "modules"
RISK_MODULES = ["sa_cva_py", "sa_ccr_py", "large_exposures_py"]


@pytest.mark.parametrize("module", RISK_MODULES)
def test_the_sample_dates_are_recent_business_days(module):
    cut = sample_dates.cut_date(None)
    if not cut:
        pytest.skip("no release cut: set DRISHTI_CUT_DATE")
    reporting = sample_dates.quarter_ends(cut) if module == "large_exposures_py" else []
    dates = sample_dates.written(MODULES / module)
    assert set(reporting) <= set(dates) and not sample_dates.faults(dates, cut, reporting)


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


def test_the_quarter_ends_and_the_plan_of_a_cut():
    assert sample_dates.quarter_ends("2027-01-05") == ["2026-09-30", "2026-12-31"]
    assert sample_dates.quarter_ends("2026-09-30") == ["2026-06-30", "2026-09-30"]
    labels = ["2026-12-16", "2026-12-17", "2026-12-18"]
    assert sample_dates.plan(None, labels) == [(d, d) for d in labels]
    days = sample_dates.plan("2027-01-05", labels)
    assert [x[1] for x in days[-3:]] == labels and days[-1][0] == "2027-01-05" and len({x[1] for x in days}) == 10


def test_the_documents_move_with_the_data():
    quarters = cut_samples.moves(["2026-06-30", "2026-09-30"], sorted(sample_dates.business_days("2027-01-05") + ["2026-09-30"]), True)
    assert quarters == {"2026-09-30": "2026-12-31", "2026-06-30": "2026-09-30"}
    assert cut_samples.redate("LEX-20260930-TOTAL on 30 September (2026-06-30)", quarters) == "LEX-20261231-TOTAL on 31 December (2026-09-30)"
