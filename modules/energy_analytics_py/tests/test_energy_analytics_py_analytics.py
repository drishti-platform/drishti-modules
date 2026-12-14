# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Each analytic against small inputs worked by hand (or with numpy in the test, stated)."""
import math
from datetime import date

import numpy as np
import pytest

pl = pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")

from conftest import hub_row, price_rows
from energy_analytics import correlation, duration, loadfit, mix, price_profile, storage, volatility
from energy_analytics.base import Params


def D(s):
    return date.fromisoformat(s)


def hubs(*rows):
    return pl.DataFrame(list(rows))


def test_price_profile_by_hand(frame):
    # 2026-12-02 is a Wednesday; prices 1..24 by hour ending
    prices = frame(price_rows("A", "2026-12-02", [float(i) for i in range(1, 25)]))
    rows = price_profile.compute(prices, hubs(hub_row("A", "AA")), D("2026-12-02"), Params(threshold=20))
    assert len(rows) == 1
    r = rows[0]
    assert r["HOURS"] == 24
    assert r["AVG_PRICE"] == pytest.approx(12.5)                     # 300 / 24
    assert r["PEAK_PRICE"] == pytest.approx(14.5)                    # hours ending 7..22: (7 + 22) / 2
    assert r["OFFPEAK_PRICE"] == pytest.approx(8.5)                  # (1+..+6 + 23 + 24) / 8 = 68 / 8
    assert (r["MIN_PRICE"], r["MAX_PRICE"]) == (1.0, 24.0)
    assert r["HOURS_ABOVE"] == 4 and r["THRESHOLD"] == 20            # 21, 22, 23, 24
    assert r["PRICE_UNIT"] == "$/MWh" and r["PROFILE_ID"] == "PPF-A-20261202-DAY_AHEAD"
    assert r["METHOD"] and "energy.power-price" in r["INPUTS"] and "24 rows" in r["INPUTS"]


def test_price_profile_weekend_has_no_peak(frame):
    rows = price_profile.compute(frame(price_rows("A", "2026-12-06", [10.0] * 24)), hubs(), D("2026-12-06"), Params())   # a Sunday
    assert rows[0]["PEAK_PRICE"] is None and rows[0]["OFFPEAK_PRICE"] == 10.0
    assert rows[0]["PRICE_UNIT"] is None and "not found" in rows[0]["INPUTS"]


def test_price_profile_types_apart(frame):
    r = price_rows("A", "2026-12-02", [10.0] * 24) + price_rows("A", "2026-12-02", [20.0] * 24, "REAL_TIME")
    rows = price_profile.compute(frame(r), hubs(), D("2026-12-02"), Params())
    assert {x["PRICE_TYPE"]: x["AVG_PRICE"] for x in rows} == {"DAY_AHEAD": 10.0, "REAL_TIME": 20.0}


def test_volatility_against_numpy(frame):
    avg = [100.0, 110.0, 99.0, 99.0, 120.0, 108.0]
    r = []
    for i, a in enumerate(avg):
        r += price_rows("A", f"2026-12-0{i + 1}", [a] * 24)
    rows = volatility.compute(frame(r), D("2026-12-06"), Params())
    ch = [math.log(avg[i + 1] / avg[i]) for i in range(5)]
    mean = sum(ch) / 5
    sd = math.sqrt(sum((c - mean) ** 2 for c in ch) / 4)             # sample standard deviation, by hand
    assert len(rows) == 1
    x = rows[0]
    assert x["OBSERVATIONS"] == 5 and x["DAILY_VOLATILITY"] == pytest.approx(sd)
    assert x["VOLATILITY"] == pytest.approx(sd * math.sqrt(365))
    assert x["WINDOW_DAYS"] == 30 and x["WINDOW_FROM"] == D("2026-12-01") and x["WINDOW_TO"] == D("2026-12-06")
    assert "30" in x["METHOD"] and "2026-12-01..2026-12-06" in x["INPUTS"]


def test_volatility_skips_gaps_and_non_positive_days(frame):
    r = []
    for day, a in (("2026-12-01", 100.0), ("2026-12-02", 105.0), ("2026-12-04", 110.0), ("2026-12-05", -5.0), ("2026-12-06", 120.0)):
        r += price_rows("A", day, [a] * 24)
    # only 12-01 -> 12-02 is a change between consecutive days with positive averages: below the minimum, so no row
    assert volatility.compute(frame(r), D("2026-12-06"), Params()) == []
    ch = volatility.log_changes([D("2026-12-01"), D("2026-12-02"), D("2026-12-04")], [100.0, 105.0, 110.0])
    assert ch.tolist() == pytest.approx([math.log(1.05)])


def test_volatility_window_limits_days(frame):
    r = []
    for i in range(1, 11):
        r += price_rows("A", f"2026-12-{i:02d}", [100.0 + (i % 3) * 7] * 24)
    rows = volatility.compute(frame(r), D("2026-12-10"), Params(vol_window=6))
    assert rows[0]["OBSERVATIONS"] == 5 and rows[0]["WINDOW_FROM"] == D("2026-12-05")


def test_correlation_matrix(frame):
    a = [10.0, 12.0, 11.0, 15.0, 14.0, 18.0]
    r = []
    for i, v in enumerate(a):
        day = f"2026-12-0{i + 1}"
        r += price_rows("A", day, [v] * 24) + price_rows("B", day, [2 * v + 1] * 24) + price_rows("C", day, [-v] * 24)
    rows = correlation.compute(frame(r), D("2026-12-06"), Params())
    m = {(x["HUB_A"], x["HUB_B"]): x for x in rows}
    assert len(rows) == 9                                             # every ordered pair, diagonal included
    assert m[("EHUB-A", "EHUB-A")]["CORRELATION"] == pytest.approx(1.0)
    assert m[("EHUB-A", "EHUB-B")]["CORRELATION"] == pytest.approx(1.0)
    assert m[("EHUB-A", "EHUB-C")]["CORRELATION"] == pytest.approx(-1.0)
    assert m[("EHUB-C", "EHUB-A")]["CORRELATION"] == pytest.approx(-1.0)
    assert m[("EHUB-A", "EHUB-B")]["OBSERVATIONS"] == 6
    assert np.corrcoef(a, [-v for v in a])[0, 1] == pytest.approx(-1.0)        # the same figure from numpy


def test_correlation_counts_common_days_only(frame):
    r = []
    for i in range(1, 7):
        r += price_rows("A", f"2026-12-0{i}", [10.0 + i * i] * 24)
    for i in range(3, 7):
        r += price_rows("B", f"2026-12-0{i}", [3.0 * i] * 24)
    rows = correlation.compute(frame(r), D("2026-12-06"), Params(corr_min_obs=4))
    ab = [x for x in rows if (x["HUB_A"], x["HUB_B"]) == ("EHUB-A", "EHUB-B")][0]
    assert ab["OBSERVATIONS"] == 4
    assert ab["CORRELATION"] == pytest.approx(np.corrcoef([10.0 + i * i for i in range(3, 7)], [3.0 * i for i in range(3, 7)])[0, 1])


def test_duration_percentiles(frame):
    r = price_rows("A", "2026-12-03", [float(i) for i in range(0, 25)])            # 25 values 0..24: p95 = 22.8 by numpy's linear rule
    rows = duration.compute(frame(r), D("2026-12-03"), Params())
    assert len(rows) == 21
    by = {x["PERCENTILE"]: x for x in rows}
    assert by[0]["PRICE"] == 0 and by[100]["PRICE"] == 24 and by[50]["PRICE"] == 12
    assert by[95]["PRICE"] == pytest.approx(22.8)                                   # index 0.95 * 24 = 22.8 between 22 and 23 (values equal the index)
    assert by[95]["EXCEEDED_PCT"] == 5 and by[0]["EXCEEDED_PCT"] == 100
    assert all(x["MONTH"] == "2026-12" and x["HOURS"] == 25 for x in rows)
    assert [x["PERCENTILE"] for x in rows] == list(range(0, 101, 5))


def test_mix_share_by_hand():
    gen = pl.DataFrame([{"AREA_ID": "X", "DELIVERY_DATE": "2026-12-03", "HOUR_ENDING": h, "FUEL": f, "GENERATION_MW": mw}
                        for h in (1, 2) for f, mw in (("wind", 150.0), ("gas", 400.0), ("solar", 0.0), ("storage", -100.0))]).with_columns(pl.col("DELIVERY_DATE").str.to_date("%Y-%m-%d"))
    rows = mix.compute(gen, hubs(hub_row("A", "X"), hub_row("B", "X")), D("2026-12-03"), Params())
    by = {r["FUEL"]: r for r in rows}
    assert by["wind"]["GENERATION_MWH"] == 300 and by["gas"]["GENERATION_MWH"] == 800
    assert by["wind"]["AREA_TOTAL_MWH"] == 900                                      # 300 + 800 + 0 - 200
    assert by["wind"]["SHARE_PCT"] == pytest.approx(100 * 300 / 900) and by["storage"]["SHARE_PCT"] == pytest.approx(-100 * 200 / 900)
    assert by["wind"]["AREA_LOW_CARBON_SHARE_PCT"] == pytest.approx(100 * 300 / 900)          # wind + solar(0); gas and storage are not low-carbon
    assert by["wind"]["IS_LOW_CARBON"] and not by["gas"]["IS_LOW_CARBON"]
    assert sum(r["SHARE_PCT"] for r in rows) == pytest.approx(100)
    assert by["gas"]["HUB_IDS"] == "EHUB-A,EHUB-B" and by["gas"]["HOURS"] == 2


def test_load_price_fit_exact_line(frame):
    # price = 0.01 * load + 5 on 48 hours: the fit finds the line
    loads, prices = [], []
    for i, day in enumerate(("2026-12-01", "2026-12-02")):
        for h in range(1, 25):
            mw = 1000.0 + 37.0 * h + 11.0 * i * h * (h % 5)
            loads.append({"AREA_ID": "AA", "DELIVERY_DATE": day, "HOUR_ENDING": h, "LOAD_MW": mw})
            prices.append({"PRICE_ID": f"{day}-{h}", "HUB_ID": "EHUB-A", "DELIVERY_DATE": day, "HOUR_ENDING": h, "PRICE_TYPE": "DAY_AHEAD", "PRICE": 0.01 * mw + 5, "business_date": day})
    rows = loadfit.compute(frame(prices), pl.DataFrame(loads).with_columns(pl.col("DELIVERY_DATE").str.to_date("%Y-%m-%d")), hubs(hub_row("A", "AA")), D("2026-12-02"), Params())
    assert len(rows) == 1
    r = rows[0]
    assert r["SLOPE"] == pytest.approx(0.01) and r["INTERCEPT"] == pytest.approx(5.0) and r["R_SQUARED"] == pytest.approx(1.0)
    assert r["OBSERVATIONS"] == 48 and r["MONTH"] == "2026-12" and r["AREA_ID"] == "AA"
    assert "linregress" in r["METHOD"] and "48 joined hours" in r["INPUTS"]


def test_load_price_fit_needs_enough_hours(frame):
    loads = pl.DataFrame([{"AREA_ID": "AA", "DELIVERY_DATE": "2026-12-01", "HOUR_ENDING": h, "LOAD_MW": 100.0 + h} for h in range(1, 13)]).with_columns(pl.col("DELIVERY_DATE").str.to_date("%Y-%m-%d"))
    assert loadfit.compute(frame(price_rows("A", "2026-12-01", [float(i) for i in range(24)])), loads, hubs(hub_row("A", "AA")), D("2026-12-01"), Params()) == []


def _storage(*reports):
    return pl.DataFrame([{"REGION": "East", "REPORT_DATE": d, "WORKING_GAS_BCF": v, "FIVE_YEAR_MIN_BCF": 250.0, "FIVE_YEAR_MAX_BCF": 320.0, "FIVE_YEAR_AVG_BCF": 285.0,
                          "business_date": d} for d, v in reports]).with_columns(pl.col("REPORT_DATE").str.to_date("%Y-%m-%d"))


def test_storage_band_from_earlier_years():
    # the Thursday of ISO week 49 in 2024, 2025 and 2026; a report in another week of 2025 must not enter the band
    s = _storage(("2024-12-05", 900.0), ("2025-12-04", 1100.0), ("2025-11-27", 5000.0), ("2026-12-03", 1000.0))
    r = storage.compute(s, D("2026-12-06"), Params())[0]
    assert r["ISO_WEEK"] == 49 and r["BAND_YEARS"] == 2
    assert (r["BAND_MIN_BCF"], r["BAND_MAX_BCF"], r["BAND_AVG_BCF"]) == (900.0, 1100.0, 1000.0)
    assert r["POSITION"] == "WITHIN" and r["VS_BAND_AVG_BCF"] == 0 and r["VS_BAND_AVG_PCT"] == 0
    assert r["AGENCY_AVG_BCF"] == 285.0 and r["AGENCY_POSITION"] == "ABOVE"         # 1000 is above the agency's 250..320 (a different series in this test)
    assert "INPUTS" in r and "gas-storage" in r["INPUTS"]


def test_storage_band_above_below_and_no_band():
    s = _storage(("2024-12-05", 900.0), ("2025-12-04", 1100.0), ("2026-12-03", 1200.0))
    assert storage.compute(s, D("2026-12-06"), Params())[0]["POSITION"] == "ABOVE"
    s = _storage(("2024-12-05", 900.0), ("2025-12-04", 1100.0), ("2026-12-03", 800.0))
    assert storage.compute(s, D("2026-12-06"), Params())[0]["POSITION"] == "BELOW"
    s = _storage(("2026-12-03", 800.0))
    r = storage.compute(s, D("2026-12-06"), Params())[0]
    assert r["POSITION"] == "NO_BAND" and r["BAND_YEARS"] == 0 and r["BAND_AVG_BCF"] is None


def test_storage_band_ignores_old_reports_and_limits_years():
    s = _storage(("2026-11-19", 700.0), ("2019-12-05", 1.0), ("2024-12-05", 900.0), ("2026-12-03", 1000.0))
    r = storage.compute(s, D("2026-12-06"), Params(band_years=3))
    assert len(r) == 1 and r[0]["REPORT_DATE"] == D("2026-12-03")     # only the latest report within 7 days
    assert r[0]["BAND_YEARS"] == 1 and r[0]["BAND_MIN_BCF"] == 900.0  # 2019 is outside the 3 earlier years
