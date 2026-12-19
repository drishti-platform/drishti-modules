# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameter table: every value cites its OSFI CAR 2027 Chapter 8 paragraph, the table covers every bucket and factor the sample uses, and an
unknown or unsourced entry is refused in words."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from sa_cva import params  # noqa: E402
from sa_cva.params import ParamsError, Rules  # noqa: E402

TABLE = yaml.safe_load(params.default_path().read_text(encoding="utf-8"))
RULES = Rules(TABLE)


def test_every_entry_cites_an_osfi_paragraph_and_says_what_it_is():
    for e in TABLE["parameters"]:
        assert e["osfi"].startswith("Ch.8 para "), e["id"]
        assert len(e["note"]) > 20, e["id"]


def test_the_file_names_what_it_leaves_out_and_says_osfi_is_followed():
    assert TABLE["version"] == 1 and "CAR 2027" in TABLE["edition"] and len(TABLE["not_in_this_release"]) >= 4
    m = RULES._e("m_cva")
    assert m["value"] == 1.0 and "1.25" in m["note"] and "OSFI is followed" in m["note"]


def test_the_values_are_the_osfi_ones():
    assert (RULES.m_cva, RULES.hedging_disallowance) == (1.0, 0.01)
    assert [RULES.risk_weight("IR", "DELTA", "USD", f) for f in ("1Y", "2Y", "5Y", "10Y", "30Y", "INFL")] == [0.0111, 0.0093, 0.0074, 0.0074, 0.0074, 0.0111]
    assert RULES.risk_weight("IR", "DELTA", "BRL", "PARALLEL") == 0.0158 and RULES.risk_weight("IR", "VEGA", "BRL", "VOL") == 1.0
    assert RULES.risk_weight("FX", "DELTA", "EUR", "SPOT") == 0.11 and RULES.gamma("FX", "DELTA", "EUR", "GBP") == 0.6 and RULES.gamma("IR", "DELTA", "USD", "EUR") == 0.5
    assert [RULES.ba(k) for k in ("ba_cva_rho", "ba_cva_alpha", "ba_cva_discount_scalar", "ba_cva_discount_rate")] == [0.5, 1.4, 0.65, 0.05]


def test_the_ir_correlation_matrices_are_symmetric_with_a_unit_diagonal():
    for pid in ("ir_delta_major", "ir_delta_other", "ir_vega"):
        m = TABLE_ENTRY(pid)["correlation"]
        n = len(m)
        assert all(m[i][i] == 1.0 and all(m[i][j] == m[j][i] for j in range(n)) for i in range(n)), pid


def TABLE_ENTRY(pid):
    return RULES._e(pid)


def test_the_table_is_complete_for_the_samples_buckets():
    for ccy in ("USD", "EUR", "GBP", "CAD", "JPY"):
        for f in ("1Y", "2Y", "5Y", "10Y", "30Y", "INFL"):
            assert RULES.risk_weight("IR", "DELTA", ccy, f) > 0
    for q in ("IG", "HY_NR"):
        for b in ("1A", "1B", "2", "3", "4", "5", "6", "7"):
            for t in ("0.5Y", "1Y", "3Y", "5Y", "10Y"):
                assert RULES.risk_weight("CCS", "DELTA", b, t, q) > 0
    buckets = [str(i) for i in range(1, 8)]
    assert all(RULES.gamma("CCS", "DELTA", b, c) >= 0 for b in buckets for c in buckets if b != c)
    assert all(RULES.ba_weight(s, q) > 0 for s in ("SOV", "LOCAL", "FIN", "BASIC", "CONSUMER", "TECH", "HEALTH", "OTHER") for q in ("IG", "HY_NR"))


def test_an_unknown_key_an_unknown_entry_and_an_unsourced_entry_are_refused():
    with pytest.raises(ParamsError, match="unknown key"):
        Rules({**TABLE, "surprise": 1})
    with pytest.raises(ParamsError, match="unknown entry"):
        Rules({**TABLE, "parameters": TABLE["parameters"] + [{"id": "made_up", "osfi": "Ch.8 para 1"}]})
    bare = [dict(e) for e in TABLE["parameters"]]
    bare[0].pop("osfi")
    with pytest.raises(ParamsError, match="cites no OSFI"):
        Rules({**TABLE, "parameters": bare})
    with pytest.raises(ParamsError, match="lacks"):
        Rules({**TABLE, "parameters": TABLE["parameters"][1:]})
