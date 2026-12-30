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


def test_the_book_output_gives_the_demo_book_and_it_comes_back_whole():
    """The page edits the rows saccr-book gives (the demo book, or a netting set of the lake) and sends them back as the book."""
    terms, trades = P.demo_book()
    rows = P.book_rows(terms, trades, "", "demo")
    s = [r for r in rows if r["LEVEL"] == "SET"][0]
    back_terms = {k: s[k] for k in P.SET_FIELDS if s[k] is not None}
    back_book = [{k: r[k] for k in P.TRADE_FIELDS if r[k] is not None} for r in rows if r["LEVEL"] == "TRADE"]
    assert level(P.answer(back_terms, back_book, R), "SET")[0]["EAD"] == level(demo(), "SET")[0]["EAD"]
    assert len(P.COLUMNS[P.OUTPUT]) <= 60 and all(len(c) <= 60 for c in P.COLUMNS.values())   # the host reserves 4 MB a column (256 MB: 64)


# ---- the page --------------------------------------------------------------------------------------------------------------------------
import re  # noqa: E402

import yaml  # noqa: E402

PAGE_DIR = Path(__file__).resolve().parent.parent / "console"
PLUGIN = yaml.safe_load((PAGE_DIR / "plugin.yaml").read_text(encoding="utf-8"))
SCRIPT = PAGE_DIR / "static" / "js" / "drishti_sa_ccr_py-saccr.js"
STYLE = PAGE_DIR / "static" / "css" / "drishti_sa_ccr_py-saccr.css"
TEMPLATE = PAGE_DIR / "pages" / "sa_ccr_py_saccr.html"


def test_the_page_is_a_declared_route_reached_by_its_word_and_menu():
    route = next(r for r in PLUGIN["routes"] if r["id"] == "capital")
    assert route == {"id": "capital", "path": "/capital", "page": "sa_ccr_py_saccr.html", "function": "CCRPLAY", "title": "SA-CCR", "playground": ["SACCR", "CCR"]}
    assert TEMPLATE.is_file() and any(m.get("route") == "capital" for m in PLUGIN["menus"])
    assert len({r["id"] for r in PLUGIN["routes"]}) == len(PLUGIN["routes"])


def test_the_page_asks_only_the_declared_proxy_and_sends_declared_params():
    assert PLUGIN["api"] == {"prefix": "engines", "proxy": ["POST /sa-ccr/output", "GET /sa-ccr/outputs/{output}"]}
    script = SCRIPT.read_text(encoding="utf-8")
    assert re.findall(r"fetch\(API \+ '([^']+)'", script) == ["sa-ccr/output"]
    asked = {o for pair in re.findall(r"ask\((?:ns \? )?'(saccr-[a-z-]+)'(?: : '(saccr-[a-z-]+)')?", script) for o in pair if o}
    assert asked == {"saccr-ead", "saccr-explain", "saccr-book", "saccr-demo-book", "saccr-playground"}
    outs = yaml.safe_load((PAGE_DIR.parent / "engines" / "descriptors" / "sa-ccr.engine.yaml").read_text())["outputs"]
    sent = set(re.findall(r"'((?:as|netting|book|multiplier|supervisory)-[a-z-]+|alpha|terms|book)'", script)) - asked
    assert sent <= set().union(*(set(outs[o].get("params", {})) for o in asked)), sent


def test_the_page_passes_the_module_conformance_rules():
    template, script = TEMPLATE.read_text(encoding="utf-8"), SCRIPT.read_text(encoding="utf-8")
    css = re.sub(r"var\([^)]*\)", "var()", re.sub(r"/\*.*?\*/", "", STYLE.read_text(encoding="utf-8"), flags=re.S))
    assert '{% extends "kernel/page.html" %}' in template and not re.search(r"<(table|canvas|svg)\b", template, re.I)
    assert not re.search(r"(?:import\s[^'\"]*?from\s*|import\s*\(?\s*)['\"]([^'\"]+)['\"]", script)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\s*\(|!important|:\s*[^;{}]*\b(?:red|green|blue|black|white|gray|grey|orange|yellow|purple|pink|brown|navy|teal|silver)\b",
                         css, re.I)
    for f in (template, script):
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>\s*\S", f, re.I)
        assert not re.search(r"\son[a-z]+\s*=|javascript:|\beval\s*\(|new\s+Function\s*\(|(?:src|href)\s*=\s*['\"]?https?://", f, re.I)
    for f in (PAGE_DIR / "static").rglob("*"):
        assert f.is_dir() or f.name.startswith("drishti_"), f
    assert "drishti-grid" in script and "drishti-chart" in script and "Math.sqrt" not in script and "Math.exp" not in script
    assert "asset('js/drishti_sa_ccr_py-saccr.js')" in template and "asset('css/drishti_sa_ccr_py-saccr.css')" in template
    for words in ("Banking · Counterparty credit", "Capital", "Playground", "Explain", "Files", "Replacement cost", "Add-ons by asset class",
                  "Largest netting sets", "EAD = 1.4 × (RC + PFE) · ", "OSFI CAR ch. 7", "Open in playground", "Interest rate hedging sets"):
        assert words in template, words


def test_every_paragraph_the_page_links_has_an_anchor_in_the_guide():
    guide = (PAGE_DIR.parent / "docs" / "GUIDE.md").read_text(encoding="utf-8")
    from sa_ccr import explain as ex
    for para_ in ex.PARA.values():
        m = re.search(r"para (\d+)", para_)
        if m:
            assert f'<a id="para-{m.group(1)}"></a>' in guide, para_
    assert '<a id="para-93"></a>' in guide
