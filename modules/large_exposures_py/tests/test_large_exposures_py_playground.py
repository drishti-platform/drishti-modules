# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The Playground (its rows, steps, parameters, what-ifs and refusals), the OSFI930-shaped export (its two worksheets, columns, units and the
"Other" line; the CSV and the XLSX) and the page (a declared route, only the declared proxy and params, the module conformance rules, the guide's
anchors for every paragraph it links)."""
from __future__ import annotations

import csv
import io
import re
import sys
import zipfile
from pathlib import Path

import pytest
import yaml

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from large_exposures import engines, explain, osfi930, playground as P, report  # noqa: E402
from large_exposures.params import Rules  # noqa: E402

RULES = Rules.load()
PAGE_DIR = MODULE / "console"
PLUGIN = yaml.safe_load((PAGE_DIR / "plugin.yaml").read_text(encoding="utf-8"))
SCRIPT = PAGE_DIR / "static" / "js" / "drishti_large_exposures_py-le.js"
STYLE = PAGE_DIR / "static" / "css" / "drishti_large_exposures_py-le.css"
TEMPLATE = PAGE_DIR / "pages" / "large_exposures_py_le.html"


class Req:
    def __init__(self, kind, **params):
        self.kind, self.params = kind, params

    def param(self, name):
        return self.params.get(name)


def demo_rows(**kw):
    return P.answer(*P.demo_book(), RULES, **kw)


def test_the_demo_answer_and_the_acceptance_check_read_the_same_cell():
    rows = demo_rows()
    acc = yaml.safe_load((MODULE / "tests" / "large_exposures_py.acceptance.yaml").read_text(encoding="utf-8"))
    exp = next(c for c in acc["acceptance"]["checks"] if "expect" in c)["expect"][0]
    col = int(exp["field"].split(".")[-1])
    assert P.PLAY_COLUMNS[col][0] == "SHARE_OF_TIER1" and rows[0]["SHARE_OF_TIER1"] == pytest.approx(exp["equals"])


def test_every_level_is_there_and_every_row_has_the_columns():
    rows = demo_rows()
    assert {r["LEVEL"] for r in rows} == {"ENTITY", "MEMBER", "EXPOSURE", "STEP", "PARAM", "NOTE"}
    assert all(list(r) == [n for n, _ in P.PLAY_COLUMNS] for r in rows)
    x = {r["EXPOSURE_ID"]: r for r in rows if r["LEVEL"] == "EXPOSURE"}
    assert x["E2"]["CCF"] == 0.4 and x["E2"]["GROSS"] == pytest.approx(40e6) and x["E3"]["CRM_PROVIDER_ID"] == "CP-G"


def test_the_steps_end_at_the_rank_and_each_cites_its_paragraph():
    steps = [r for r in demo_rows() if r["LEVEL"] == "STEP"]
    assert [s["LABEL"] for s in steps] == ["Tier 1 capital", "Why grouped", "Gross exposure", "Credit risk mitigation", "Exposure after mitigation",
                                           "Share of Tier 1", "Reporting threshold", "Limit", "Rank"]
    assert all(s["PARA"].startswith("B-2 ¶") for s in steps) and steps[4]["VALUE"] == pytest.approx(270_333_333.33, abs=0.01)


def test_another_entity_is_explained_when_asked():
    steps = [r for r in demo_rows(entity="CP-P") if r["LEVEL"] == "STEP"]
    assert "Exempt exposures" in [s["LABEL"] for s in steps] and any("14F" in (s["NOTE"] or "") for s in steps)


def test_the_parameters_in_use_cite_their_paragraphs_and_two_are_what_ifs():
    params = [r for r in demo_rows() if r["LEVEL"] == "PARAM"]
    assert all(p["PARA"] for p in params) and {p["LABEL"] for p in params if p["EDITABLE"]} == {"reporting_threshold", "limit_general"}


def test_a_what_if_moves_the_figures_and_says_so():
    rules = P.what_if(RULES, {"limit-general": 0.3})
    rows = demo_rows() and P.answer(*P.demo_book(), rules)
    g = rows[0]
    assert g["LIMIT"] == 0.3 and g["BREACH"] is False
    assert next(r for r in rows if r["ROW_ID"] == "PARAM-limit_general")["NOTE"].startswith("what-if: the file's value is 0.25")
    with pytest.raises(P.PlaygroundError, match="limit_general"):
        P.what_if(RULES, {"limit-general": 2})


@pytest.mark.parametrize("change, words", [
    (lambda c, p, x: (c, p, x + [dict(x[0])]), "LEX-D19"),
    (lambda c, p, x: (c, p, []), "at least one counterparty and one exposure"),
    (lambda c, p, x: (c, p, x * 7), "at most 50"),
    (lambda c, p, x: ({**c, "TIER1": "lots"}, p, x), "LEX-D14"),
    (lambda c, p, x: ({**c, "TIER1": 0}, p, x), "LEX-D16")])
def test_the_book_is_refused_in_words(change, words):
    with pytest.raises(P.PlaygroundError, match=words):
        P.answer(*change(*P.demo_book()), RULES)


def test_the_demo_book_output_comes_back_whole():
    book = engines.LargeExposures().compute(Req("le-demo-book"), None).tables["le-demo-book"].to_pylist()
    cap = {k: v for k, v in next(r for r in book if r["LEVEL"] == "CAPITAL").items() if v is not None and k.isupper() and k not in ("ROW_ID", "LEVEL", "ROW_NO")}
    cps = [{k: v for k, v in r.items() if v is not None and k.isupper() and k not in ("ROW_ID", "LEVEL", "ROW_NO")} for r in book if r["LEVEL"] == "COUNTERPARTY"]
    xs = [{k: v for k, v in r.items() if v is not None and k.isupper() and k not in ("ROW_ID", "LEVEL", "ROW_NO")} for r in book if r["LEVEL"] == "EXPOSURE"]
    again = engines.LargeExposures().compute(Req("le-playground", **{"book-from": "given", "capital": [cap], "counterparties": cps, "exposures": xs}), None)
    assert again.tables["le-playground"].to_pylist()[0]["SHARE_OF_TIER1"] == pytest.approx(demo_rows()[0]["SHARE_OF_TIER1"])


def test_the_explain_text_reads_the_same_figures():
    run = P.compute(*P.read_book(*P.demo_book()), RULES)
    text = explain.explain_text(run, run.entity("GRP-CP-A"), RULES)
    assert "27.03 %" in text and "over its 25.00 % limit by 20,333,333" in text and "(1.25 − 0.25) / (3.25 − 0.25)" in text


# ---- the OSFI930-shaped export -------------------------------------------------------------------------------------------------------------
def osfi():
    run = P.compute(*P.read_book(*P.demo_book()), RULES)
    return report.osfi930_rows(run, "2026-09-30", "test")


def test_the_osfi930_rows_follow_the_returns_two_worksheets():
    rows = osfi()
    con = [r for r in rows if r["SHEET"] == "CONNECTED"]
    ind = [r for r in rows if r["SHEET"] == "INDIVIDUAL"]
    assert [r["COMMON_RISK_NAME"] for r in con] == ["Alder Holdings", "Province of Ontario", "Gamma Bank AG"]          # every reported entity
    assert con[0]["AGGREGATE"] == pytest.approx(270_333.333, abs=0.001) and con[0]["AGGREGATE_PCT"] == pytest.approx(27.033, abs=0.001)
    assert con[0]["TOTAL_BEFORE_CRM"] == pytest.approx(352_000) and con[0]["CRM_SFT"] == pytest.approx(25_000)
    assert con[0]["CONNECTION_TYPE"] == "control and economic interdependence" and con[0]["COMMENTS"].startswith("Breach")
    names = [r["COUNTERPARTY_NAME"] for r in ind]
    assert {"Alder Holdings", "Alder Rail", "Birch Supplies", "Gamma Bank AG", "Province of Ontario"} <= set(names)
    g = next(r for r in ind if r["COUNTERPARTY_NAME"] == "Gamma Bank AG")
    assert g["SIB_INDICATOR"] == 2 and g["CRM_PROVIDER"] == pytest.approx(50_000)
    p = next(r for r in ind if r["COUNTERPARTY_NAME"] == "Province of Ontario")
    assert p["EXEMPT_TOTAL"] == pytest.approx(180_000) and p["AGGREGATE"] == 0
    for r in rows:
        assert r["AGGREGATE"] == pytest.approx(r["TOTAL_BEFORE_CRM"] + r["CRM_PROVIDER"] - r["CRM_SFT"] - r["CRM_OTHER"], abs=1e-6)


def test_small_counterparties_go_to_other():
    """OSFI930 instructions: a member of a reported group below 0.1 % of Tier 1 is not listed alone but summed in the group's "Other"."""
    c, p, x = P.demo_book()
    p = p + [{"COUNTERPARTY_ID": "CP-S1", "NAME": "Small One", "PARENT_ID": "CP-A", "VOTING_SHARE": 0.9},
             {"COUNTERPARTY_ID": "CP-S2", "NAME": "Small Two", "PARENT_ID": "CP-A", "VOTING_SHARE": 0.9}]
    x = x + [{"EXPOSURE_ID": "S1", "COUNTERPARTY_ID": "CP-S1", "EXPOSURE_TYPE": "ON_BALANCE", "AMOUNT": 400_000.0},
             {"EXPOSURE_ID": "S2", "COUNTERPARTY_ID": "CP-S2", "EXPOSURE_TYPE": "ON_BALANCE", "AMOUNT": 300_000.0}]
    run = P.compute(*P.read_book(c, p, x), RULES)
    ind = [r for r in report.osfi930_rows(run, "2026-09-30", "t") if r["SHEET"] == "INDIVIDUAL"]
    other = [r for r in ind if r["COUNTERPARTY_NAME"] == "Other"]
    assert len(other) == 1 and other[0]["AGGREGATE"] == pytest.approx(700) and "Small One" not in [r["COUNTERPARTY_NAME"] for r in ind]


def test_the_csv_and_the_xlsx_carry_the_returns_titles():
    rows = osfi()
    table = list(csv.reader(io.StringIO(osfi930.to_csv(rows, "CONNECTED"))))
    assert table[0][0] == "Common risk name" and "Aggregate exposures subject to large exposures limits" in table[0] and len(table) == 4
    data = osfi930.to_xlsx(rows)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        names = z.namelist()
        book = z.read("xl/workbook.xml").decode()
        sheet = z.read("xl/worksheets/sheet1.xml").decode()
    assert "xl/worksheets/sheet2.xml" in names and "Connected Counterparties" in book and "Individual Counterparties" in book
    assert "Alder Holdings" in sheet and osfi930.to_xlsx(rows) == data                          # the same bytes each time


# ---- the page ------------------------------------------------------------------------------------------------------------------------------
def test_the_page_is_a_declared_route_reached_by_its_word_and_menu():
    route = next(r for r in PLUGIN["routes"] if r["id"] == "concentration")
    assert route == {"id": "concentration", "path": "/concentration", "page": "large_exposures_py_le.html", "function": "LEXP", "title": "Large exposures"}
    assert TEMPLATE.is_file() and any(m.get("route") == "concentration" for m in PLUGIN["menus"])


def test_the_page_asks_only_the_declared_proxy_and_sends_declared_params():
    assert PLUGIN["api"] == {"prefix": "engines", "proxy": ["POST /large-exposures/output", "GET /large-exposures/outputs/{output}"]}
    script = SCRIPT.read_text(encoding="utf-8")
    assert re.findall(r"fetch\(API \+ '([^']+)'", script) == ["large-exposures/output"]
    asked = set(re.findall(r"ask\('((?:large|le)-[a-z0-9-]+)'", script))
    assert asked == {"large-exposures", "le-explain", "le-osfi930", "le-demo-book", "le-playground"}
    outs = yaml.safe_load((MODULE / "engines" / "descriptors" / "large-exposures.engine.yaml").read_text())["outputs"]
    sent = set(re.findall(r"'((?:as|book|reporting|limit)-[a-z-]+)'", script)) | {w for w in ("largest", "entity", "capital", "counterparties", "exposures")
                                                                                   if re.search(r"\b" + w + r":", script)}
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
    assert "drishti-grid" in script and "drishti-chart" in script and "annotations" in script and "colourWhen" in script
    assert "asset('js/drishti_large_exposures_py-le.js')" in template and "asset('css/drishti_large_exposures_py-le.css')" in template
    for words in ("Banking · Concentration · quarter end", "Largest", "≥ 10 % of Tier 1", "OSFI930 file", "Tier 1", "Breaches", "% of Tier 1 · after mitigation",
                  "List size is a setting: 20 by default (OSFI B-2), e.g. 100 for an internal review.", "Members", "Why grouped", "Playground", "Files"):
        assert words in template, words
    for words in ("Over ", "Exempt", "over the ", "Show all ", "Gross exposure", "Credit risk mitigation", "Exposure after mitigation", "reported value"):
        assert words in script, words


def test_every_paragraph_the_page_links_has_an_anchor_in_the_guide():
    guide = (MODULE / "docs" / "GUIDE.md").read_text(encoding="utf-8")
    paras = set()
    for r in demo_rows() + demo_rows(entity="CP-P"):
        paras |= set(re.findall(r"¶(\d+)", r["PARA"] or ""))
    assert paras and all(f'<a id="b2-{p}"></a>' in guide for p in paras), sorted(p for p in paras if f'<a id="b2-{p}"></a>' not in guide)
