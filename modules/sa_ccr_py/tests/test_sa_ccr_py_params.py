# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameter file: every entry cites its OSFI CAR Chapter 7 paragraph (or Basel CRE52, or is marked Drishti's own), the values are those of
Table 2 (para 162), nothing the maths uses is missing, and a what-if changes only the three numbers it may change, inside their limits."""
from __future__ import annotations

import copy
import re
import sys
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
PKG = HERE.parent / "python"
sys.path.insert(0, str(PKG))
from sa_ccr import params as P  # noqa: E402

R = P.Rules.load()
TABLE = P.load_table()


def test_every_entry_cites_its_paragraph_or_is_marked_ours():
    for e in TABLE["parameters"]:
        assert re.match(r"Ch\.7 para \d", str(e.get("osfi", ""))) or str(e.get("basel", "")).startswith("CRE52") or e.get("ours") is True, e["id"]
    assert {e["id"] for e in TABLE["parameters"]} == set(P.KNOWN)


def test_the_supervisory_table_is_osfi_table_2():
    assert (R.alpha, R.floor, R.sd_rate, R.margined_mf) == (1.4, 0.05, 0.05, 1.5)
    assert [R.sf("IR"), R.sf("FX")] == [0.005, 0.04] and (R.sigma("IR"), R.sigma("FX")) == (0.5, 0.15)
    assert [R.sf("CREDIT", s) for s in ("AAA", "AA", "A", "BBB", "BB", "B", "CCC")] == [0.0038, 0.0038, 0.0042, 0.0054, 0.0106, 0.016, 0.06]
    assert (R.sf("CREDIT", "IG", True), R.sf("CREDIT", "SG", True), R.rho("CREDIT", "A"), R.rho("CREDIT", "IG", True)) == (0.0038, 0.0106, 0.5, 0.8)
    assert (R.sf("EQUITY"), R.rho("EQUITY"), R.sigma("EQUITY"), R.sf("EQUITY", "", True), R.rho("EQUITY", "", True)) == (0.32, 0.5, 1.2, 0.2, 0.8)
    assert (R.sf("COMMODITY", "ELECTRICITY"), R.sigma("COMMODITY", "ELECTRICITY"), R.sf("COMMODITY", "OIL_GAS"), R.rho("COMMODITY", "METALS")) == (0.4, 1.5, 0.18, 0.4)
    assert R.commodity_hedging_sets() == ["ENERGY", "METALS", "AGRICULTURAL", "OTHER"]


def test_the_mpor_floors_and_the_buckets():
    assert R.mpor_floor(False, 10, False, 0) == 10 and R.mpor_floor(True, 10, False, 0) == 5
    assert R.mpor_floor(False, 6000, False, 0) == 20 and R.mpor_floor(False, 10, True, 0) == 20 and R.mpor_floor(False, 10, False, 3) == 20
    assert [R.ir_bucket(e) for e in (0.5, 1, 5, 5.01)] == [1, 2, 2, 3] and R.ir_correlations() == (1.4, 1.4, 0.6, True)


def test_the_proxy_words_are_drishti_s_own_and_say_so():
    e = R.e("proxy")
    assert e.get("ours") is True and R.proxy_class("Foreign Exchange") == "FX" and R.proxy_class("Structured") == "EQUITY"
    assert R.proxy_class("Inflation") == "IR" and R.proxy_subclass("CREDIT") == "BBB"


def test_a_what_if_changes_only_what_it_may_inside_its_limits():
    w = R.with_values({"alpha": 1.0, "multiplier_floor": 0.1})
    assert (w.alpha, w.floor, R.alpha) == (1.0, 0.1, 1.4) and w.changed == {"alpha": 1.4, "multiplier_floor": 0.05}
    with pytest.raises(P.ParamsError, match="cannot be changed"):
        R.with_values({"margined_maturity_factor": 2})
    with pytest.raises(P.ParamsError, match="between 1 and 3"):
        R.with_values({"alpha": 4})


@pytest.mark.parametrize("damage, words", [(lambda t: t["parameters"].pop(0), "lacks alpha"),
                                           (lambda t: t["parameters"][0].pop("osfi") and t["parameters"][0].pop("basel"), "cites neither"),
                                           (lambda t: t["parameters"].append({"id": "gamma", "value": 1, "osfi": "Ch.7 para 1"}), "unknown entry"),
                                           (lambda t: t.update(extra=1), "unknown key")])
def test_a_damaged_file_is_refused_in_words(damage, words, tmp_path):
    t = copy.deepcopy(TABLE)
    damage(t)
    p = tmp_path / "p.yaml"
    p.write_text(yaml.safe_dump(t), encoding="utf-8")
    with pytest.raises(P.ParamsError, match=words):
        P.Rules.load(p)
