# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The maths, checked three ways.

1. **Source: BCBS 279, Annex 4** (The standardised approach for measuring counterparty credit risk exposures, Basel Committee, 2014, revised
   2014-04): its five worked examples, which OSFI CAR Chapter 7 follows paragraph for paragraph. The published figures are rounded to units;
   the module's must round to them (within 1).
2. **Ours** (Drishti's own hand-worked cases S1 to S7, written before the code from the paragraphs alone, each figure to the cent): one of each
   asset class, a negative-value netting set, a margined set with and without disputes, a credit index and a shifted swaption.
3. **The proxy against the Java it replaces**: the exposure what-if's scale SF x d x |delta| equals, bit for bit, what Banking's Java computed
   before the supervisory factors moved into this module (tests/golden/java-proxy-scales.tsv, 486 cases), and the stand-in Banking's tests use."""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))
from sa_ccr import maths as M  # noqa: E402
from sa_ccr.params import Rules  # noqa: E402

R = Rules.load()
T, N = M.Trade, M.NettingSet


def ead(ns, ts, rules=R):
    return M.netting_set_ead(ns, ts, rules)


# ---- 1. source: BCBS 279 Annex 4 --------------------------------------------------------------------------------------------------------
IR = [T("1", "X", "IR", "USD", notional=1e4, end=10, maturity=10, mtm=30),
      T("2", "X", "IR", "USD", direction="SHORT", notional=1e4, end=4, maturity=4, mtm=-20),
      T("3", "X", "IR", "EUR", ttype="OPTION", option_type="PUT", bought_sold="BOUGHT", notional=5e3, start=1, end=11, maturity=11, exercise=1,
        price=.06, strike=.05, mtm=50)]
CR = [T("4", "X", "CREDIT", "", subclass="AA", reference="Firm A", notional=1e4, end=3, maturity=3, mtm=20),
      T("5", "X", "CREDIT", "", subclass="BBB", reference="Firm B", direction="SHORT", notional=1e4, end=6, maturity=6, mtm=-40),
      T("6", "X", "CREDIT", "", subclass="IG", reference="CDX.IG", is_index=True, notional=1e4, end=5, maturity=5, mtm=0)]
CO = [T("7", "X", "COMMODITY", "ENERGY", subclass="OIL_GAS", reference="Crude oil", notional=1e4, maturity=.75, mtm=-50),
      T("8", "X", "COMMODITY", "ENERGY", subclass="OIL_GAS", reference="Crude oil", direction="SHORT", notional=2e4, maturity=2, mtm=-30),
      T("9", "X", "COMMODITY", "METALS", subclass="METALS", reference="Silver", notional=1e4, maturity=5, mtm=100)]
MARGINED = N("X", margined=True, threshold=0, mta=5, nica=150, vm=50, margin_frequency=5)


@pytest.mark.parametrize("name, trades, ns, addon, ead_", [
    ("example 1: interest rate", IR, N("X"), 347, 569),
    ("example 2: credit", CR, N("X"), 282, 381),
    ("example 3: commodity", CO, N("X"), 3_841, 5_406),
    ("example 4: examples 1 and 2 in one netting set", IR + CR, N("X"), 629, 936),
    ("example 5: examples 1 and 3, margined weekly", IR + CO, MARGINED, 1_401, 1_879)])
def test_the_basel_worked_examples(name, trades, ns, addon, ead_):
    r = ead(ns, trades)
    assert r.addon == pytest.approx(addon, abs=1) and r.ead == pytest.approx(ead_, abs=1), name


def test_the_basel_examples_intermediate_figures():
    r1 = ead(N("X"), IR)
    assert r1.trades[2].delta == pytest.approx(-0.27, abs=0.005) and r1.rc == pytest.approx(60)
    assert ead(N("X"), CR).multiplier == pytest.approx(0.965, abs=0.0005)
    r5 = ead(MARGINED, IR + CO)
    assert r5.mpor == 14 and [round(a.addon) for a in r5.classes] == [123, 1_278] and r5.multiplier == pytest.approx(0.958, abs=0.0005)
    assert not r5.capped


# ---- 2. ours: S1 to S7 -----------------------------------------------------------------------------------------------------------------
def test_s1_a_single_swap_and_its_negative_value_twin():
    r = ead(N("S1"), [T("a", "S1", "IR", "USD", notional=1e8, end=5, maturity=5, mtm=1.2e6)])
    assert round(r.addon, 2) == 2_211_992.17 and round(r.ead, 2) == 4_776_789.04
    r = ead(N("S1"), [T("a", "S1", "IR", "USD", notional=1e8, end=5, maturity=5, mtm=-1.2e6)])
    assert round(r.multiplier, 6) == 0.764039 and round(r.ead, 2) == 2_366_066.39


def test_s2_three_maturity_buckets_offset():
    ts = [T("T1", "S2", "IR", "USD", notional=2e8, end=.5, maturity=.5, mtm=-2e6), T("T2", "S2", "IR", "USD", direction="SHORT", notional=1e8, end=3, maturity=3),
          T("T3", "S2", "IR", "USD", notional=5e7, end=10, maturity=10)]
    r = ead(N("S2"), ts)
    assert round(r.classes[0].hedging_sets[0].effective_notional, 2) == 270_359_047.02 and round(r.addon, 2) == 1_351_795.24
    assert round(r.multiplier, 6) == 0.486056 and round(r.ead, 2) == 919_867.23


def test_s3_fx_by_currency_pair():
    ts = [T("F1", "S3", "FX", "EURUSD", notional=55e6, maturity=.75, mtm=8e5), T("F2", "S3", "FX", "EURUSD", direction="SHORT", notional=22e6, maturity=2),
          T("F3", "S3", "FX", "JPYUSD", direction="SHORT", notional=30e6, maturity=1.5)]
    r = ead(N("S3"), ts)
    assert round(r.addon, 2) == 2_225_255.89 and round(r.ead, 2) == 4_235_358.24


def test_s4_a_sold_index_call_and_a_single_stock():
    ts = [T("E1", "S4", "EQUITY", "", reference="SPX", is_index=True, ttype="OPTION", option_type="CALL", bought_sold="SOLD", notional=5e7, maturity=.5,
            exercise=.5, price=5000, strike=5200, mtm=-1.2e6), T("E2", "S4", "EQUITY", "", reference="ACME", notional=3e7, maturity=1)]
    r = ead(N("S4"), ts)
    assert round(r.trades[0].delta, 6) == -0.575819 and round(r.addon, 2) == 8_801_594.48
    assert round(r.multiplier, 6) == 0.934219 and round(r.ead, 2) == 11_511_662.22


def test_s5_margined_capped_at_unmargined_and_disputes_double_the_floor():
    ts = [T("M1", "S5", "IR", "USD", notional=1e8, end=.75, maturity=.75, mtm=3e6), T("M2", "S5", "FX", "EURUSD", notional=4e7, maturity=.25)]
    ns = N("S5", margined=True, threshold=5e6, mta=5e5, nica=1e6, mpor_days=10, margin_frequency=1)
    r = ead(ns, ts)
    assert r.rc == 4.5e6 and round(r.addon, 2) == 590_416.75 and round(r.ead_margined, 2) == 7_126_583.45
    assert round(r.ead_unmargined, 2) == 4_366_243.97 and r.capped and r.ead == r.ead_unmargined
    r = ead(ns._replace(disputes=3), ts)
    assert r.mpor == 20 and round(r.addon, 2) == 834_975.37 and round(r.ead_margined, 2) == 7_468_965.52


def test_s6_credit_index_and_single_name():
    ts = [T("C1", "S6", "CREDIT", "", subclass="IG", reference="CDX", is_index=True, direction="SHORT", notional=1e8, end=5, maturity=5, mtm=5e5),
          T("C2", "S6", "CREDIT", "", subclass="BBB", reference="NAME", notional=4e7, end=3, maturity=3)]
    r = ead(N("S6"), ts)
    assert round(r.addon, 2) == 1_542_387.89 and round(r.ead, 2) == 2_859_343.04


def test_s7_a_swaption_with_a_shift():
    ts = [T("W", "S7", "IR", "USD", ttype="OPTION", option_type="CALL", bought_sold="BOUGHT", notional=1e8, start=1, end=6, maturity=6, exercise=1,
            price=.02, strike=.025, shift=.01, mtm=9e5)]
    r = ead(N("S7"), ts)
    assert round(r.trades[0].delta, 6) == 0.476754 and round(r.addon, 2) == 1_003_144.45 and round(r.ead, 2) == 2_664_402.22


def test_an_empty_netting_set_is_alpha_times_rc_and_the_what_if_values_move_the_figures():
    assert ead(N("E", vm=1e6), []).ead == 0 and ead(N("E", nica=-2e6), []).ead == pytest.approx(1.4 * 2e6)   # collateral posted is owed back
    base = ead(N("S3"), [T("F1", "S3", "FX", "EURUSD", notional=1e7, maturity=1)])
    assert ead(N("S3"), [T("F1", "S3", "FX", "EURUSD", notional=1e7, maturity=1)], R.with_values({"alpha": 1.0})).ead == pytest.approx(base.ead / 1.4)


@pytest.mark.parametrize("change, code", [({"direction": "UP"}, "SACCR-D04"), ({"ttype": "OPTION"}, "SACCR-D01"), ({"asset_class": "RATES"}, "SACCR-D07"),
                                          ({"hedging_set": ""}, "SACCR-D08"), ({"maturity": 0}, "SACCR-D11"), ({"end": 0}, "SACCR-D13")])
def test_a_trade_that_cannot_be_computed_is_refused_naming_it(change, code):
    t = T("BAD", "N1", "IR", "USD", notional=1e6, end=2, maturity=2)._replace(**change)
    with pytest.raises(M.MathsError, match=f"trade BAD of N1.*{code}"):
        ead(N("N1"), [t])


# ---- 3. the proxy against the Java it replaces -------------------------------------------------------------------------------------------
def bits(x: float) -> int:
    return struct.unpack("<q", struct.pack("<d", x))[0]


def test_the_proxy_scale_equals_the_java_it_replaces_bit_for_bit():
    n = 0
    for line in (HERE / "golden" / "java-proxy-scales.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            continue
        c, no, d, m, b, _ = line.split("\t")
        assert bits(M.proxy_scale("x", c, float(no), float(d), float(m), R).scale) == int(b), line
        n += 1
    assert n == 486


def test_the_tck_candidate_and_banking_s_stand_in_agree_with_the_module():
    assert M.proxy_scale("C2", "FX", 100.0, 1.0, 1.0, R).scale == 4.0          # drishti-risk tck/cases/ccr/exposure-outputs-by-hand.yaml
    stand_in = HERE.parents[3] / "drishti-banking" / "modules" / "banking" / "java" / "banking-service" / "src" / "test" / "resources" / "saccr-proxy-standin.json"
    if not stand_in.is_file():
        pytest.skip("drishti-banking is not checked out beside drishti-modules")
    rule = json.loads(stand_in.read_text(encoding="utf-8"))
    for c in rule["checks"]["classes"]:
        word = c.strip().lower()
        cls = next((k[1] for k in rule["keywords"] if k[0] in word), rule["otherwise"])
        for n in rule["checks"]["notionals"]:
            for d in rule["checks"]["deltas"]:
                for life in rule["checks"]["lives"]:
                    dd = abs(n) * (1 - __import__("math").exp(-rule["rate"] * life)) / rule["rate"] if cls == "IR" else abs(n)
                    assert bits(rule["factors"][cls] * dd * abs(d)) == bits(M.proxy_scale("x", c, n, d, life, R).scale), (c, n, d, life)
