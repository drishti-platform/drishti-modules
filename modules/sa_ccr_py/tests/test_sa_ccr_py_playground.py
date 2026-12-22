# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The Playground's answer: the demo book's figures (the golden the acceptance check and the server test ask), every level the page draws, each
explain step and each parameter with its paragraph, the what-ifs, and the refusals in words. The page only draws this answer."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_ccr import explain, maths, playground as P  # noqa: E402
from sa_ccr.params import Rules  # noqa: E402

R = Rules.load()
GOLDEN = 2_347_926.78


def demo(rules=R):
    terms, book = P.demo_book()
    return P.answer(terms, book, rules, "2026-12-18", "test")


def level(rows, name):
    return [r for r in rows if r["LEVEL"] == name]


def test_the_demo_ead_is_the_golden_and_the_acceptance_check_reads_it():
    rows = demo()
    s = level(rows, "SET")[0]
    assert round(s["EAD"], 2) == GOLDEN and s["MARGINED"] and s["MPOR"] == 14 and not s["CAPPED"] and s["RC"] == 0
    chk = yaml.safe_load((MODULE / "tests" / "sa_ccr_py.acceptance.yaml").read_text(encoding="utf-8"))["acceptance"]["checks"][1]["expect"][0]
    _, _, _, i, j = chk["field"].split(".")
    names = [n for n, _ in P.PLAY_COLUMNS]
    assert rows[int(i)]["LEVEL"] == "SET" and names[int(j)] == "EAD" and chk["equals"] == GOLDEN


def test_every_level_is_there_and_every_row_has_the_columns():
    rows = demo()
    assert {r["LEVEL"] for r in rows} == {"TRADE", "PART", "HEDGING_SET", "ASSET_CLASS", "SET", "STEP", "PARAM"}
    assert len(level(rows, "TRADE")) == 11 and [r["ASSET_CLASS"] for r in level(rows, "ASSET_CLASS")] == ["IR", "FX", "CREDIT", "EQUITY", "COMMODITY"]
    assert all(set(r) == {n for n, _ in P.PLAY_COLUMNS} for r in rows) and len({r["ROW_ID"] for r in rows}) == len(rows)
    assert sum(r["ADDON"] for r in level(rows, "ASSET_CLASS")) == pytest.approx(level(rows, "SET")[0]["ADDON"])


def test_the_steps_end_at_the_ead_and_each_cites_its_paragraph():
    rows = demo()
    steps = level(rows, "STEP")
    assert steps[0]["LABEL"].startswith("Net value") and steps[1]["LABEL"] == "Replacement cost (margined)"
    assert "RC = max(V − C, TH + MTA − NICA, 0)" in steps[1]["FORMULA"] and steps[-1]["LABEL"] == "EAD"
    assert steps[-1]["VALUE"] == pytest.approx(GOLDEN, abs=0.01) and all(s["PARA"].startswith(("Ch.7", "CRE52")) for s in steps)
    assert [s["LABEL"] for s in steps[-4:]] == ["Aggregate add-on", "Multiplier", "PFE", "EAD"]


def test_the_parameters_in_use_cite_their_paragraphs_and_three_are_what_ifs():
    ps = level(demo(), "PARAM")
    assert {p["LABEL"] for p in ps if p["EDITABLE"]} == {"alpha", "multiplier_floor", "supervisory_duration_rate"}
    assert all(p["PARA"] for p in ps) and next(p for p in ps if p["LABEL"] == "alpha")["PARA"].startswith("Ch.7 para 93")


def test_a_what_if_moves_the_figures_and_says_so():
    rows = demo(P.what_if(R, {"alpha": 1.0}))
    assert level(rows, "SET")[0]["EAD"] == pytest.approx(GOLDEN / 1.4, abs=0.01)
    assert "what-if: the file's value is 1.4" in next(p for p in level(rows, "PARAM") if p["LABEL"] == "alpha")["NOTE"]
    with pytest.raises(P.PlaygroundError, match="between 1 and 3"):
        P.what_if(R, {"alpha": 9})


def test_the_book_is_refused_in_words():
    terms, book = P.demo_book()
    with pytest.raises(P.PlaygroundError, match="at most 50"):
        P.answer(terms, book * 5, R)
    with pytest.raises(P.PlaygroundError, match="given twice.*SACCR-D20"):
        P.answer(terms, book + book[:1], R)
    with pytest.raises(P.PlaygroundError, match="no trades"):
        P.answer(terms, [], R)
    with pytest.raises(P.PlaygroundError, match="row 1: NOTIONAL must be a number"):
        P.answer(terms, [{**book[0], "NOTIONAL": "x"}], R)


def test_the_explain_text_reads_the_same_figures():
    terms, book = P.demo_book()
    ns, trades = P.read_book(terms, book)
    r = maths.netting_set_ead(ns, trades, R)
    text = explain.explain_text(r, R)
    assert text.startswith("Netting set NS-DEMO (CP-DEMO), margined: EAD 2,347,927") and "[Ch.7 para 93; CRE52.2]" in text


def test_the_proxy_rows():
    rows = P.proxy_rows([{"id": "A", "asset-class": "Credit", "notional": 1e6}], R, "t")
    assert rows[0]["ASSET_CLASS"] == "CREDIT" and rows[0]["SUBCLASS"] == "BBB" and rows[0]["SCALE"] == pytest.approx(5400.0)
    with pytest.raises(P.PlaygroundError, match="at most 200"):
        P.proxy_rows([{"notional": 1}] * 201, R, "t")


def test_the_answer_carries_the_book_whole_so_the_page_can_send_it_back():
    rows = demo()
    s = level(rows, "SET")[0]
    terms = {k: s[k] for k in P.SET_FIELDS}
    book = [{k: r[k] for k in P.TRADE_FIELDS} for r in level(rows, "TRADE")]
    assert level(P.answer(terms, book, R), "SET")[0]["EAD"] == s["EAD"]
