# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SA-CVA and reduced BA-CVA maths: hand-worked arithmetic (written in each docstring from the OSFI CAR 2027 Chapter 8 parameters) and properties.
OSFI publishes no worked example, so the expected figures are the plain arithmetic of the formulas, spelled out."""
from __future__ import annotations

import random
import sys
from math import exp, sqrt
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from sa_cva import maths  # noqa: E402
from sa_cva.maths import Exposure, Sens  # noqa: E402
from sa_cva.params import Rules  # noqa: E402

RULES = Rules.load()


def ir(bucket, factor, amount, source="CVA", st="DELTA"):
    return Sens("IR", st, bucket, factor, source, amount)


def test_one_factor():
    """USD 5Y, s = 1000, RW 0.74%: WS = 7.4; K_b = sqrt(7.4^2) = 7.4; S_b = 7.4; K = 1 x 7.4 = 7.4."""
    r = maths.sa_cva([ir("USD", "5Y", 1000.0)], RULES)
    assert r.capital == pytest.approx(7.4, rel=1e-12)
    b = r.classes[0].buckets[0]
    assert (b.k_b, b.s_b) == (pytest.approx(7.4), pytest.approx(7.4))


def test_two_correlated_factors():
    """USD 1Y s = 1000 (RW 1.11%, WS 11.1) and 2Y s = 500 (RW 0.93%, WS 4.65), rho(1Y, 2Y) = 0.91:
    K_b^2 = 11.1^2 + 4.65^2 + 2 x 0.91 x 11.1 x 4.65 = 123.21 + 21.6225 + 93.9393 = 238.7718."""
    r = maths.sa_cva([ir("USD", "1Y", 1000.0), ir("USD", "2Y", 500.0)], RULES)
    assert r.capital == pytest.approx(sqrt(238.7718), rel=1e-12)


def test_a_hedge_gives_the_disallowance_term():
    """USD 5Y, CVA s = 1000 and hedge s = 600, RW 0.74%: WS(CVA) 7.4, WS(hedge) 4.44, WS = 2.96;
    K_b^2 = 2.96^2 + 0.01 x 4.44^2 = 8.7616 + 0.197136 = 8.958736."""
    r = maths.sa_cva([ir("USD", "5Y", 1000.0), ir("USD", "5Y", 600.0, "HEDGE")], RULES)
    assert r.capital == pytest.approx(sqrt(8.958736), rel=1e-12)
    f = r.classes[0].buckets[0].factors[0]
    assert (f.ws_cva, f.ws_hdg, f.ws) == (pytest.approx(7.4), pytest.approx(4.44), pytest.approx(2.96))


def test_two_buckets_with_gamma():
    """USD 5Y s = 1000 (WS 7.4) and EUR 5Y s = -500 (WS -3.7): K_1 = 7.4, K_2 = 3.7, S_1 = 7.4, S_2 = -3.7, gamma = 0.5 (para 56):
    K^2 = 7.4^2 + 3.7^2 + 2 x 0.5 x 7.4 x (-3.7) = 54.76 + 13.69 - 27.38 = 41.07."""
    r = maths.sa_cva([ir("USD", "5Y", 1000.0), ir("EUR", "5Y", -500.0)], RULES)
    assert r.capital == pytest.approx(sqrt(41.07), rel=1e-12)


def test_the_cap_on_s_b_is_active():
    """USD 1Y s = 1000 and 30Y s = 1500 (WS 11.1 each, rho 0.31): K_b^2 = 2 x 123.21 + 2 x 0.31 x 123.21 = 322.8102, K_b = 17.9669;
    the sum of WS is 22.2, above K_b, so S_b = K_b. With EUR 5Y s = 1000 (WS 7.4, K 7.4, S 7.4) and gamma 0.5:
    K^2 = 322.8102 + 54.76 + 2 x 0.5 x 17.9669 x 7.4 (the capped S_b, not 22.2)."""
    r = maths.sa_cva([ir("USD", "1Y", 1000.0), ir("USD", "30Y", 1500.0), ir("EUR", "5Y", 1000.0)], RULES)
    kb = sqrt(322.8102)
    usd = [b for b in r.classes[0].buckets if b.bucket == "USD"][0]
    assert usd.sum_ws == pytest.approx(22.2) and usd.s_b == pytest.approx(kb, rel=1e-12)
    assert r.capital == pytest.approx(sqrt(322.8102 + 54.76 + kb * 7.4), rel=1e-12)


def test_other_currencies_use_the_parallel_and_inflation_factors():
    """BRL: PARALLEL s = 1000 and INFL s = 1000, both RW 1.58% (WS 15.8), rho 0.40: K_b^2 = 2 x 15.8^2 + 2 x 0.4 x 15.8^2 = 2.8 x 249.64."""
    r = maths.sa_cva([ir("BRL", "PARALLEL", 1000.0), ir("BRL", "INFL", 1000.0)], RULES)
    assert r.capital == pytest.approx(sqrt(2.8 * 249.64), rel=1e-12)


def test_fx_delta_and_vega_are_separate_classes_that_add():
    """FX EUR delta s = 100 (RW 11%, WS 11 -> K 11); FX EUR vega s = 10 (RW 100%, WS 10 -> K 10): total = 11 + 10 = 21."""
    r = maths.sa_cva([Sens("FX", "DELTA", "EUR", "SPOT", "CVA", 100.0), Sens("FX", "VEGA", "EUR", "VOL", "CVA", 10.0)], RULES)
    assert r.capital == pytest.approx(21.0, rel=1e-12) and [c.capital for c in r.classes] == [pytest.approx(11.0), pytest.approx(10.0)]


def test_counterparty_credit_spread_correlation_is_tenor_name_quality():
    """Bucket 2 (financials), IG, weight 5%: A at 5Y s = 100 (WS 5) and B at 5Y s = 100 (WS 5), different names, same tenor, same quality:
    rho = 1 x 0.5 x 1 = 0.5; K_b^2 = 25 + 25 + 2 x 0.5 x 25 = 75."""
    s = [Sens("CCS", "DELTA", "2", "5Y", "CVA", 100.0, "A", "IG"), Sens("CCS", "DELTA", "2", "5Y", "CVA", 100.0, "B", "IG")]
    assert maths.sa_cva(s, RULES).capital == pytest.approx(sqrt(75.0), rel=1e-12)
    """The same name at 1Y and 5Y, HY: rho = 0.9 x 1 x 1 = 0.9 (weights 12%): WS 12 each, K_b^2 = 144 + 144 + 2 x 0.9 x 144 = 547.2; and one IG one HY entity
    of the same name: rho = 1 x 1 x 0.8."""
    s = [Sens("CCS", "DELTA", "2", "1Y", "CVA", 100.0, "A", "HY_NR"), Sens("CCS", "DELTA", "2", "5Y", "CVA", 100.0, "A", "HY_NR")]
    assert maths.sa_cva(s, RULES).capital == pytest.approx(sqrt(547.2), rel=1e-12)


def test_ccs_buckets_1a_and_1b_share_a_bucket_but_not_a_weight():
    """1A IG weight 0.5% (WS 0.5 at s = 100) and 1B IG weight 1% (WS 1.0 at s = 100) are one bucket 1; different names: rho = 0.5:
    K_b^2 = 0.25 + 1 + 2 x 0.5 x 0.5 = 1.75."""
    s = [Sens("CCS", "DELTA", "1A", "5Y", "CVA", 100.0, "A", "IG"), Sens("CCS", "DELTA", "1B", "5Y", "CVA", 100.0, "B", "IG")]
    r = maths.sa_cva(s, RULES)
    assert len(r.classes[0].buckets) == 1 and r.capital == pytest.approx(sqrt(1.75), rel=1e-12)


def test_ba_cva_two_counterparties():
    """A: sovereign IG (RW 0.5%), EAD 1,000,000, M 1: DF = (1 - e^-0.05) / 0.05; SCVA_A = 0.005/1.4 x 1 x 1e6 x DF.
    B: financial HY (RW 12%), EAD 500,000, M 2: DF = (1 - e^-0.1) / 0.1; SCVA_B = 0.12/1.4 x 2 x 5e5 x DF.
    K_red = sqrt((0.5 (SCVA_A + SCVA_B))^2 + 0.75 (SCVA_A^2 + SCVA_B^2)); capital = 0.65 K_red."""
    a = 0.005 / 1.4 * 1 * 1_000_000 * ((1 - exp(-0.05)) / 0.05)
    b = 0.12 / 1.4 * 2 * 500_000 * ((1 - exp(-0.1)) / 0.1)
    r = maths.ba_cva([Exposure("N1", "A", "SOV", "IG", 1_000_000.0, 1.0), Exposure("N2", "B", "FIN", "HY_NR", 500_000.0, 2.0)], RULES)
    assert [c.scva for c in r.counterparties] == [pytest.approx(a, rel=1e-12), pytest.approx(b, rel=1e-12)]
    assert r.capital == pytest.approx(0.65 * sqrt((0.5 * (a + b)) ** 2 + 0.75 * (a * a + b * b)), rel=1e-12)


def test_ba_cva_one_counterparty_capital_is_ds_times_scva():
    """With one counterparty K_red = SCVA (rho^2 + 1 - rho^2 = 1): capital = 0.65 x SCVA."""
    r = maths.ba_cva([Exposure("N1", "A", "TECH", "IG", 2_000_000.0, 3.0)], RULES)
    assert r.capital == pytest.approx(0.65 * r.counterparties[0].scva, rel=1e-12)


def test_ba_cva_refuses_in_words():
    with pytest.raises(maths.MathsError, match="maturity above 0"):
        maths.ba_cva([Exposure("N1", "A", "FIN", "IG", 1.0, 0.0)], RULES)
    with pytest.raises(maths.MathsError, match="different sector or quality"):
        maths.ba_cva([Exposure("N1", "A", "FIN", "IG", 1.0, 1.0), Exposure("N2", "A", "FIN", "HY_NR", 1.0, 1.0)], RULES)


def rows():
    out = []
    for c, f, v in [("USD", "1Y", 900.0), ("USD", "5Y", -300.0), ("USD", "INFL", 120.0), ("EUR", "2Y", 700.0), ("EUR", "10Y", 250.0), ("JPY", "30Y", -80.0)]:
        out.append(ir(c, f, v))
    out += [ir("USD", "5Y", 200.0, "HEDGE"), ir("EUR", "2Y", 300.0, "HEDGE"), ir("EUR", "5Y", 50.0, "HEDGE")]
    out += [Sens("FX", "DELTA", "EUR", "SPOT", "CVA", 40.0), Sens("FX", "DELTA", "GBP", "SPOT", "CVA", -25.0), ir("USD", "VOL", 15.0, st="VEGA")]
    out += [Sens("CCS", "DELTA", t, f, "CVA", v, n, q) for t, f, v, n, q in
            [("2", "1Y", 30.0, "A", "IG"), ("2", "5Y", 55.0, "A", "IG"), ("3", "3Y", 10.0, "B", "HY_NR"), ("1A", "5Y", 70.0, "C", "IG")]]
    return out


def test_k_is_never_negative_and_the_total_is_the_sum_of_the_classes():
    r = maths.sa_cva(rows(), RULES)
    assert r.capital >= 0 and all(c.capital >= 0 for c in r.classes)
    assert r.capital == pytest.approx(sum(c.capital for c in r.classes), rel=1e-12)


def test_a_full_hedge_of_a_factor_lowers_k():
    base = [ir("USD", "5Y", 1000.0)]
    assert maths.sa_cva(base + [ir("USD", "5Y", 1000.0, "HEDGE")], RULES).capital < maths.sa_cva(base, RULES).capital
    """It does not reach zero: R x WS(hedge)^2 stays, K = sqrt(0.01) x 7.4 = 0.74."""
    assert maths.sa_cva(base + [ir("USD", "5Y", 1000.0, "HEDGE")], RULES).capital == pytest.approx(0.74, rel=1e-12)


@pytest.mark.parametrize("lam", [2.5, 0.001, -3.0])
def test_scaling_every_sensitivity_scales_k_by_the_absolute_factor(lam):
    scaled = [s._replace(amount=s.amount * lam) for s in rows()]
    assert maths.sa_cva(scaled, RULES).capital == pytest.approx(abs(lam) * maths.sa_cva(rows(), RULES).capital, rel=1e-10)


def test_the_order_of_the_rows_does_not_change_k_to_the_last_bit():
    base = maths.sa_cva(rows(), RULES).capital
    rnd = random.Random(7)
    for _ in range(20):
        shuffled = rows()
        rnd.shuffle(shuffled)
        assert maths.sa_cva(shuffled, RULES).capital == base


def test_rows_of_one_factor_add():
    split = [ir("USD", "5Y", 400.0), ir("USD", "5Y", 600.0)]
    assert maths.sa_cva(split, RULES).capital == maths.sa_cva([ir("USD", "5Y", 1000.0)], RULES).capital


def test_unknown_things_are_refused_in_words():
    from sa_cva.params import ParamsError
    with pytest.raises(ParamsError, match="not one of"):
        maths.sa_cva([ir("USD", "7Y", 1.0)], RULES)
    with pytest.raises(maths.MathsError, match="not a class this release"):
        maths.sa_cva([Sens("EQ", "DELTA", "1", "SPOT", "CVA", 1.0)], RULES)
    with pytest.raises(ParamsError, match="no vega"):
        maths.sa_cva([Sens("CCS", "VEGA", "2", "5Y", "CVA", 1.0, "A", "IG")], RULES)
    with pytest.raises(ParamsError, match="bucket 8"):
        maths.sa_cva([Sens("CCS", "DELTA", "8", "5Y", "CVA", 1.0, "A", "IG")], RULES)
