# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The SA-CVA Playground: the engines' Playground outputs on the demo book equal the module's maths (the figures the mock-ups and the tutorial show),
an edited book, the lake's netting set and a what-if are computed on the engine, every refusal names its row in words, the explain ladder's numbers
are the maths' own, and the page's pieces (route, word, proxy, template, script) are declared where the console reads them."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import pyarrow as pa
import pytest
import yaml

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402
SAMPLE_DAY = sample_dates.written(MODULE)[-3]
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import cli, engines, explain, maths, playground  # noqa: E402
from sa_cva.params import ParamsError, Rules  # noqa: E402

RULES = Rules.load()
DESCRIPTORS = MODULE / "engines" / "descriptors"


class Req:
    """The worker's request as the engine reads it: the output asked (``kind``) and the parameters."""

    def __init__(self, kind, **p):
        self.kind, self.p = kind, p

    def param(self, name, default=None):
        return self.p.get(name, default)


def In(tmp_path, tables):
    """The host's hand-over as the SDK reads it: each input table as a table file under the scratch folder."""
    from drishti_engine_python import frames
    from drishti_engine_python.contract import Inputs as SdkInputs
    files = {}
    for kind, rs in tables.items():
        (tmp_path / "in").mkdir(exist_ok=True)
        t = pa.Table.from_pylist(rs)
        frames.write_file(t, tmp_path / "in" / f"{kind}.arrows")
        files[kind] = f"in/{kind}.arrows"
    return SdkInputs(str(tmp_path), files)


def play(tmp_path=None, tables=None, **p):
    res = engines.SaCva().compute(Req("sacva-playground", **p), In(tmp_path, tables or {}), None)
    return res.tables["sacva-playground"].to_pylist(), res


def of(rows, level):
    return [r for r in rows if r["LEVEL"] == level]


def total(rows):
    return of(rows, "TOTAL")[0]


# ---- the demo book: the figures of the mock-ups, the tutorial and the acceptance check -----------------------------------------------------
def test_the_demo_book_is_25_rows_and_5_netting_sets_from_its_one_home():
    assert len(playground.demo_book()) == 25 and sum(1 for r in playground.demo_book() if r["SENS_SOURCE"] == "HEDGE") == 8
    assert [e["NETTING_SET_ID"] for e in playground.demo_exposures()] == ["NS-A1", "NS-B1", "NS-C1", "NS-D1", "NS-X1"]
    assert playground.book_path() == MODULE / "python" / "sa_cva" / "playground-book.yaml"


def test_the_engine_answers_the_demo_book_as_the_maths_does():
    rows, res = play(**{"book-from": "demo"})
    sens = playground.sens_of_book(playground.demo_book(), RULES)
    sa = maths.sa_cva(sens, RULES)
    unhedged = maths.sa_cva([s for s in sens if s.source == "CVA"], RULES)
    t = total(rows)
    assert t["CAPITAL"] == sa.capital and round(t["CAPITAL"], 2) == 59698.15
    assert t["CAPITAL_UNHEDGED"] == unhedged.capital and round(t["CAPITAL_UNHEDGED"], 2) == 93987.46
    assert round(t["HEDGE_SAVES"], 2) == 34289.31 and round(t["SHARE"], 3) == 0.365
    assert (t["BUCKETS_CAPPED"], t["BUCKETS"], t["M_CVA"]) == (4, 9, 1.0)
    assert res.meta["capital"] == sa.capital and res.meta["capped"] == 4
    assert [(b["RISK_CLASS"], b["SENS_TYPE"], b["BUCKET"]) for b in of(rows, "BUCKET") if b["CAPPED"]] == [
        ("CCS", "DELTA", "2"), ("CCS", "DELTA", "3"), ("IR", "DELTA", "EUR"), ("IR", "DELTA", "USD")]
    classes = {(c["RISK_CLASS"], c["SENS_TYPE"]): round(c["CAPITAL"], 2) for c in of(rows, "CLASS")}
    assert classes == {("IR", "DELTA"): 1856.05, ("IR", "VEGA"): 14022.84, ("FX", "DELTA"): 16552.72, ("FX", "VEGA"): 25044.96, ("CCS", "DELTA"): 2221.59}
    assert [c.capital for c in sa.classes] == [c["CAPITAL"] for c in of(rows, "CLASS")]
    assert t["source"] == "sa_cva_py 0.2.0: demo book CVA-DEMO" and t["PARAMS_VERSION"] == RULES.version


def test_the_bacva_beside_it_and_the_ratio():
    sa = total(play(**{"book-from": "demo"})[0])["CAPITAL"]
    res = engines.BaCva().compute(Req("bacva-playground", **{"book-from": "demo", "sacva-total": sa}), In(None, {}), None)
    rows = res.tables["bacva-playground"].to_pylist()
    ba = maths.ba_cva([maths.Exposure(*e.values()) for e in playground.demo_exposures()], RULES)
    t = total(rows)
    assert t["CAPITAL"] == ba.capital and round(t["CAPITAL"], 2) == 124201.86 and round(t["RATIO"], 2) == 0.48
    assert [r["SCVA"] for r in of(rows, "COUNTERPARTY")] == [c.scva for c in ba.counterparties]
    assert "SA-CVA is 0.48 × BA-CVA" in t["FORMULA"] and len(of(rows, "ROW")) == 5


def test_every_grid_row_comes_back_with_its_weight_and_weighted_sensitivity():
    rows, _ = play(**{"book-from": "demo"})
    grid = of(rows, "ROW")
    assert [r["ROW_NO"] for r in grid] == list(range(1, 26))
    usd5 = grid[4]
    assert (usd5["SENS_SOURCE"], usd5["RW"], round(usd5["WS"], 2)) == ("HEDGE", 0.0074, -518.0)
    jpy = grid[14]
    assert (jpy["SENSITIVITY"], round(jpy["WS"], 2)) == (-150000.0, -16500.0)


def test_the_hedge_panel_numbers_are_the_bucket_terms():
    rows, _ = play(**{"book-from": "demo"})
    usd = next(b for b in of(rows, "BUCKET") if (b["RISK_CLASS"], b["SENS_TYPE"], b["BUCKET"]) == ("IR", "DELTA", "USD"))
    assert round(usd["R_TERM"], 2) == 4052.24 and round(usd["K_B_NO_R"], 2) == 1491.44 and round(usd["K_B"], 2) == 1492.80
    assert round(usd["WS"], 2) == 1621.50 and usd["S_B"] == usd["K_B"] and usd["CAPPED"] is True
    own, cross, hedge = maths.bucket_parts(next(b for c in maths.sa_cva(playground.sens_of_book(playground.demo_book(), RULES), RULES).classes
                                                for b in c.buckets if b.bucket == "USD" and b.sens_type == "DELTA").factors, RULES)
    assert usd["R_TERM"] == hedge and usd["SUM_KB2"] == own and usd["CROSS"] == cross


def test_the_class_waterfall_adds_up_to_the_class_capital():
    rows, _ = play(**{"book-from": "demo"})
    ir = next(c for c in of(rows, "CLASS") if (c["RISK_CLASS"], c["SENS_TYPE"]) == ("IR", "DELTA"))
    assert round(ir["ROOT_OWN"], 2) == 1556.44 and round(ir["GAMMA_ADDS"], 2) == 299.61 and ir["M_ADDS"] == 0.0 and ir["GAMMA"] == 0.5
    assert ir["ROOT_OWN"] + ir["GAMMA_ADDS"] + ir["M_ADDS"] == pytest.approx(ir["CAPITAL"], rel=1e-15)
    assert round(ir["SUM_KB2"], 2) == 2422504.68 and round(ir["CROSS"], 2) == 1022416.70
    ccs = next(c for c in of(rows, "CLASS") if c["RISK_CLASS"] == "CCS")
    assert ccs["GAMMA"] is None and ccs["BUCKETS_CAPPED"] == 2


def test_the_explain_ladder_is_the_maths_in_words():
    rows, _ = play(**{"book-from": "demo"})
    steps = [s for s in of(rows, "STEP") if (s["RISK_CLASS"], s["SENS_TYPE"], s["BUCKET"]) == ("IR", "DELTA", "USD")]
    assert [s["ROW_NO"] for s in steps] == [1, 2, 3] and [s["LABEL"] for s in steps] == ["Weight each factor", "Bucket capital K_b", "Cap the bucket sum S_b"]
    assert "√( 683,284.25 + 1,541,114.38 + 0.01 × 405,224.00 ) = √( 2,228,450.87 ) = 1,492.80" in steps[1]["FORMULA"]
    assert steps[1]["PARA"] == "Ch.8 para 54(1); Ch.8 para 57, Tables 3 and 4" and "the R term adds 4,052.24" in steps[1]["NOTE"]
    assert steps[2]["FORMULA"].endswith("min( 1,492.80, 1,621.50 ) ) = 1,492.80") and steps[2]["NOTE"].startswith("cap active")
    cls = next(s for s in of(rows, "STEP") if s["ROW_NO"] == 4 and (s["RISK_CLASS"], s["SENS_TYPE"]) == ("IR", "DELTA"))
    assert "= 1 × √( 2,422,504.68 + 1,022,416.70 ) = 1,856.05" in cls["FORMULA"] and cls["PARA"] == "Ch.8 para 55-56; Ch.8 para 41-42"
    fx = next(s for s in of(rows, "STEP") if s["ROW_NO"] == 4 and (s["RISK_CLASS"], s["SENS_TYPE"]) == ("FX", "DELTA"))
    assert "√( 666,032,400.00 − 392,040,000.00 )" in fx["FORMULA"]
    tot = next(s for s in of(rows, "STEP") if s["ROW_NO"] == 5)
    assert tot["FORMULA"].endswith("= 59,698.15") and "the hedges save 34,289.31 (36.5%)" in tot["NOTE"] and tot["PARA"] == "Ch.8 para 43-44, 46"
    for s in of(rows, "STEP"):                                   # every step's value is a figure the answer holds elsewhere
        assert s["VALUE"] is not None and s["PARA"].startswith("Ch.8 para")
    factors = [f for f in of(rows, "FACTOR") if (f["RISK_CLASS"], f["SENS_TYPE"], f["BUCKET"]) == ("IR", "DELTA", "USD")]
    assert [f["RISK_FACTOR"] for f in factors] == ["10Y", "1Y", "2Y", "5Y"]
    assert factors[3]["FORMULA"] == "WS = 0.74% × (CVA 120,000.00 − hedge 70,000.00) = 370.00" and factors[3]["WS"] == pytest.approx(370.0, rel=1e-15)
    pairs = [p for p in of(rows, "PAIR") if (p["RISK_CLASS"], p["SENS_TYPE"], p["BUCKET"]) == ("IR", "DELTA", "USD")]
    assert len(pairs) == 6 and pairs[0]["LABEL"] == "10Y × 1Y" and pairs[0]["RHO"] == 0.55


def test_the_explain_module_follows_one_bucket_class_and_total():
    sa = maths.sa_cva(playground.sens_of_book(playground.demo_book(), RULES), RULES)
    ir = next(c for c in sa.classes if (c.risk_class, c.sens_type) == ("IR", "DELTA"))
    e = explain.explain_class(ir, RULES)
    assert e["capital"] == ir.capital and e["capped"] == 2 and [b["bucket"] for b in e["buckets"]] == ["CHF", "EUR", "USD"]
    t = explain.explain_total(sa)
    assert t["capital"] == sa.capital and "unhedged" not in t and len(t["classes"]) == 5


def test_every_parameter_in_use_cites_its_osfi_paragraph_and_four_are_what_ifs():
    rows, _ = play(**{"book-from": "demo"})
    ps = {p["LABEL"]: p for p in of(rows, "PARAM")}
    assert set(ps) == {"m_cva", "hedging_disallowance_r", "ir_gamma", "fx_gamma", "ir_delta_major", "ir_delta_other", "ir_vega", "fx_delta", "fx_vega",
                       "ccs_delta_risk_weight", "ccs_delta_gamma", "ccs_delta_rho", "ccs_delta_tenors"}
    assert all(p["PARA"] == RULES.entries[k]["osfi"] and p["PARA"].startswith("Ch.8 para") for k, p in ps.items())
    assert {k for k, p in ps.items() if p["EDITABLE"]} == {"m_cva", "hedging_disallowance_r", "ir_gamma", "fx_gamma"}
    assert ps["ccs_delta_gamma"]["FORMULA"] == "2-3: 0.05" and ps["ccs_delta_risk_weight"]["FORMULA"] == "bucket 2 IG: 5.00%, bucket 3 IG: 3.00%"
    assert "bucket 8" in total(rows)["NOTE"]


# ---- an edited book, a what-if, the lake -------------------------------------------------------------------------------------------------------
def test_an_edited_book_is_computed_on_the_engine_and_the_cap_bites():
    book = playground.demo_book()
    rows, _ = play(**{"book-from": "given", "book": book})
    assert not next(b for b in of(rows, "BUCKET") if b["BUCKET"] == "CHF")["CAPPED"]          # one factor: Σ WS is K_b, no cap
    book[9]["SENSITIVITY"] = 400000.0                        # the tutorial's edit: CHF parallel up, and a second CHF factor of the same sign
    book.append({"RISK_CLASS": "IR", "SENS_TYPE": "DELTA", "BUCKET": "CHF", "RISK_FACTOR": "INFL", "SENS_SOURCE": "CVA", "SENSITIVITY": 300000.0})
    rows, _ = play(**{"book-from": "given", "book": book})
    chf = next(b for b in of(rows, "BUCKET") if b["BUCKET"] == "CHF")
    assert chf["CAPPED"] is True and chf["S_B"] == chf["K_B"] and total(rows)["BUCKETS_CAPPED"] == 5
    assert round(chf["WS"], 2) == 11060.0 and round(chf["K_B"], 2) == 9293.84 and round(total(rows)["CAPITAL"], 2) == 68148.39
    assert total(rows)["CAPITAL"] == maths.sa_cva(playground.sens_of_book(book, RULES), RULES).capital
    assert len(of(rows, "ROW")) == 26 and total(rows)["source"] == "sa_cva_py 0.2.0: the rows given"


def test_a_what_if_changes_the_parameter_and_says_so():
    rows, _ = play(**{"book-from": "demo", "m-cva": 1.25, "ir-gamma": 0.25})
    base = total(play(**{"book-from": "demo"})[0])["CAPITAL"]
    rules = RULES.with_values({"m_cva": 1.25, "ir_gamma": 0.25})
    assert total(rows)["CAPITAL"] == maths.sa_cva(playground.sens_of_book(playground.demo_book(), RULES), rules).capital != base
    ps = {p["LABEL"]: p for p in of(rows, "PARAM")}
    assert ps["m_cva"]["VALUE"] == 1.25 and ps["m_cva"]["NOTE"].startswith("what-if: the file's value is 1.")
    assert ps["ir_gamma"]["FORMULA"] == "0.25" and not ps["fx_gamma"]["NOTE"].startswith("what-if")
    with pytest.raises(engines.ComputeError, match="m_cva must be between 0 and 10"):
        play(**{"book-from": "demo", "m-cva": 11})
    with pytest.raises(ParamsError, match="cannot be changed"):
        RULES.with_values({"ir_delta_major": 1})


def test_one_netting_set_is_loaded_from_the_lake(tmp_path):
    def s(i, ns, day, rc, st, b, f, src, amt, **x):
        return {"SENS_ID": f"S{i:03d}", "business_date": day, "COUNTERPARTY_ID": "CP1", "NETTING_SET_ID": ns, "RISK_CLASS": rc, "SENS_TYPE": st, "BUCKET": b,
                "RISK_FACTOR": f, "SENS_SOURCE": src, "SENSITIVITY": amt, "REFERENCE_NAME": x.get("name"), "CREDIT_QUALITY": x.get("q")}
    lake = [s(1, "NS-1", "2026-12-04", "IR", "DELTA", "USD", "5Y", "CVA", 1000.0), s(2, "NS-1", "2026-12-04", "IR", "DELTA", "USD", "5Y", "HEDGE", 500.0),
            s(3, "NS-2", "2026-12-04", "IR", "DELTA", "EUR", "5Y", "CVA", 9.0), s(4, "NS-1", "2026-12-05", "CCS", "DELTA", "2", "5Y", "CVA", 100.0, q="IG"),
            s(5, "NS-1", "2026-12-03", "FX", "DELTA", "EUR", "SPOT", "CVA", 5.0)]
    def ask(tables, **p):
        res = engines.SaCva().compute(Req("sacva-book", **p), In(tmp_path, tables), None)
        return res.tables["sacva-book"].to_pylist()
    book = ask({"cva-sensitivities": lake}, **{"netting-set": "NS-1", "as-of": "2026-12-04"})
    assert [(r["ROW_NO"], r["SENS_SOURCE"], r["SENSITIVITY"]) for r in book] == [(1, "CVA", 1000.0), (2, "HEDGE", 500.0)]
    assert {r["business_date"] for r in book} == {"2026-12-04"} and book[0]["source"] == "sa_cva_py 0.2.0: netting set NS-1 of 2026-12-04 from the lake"
    given = [{playground.field(k): r[k] for k in playground.BOOK_FIELDS if r[k] is not None} for r in book]    # as the page sends the grid back
    rows, _ = play(**{"book-from": "given", "book": given, "as-of": "2026-12-04"})
    assert [r["SENSITIVITY"] for r in of(rows, "ROW")] == [1000.0, 500.0] and total(rows)["business_date"] == "2026-12-04"
    assert total(rows)["CAPITAL"] == pytest.approx(3.7184539798147296, rel=1e-15) and total(rows)["CAPITAL_UNHEDGED"] == pytest.approx(7.4, rel=1e-15)
    latest = ask({"cva-sensitivities": lake}, **{"netting-set": "NS-1"})
    assert [(r["RISK_CLASS"], r["REFERENCE_NAME"], r["business_date"]) for r in latest] == [("CCS", "CP1", "2026-12-05")]   # the latest date; the name falls back to the counterparty
    with pytest.raises(engines.ComputeError, match="name the netting set"):
        ask({"cva-sensitivities": lake})
    with pytest.raises(engines.ComputeError, match="no sensitivities of netting set NS-9 on 2026-12-04"):
        ask({"cva-sensitivities": lake}, **{"netting-set": "NS-9", "as-of": "2026-12-04"})
    with pytest.raises(engines.ComputeError, match="sacva-book reads the table cva-sensitivities, which is not there"):
        ask({}, **{"netting-set": "NS-1"})
    expo = [{"EXPOSURE_ID": f"E{i}", "NETTING_SET_ID": ns, "COUNTERPARTY_ID": "CP1", "SECTOR": "FIN", "CREDIT_QUALITY": "IG", "EAD": 100.0 * i,
             "EFFECTIVE_MATURITY": 1.0, "business_date": "2026-12-04"} for i, ns in ((1, "NS-1"), (2, "NS-2"))]
    one = engines.BaCva().compute(Req("bacva-book", **{"netting-set": "NS-2"}), In(tmp_path, {"cva-exposures": expo}), None).tables["bacva-book"].to_pylist()
    every = engines.BaCva().compute(Req("bacva-book"), In(tmp_path, {"cva-exposures": expo}), None).tables["bacva-book"].to_pylist()
    assert [(r["NETTING_SET_ID"], r["EAD"]) for r in one] == [("NS-2", 200.0)] and [r["NETTING_SET_ID"] for r in every] == ["NS-1", "NS-2"]
    big = [s(i, "NS-B", "2026-12-04", "IR", "DELTA", "USD", "5Y", "CVA", 1.0) for i in range(51)]
    with pytest.raises(engines.ComputeError, match="netting set NS-B has 51 sensitivities on 2026-12-04; the Playground holds at most 50"):
        ask({"cva-sensitivities": big}, **{"netting-set": "NS-B"})


def test_the_lake_data_has_a_netting_set_for_the_tutorial():
    import gzip
    day = "2026-12-04"
    data = MODULE / "data" / "testdata" / "sa_cva_py"
    lake = [json.loads(x) for x in gzip.open(data / "cva-sensitivities" / f"cva-sensitivities.{day}.jsonl.gz", "rt")]
    book, used = playground.book_of_lake(lake, day, "NS-003")
    rows = playground.sacva_answer(book, RULES, used)
    t = total(rows)
    assert len(book) == 23 and sum(1 for r in book if r["SENS_SOURCE"] == "HEDGE") == 4 and (t["BUCKETS_CAPPED"], t["BUCKETS"]) == (4, 7)
    assert {(c["RISK_CLASS"], c["SENS_TYPE"]) for c in of(rows, "CLASS")} == {("IR", "DELTA"), ("IR", "VEGA"), ("FX", "DELTA"), ("FX", "VEGA"), ("CCS", "DELTA")}
    expo = [json.loads(x) for x in gzip.open(data / "cva-exposures" / f"cva-exposures.{day}.jsonl.gz", "rt")]
    assert [e["NETTING_SET_ID"] for e in playground.exposures_of_lake(expo, day, "NS-003")[0]] == ["NS-003"]


# ---- refusals in words ------------------------------------------------------------------------------------------------------------------------
@pytest.mark.parametrize("row, words", [
    ({"SENSITIVITY": "abc"}, "row 3: SENSITIVITY must be a number"),
    ({"SENS_SOURCE": "OTHER"}, "row 3: the source must be CVA or HEDGE"),
    ({"RISK_FACTOR": "7Y"}, "row 3: IR DELTA of USD: the factor '7Y' is not one of"),
    ({"RISK_CLASS": "EQ"}, "row 3: 'EQ' 'DELTA' is not a class this release computes"),
    ({"RISK_CLASS": "CCS", "SENS_TYPE": "VEGA", "BUCKET": "2", "RISK_FACTOR": "5Y", "REFERENCE_NAME": "X", "CREDIT_QUALITY": "IG"}, "the counterparty credit spread has no vega"),
    ({"RISK_CLASS": "CCS", "BUCKET": "8", "RISK_FACTOR": "5Y", "REFERENCE_NAME": "X", "CREDIT_QUALITY": "IG"}, "bucket 8, qualified indices, is not in this release"),
    ({"RISK_CLASS": "CCS", "BUCKET": "2", "RISK_FACTOR": "5Y", "CREDIT_QUALITY": "IG"}, "names its reference entity"),
])
def test_a_row_that_cannot_be_computed_is_refused_naming_its_row(row, words):
    book = playground.demo_book()
    book[2].update(row)
    with pytest.raises(engines.ComputeError, match=re.escape(words)):
        play(**{"book-from": "given", "book": book})


def test_the_book_holds_1_to_50_rows():
    with pytest.raises(engines.ComputeError, match="the book has no rows"):
        play(**{"book-from": "given", "book": []})
    big = (playground.demo_book() * 3)[:51]
    with pytest.raises(engines.ComputeError, match="at most 50 rows; this book has 51"):
        play(**{"book-from": "given", "book": big})
    assert len(of(play(**{"book-from": "given", "book": big[:50]})[0], "ROW")) == 50
    with pytest.raises(engines.ComputeError, match="book-from is one of demo, given"):
        play(**{"book-from": "file"})


def test_ccs_buckets_1a_and_1b_are_one_bucket():
    book = [{"RISK_CLASS": "CCS", "SENS_TYPE": "DELTA", "BUCKET": "1A", "RISK_FACTOR": "5Y", "SENS_SOURCE": "CVA", "SENSITIVITY": 1000.0, "REFERENCE_NAME": "SOVA", "CREDIT_QUALITY": "IG"},
            {"RISK_CLASS": "CCS", "SENS_TYPE": "DELTA", "BUCKET": "1B", "RISK_FACTOR": "5Y", "SENS_SOURCE": "CVA", "SENSITIVITY": 1000.0, "REFERENCE_NAME": "MUNB", "CREDIT_QUALITY": "IG"}]
    rows, _ = play(**{"book-from": "given", "book": book})
    assert [b["BUCKET"] for b in of(rows, "BUCKET")] == ["1"] and [r["BUCKET"] for r in of(rows, "ROW")] == ["1A", "1B"]
    assert [r["RW"] for r in of(rows, "ROW")] == [0.005, 0.010]


# ---- the descriptor, the page and the acceptance check ----------------------------------------------------------------------------------------
def test_the_descriptors_declare_the_playground_outputs_and_their_parameters():
    for e, out, rec in ((engines.SaCva, "sacva-playground", "book"), (engines.BaCva, "bacva-playground", "exposures")):
        d = yaml.safe_load((DESCRIPTORS / f"{'sa-cva-sacva' if e is engines.SaCva else 'sa-cva-bacva'}.engine.yaml").read_text())
        o = d["outputs"][out]
        assert o["needs"] == [] and o["optional"] == [] and o["key"] == ["ROW_ID"]                       # answered without any table
        assert [c["name"] for c in o["columns"]] == [n for n, _ in playground.COLUMNS[out]]
        assert {"book-from", rec, "m-cva", "hedging-disallowance-r", "ir-gamma", "fx-gamma"} <= set(o["params"])
        assert d["params"]["book-from"]["options"] == ["demo", "given"] and d["params"][rec]["type"] == "records"
        lb = d["outputs"][e.book]                                                                        # the lake's book: it needs its table
        assert lb["needs"] == e.reads and lb["params"] == ["as-of", "netting-set"] and [c["name"] for c in lb["columns"]] == [n for n, _ in playground.COLUMNS[e.book]]
        assert d["params"]["m-cva"]["max"] == 10 and d["params"]["ir-gamma"]["max"] == 1
        assert list(d["outputs"]) == [e.kind, out, e.book] and e.kinds == (e.kind, out, e.book)
        fields = playground.BOOK_FIELDS if e is engines.SaCva else playground.EXPOSURE_FIELDS
        assert list(d["params"][rec]["fields"]) == [f.lower().replace("_", "-") for f in fields]          # the API's names: lower case and hyphens
        assert all(i["required"] is False for i in d["inputs"].values()) and d["outputs"][e.kind]["needs"] == e.reads


def test_a_book_given_as_records_is_the_same_book():
    book = [{playground.field(k): v for k, v in r.items() if v is not None} for r in playground.demo_book()]
    assert "risk-class" in book[0] and total(play(**{"book-from": "given", "book": book})[0])["CAPITAL"] == total(play(**{"book-from": "demo"})[0])["CAPITAL"]
    expo = [{playground.field(k): v for k, v in r.items()} for r in playground.demo_exposures()]
    res = engines.BaCva().compute(Req("bacva-playground", **{"book-from": "given", "exposures": expo}), In(None, {}), None)
    assert round(total(res.tables["bacva-playground"].to_pylist())["CAPITAL"], 2) == 124201.86


PLUGIN = yaml.safe_load((MODULE / "console" / "plugin.yaml").read_text(encoding="utf-8"))


def test_the_page_is_a_declared_composed_route_reached_by_its_word_menu_and_home():
    route = next(r for r in PLUGIN["routes"] if r["id"] == "play")
    assert route["page"] == "sa_cva_py_playground.html" and route["function"] == "CVAPLAY" and route["path"] == "/play"
    assert (MODULE / "console" / "pages" / route["page"]).is_file()
    assert any(m.get("route") == "play" for m in PLUGIN["menus"]) and PLUGIN["home"]["cards"][0]["route"] == "play"
    module = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))
    assert {"word": "CVAPLAY"} in module["functions"]
    catalogue = yaml.safe_load((MODULE / "functions.yaml").read_text(encoding="utf-8"))
    assert {"word": "CVAPLAY", "about": "SA-CVA Playground", "opens": "page:play"} in catalogue["functions"]


SCRIPT = MODULE / "console" / "static" / "js" / "drishti_sa_cva_py-playground.js"
STYLE = MODULE / "console" / "static" / "css" / "drishti_sa_cva_py-playground.css"
TEMPLATE = MODULE / "console" / "pages" / "sa_cva_py_playground.html"


def test_the_page_calls_only_declared_endpoints_and_the_engines_answer_them():
    api = PLUGIN["api"]
    assert api["prefix"] == "engines"
    declared = {tuple(e.split()) for e in api["proxy"]}
    script = SCRIPT.read_text(encoding="utf-8")
    called = set(re.findall(r"call\('(GET|POST)', '(/[^']+)'", script))
    assert called == {("POST", "/sa-cva-sacva/output"), ("POST", "/sa-cva-bacva/output")}
    # the two GETs are the acceptance check's (doctor --acceptance asks through the console, signed in): an engine's one output by name
    assert declared == called | {("GET", "/sa-cva-sacva/outputs/{output}"), ("GET", "/sa-cva-bacva/outputs/{output}")}
    for _, path in declared:
        engine = path.split("/")[1]
        assert (DESCRIPTORS / f"{engine}.engine.yaml").is_file() and (MODULE / "engines" / f"{engine}.yaml").is_file()
    sent = set(re.findall(r"'((?:book|netting|as|sacva|m|hedging|ir|fx)-[a-z-]+)'", script)) - {"sacva-playground", "sacva-book"} | {"book", "exposures"}
    params = set()
    for name, outs in (("sa-cva-sacva", ("sacva-playground", "sacva-book")), ("sa-cva-bacva", ("bacva-playground", "bacva-book"))):
        for out in outs:
            params |= set(yaml.safe_load((DESCRIPTORS / f"{name}.engine.yaml").read_text())["outputs"][out]["params"])
    assert {"book-from", "netting-set", "as-of", "sacva-total", "m-cva", "hedging-disallowance-r", "ir-gamma", "fx-gamma"} <= sent <= params, sent - params
    assert set(re.findall(r"outputs: \[(SA|BA|SA_BOOK|BA_BOOK)\]", script)) == {"SA", "BA", "SA_BOOK", "BA_BOOK"}
    assert "const SA = 'sacva-playground', BA = 'bacva-playground', SA_BOOK = 'sacva-book', BA_BOOK = 'bacva-book'" in script


def test_the_page_passes_the_module_conformance_rules():
    """C2 (no table, canvas or svg; imports only Elements' entry points), C3 (theme tokens only), C4 (drishti_ statics), C5 (CSP-clean), as
    ModuleConformance reads them; the page draws with drishti-grid and drishti-chart and computes nothing itself."""
    template, script = TEMPLATE.read_text(encoding="utf-8"), SCRIPT.read_text(encoding="utf-8")
    css = re.sub(r"var\([^)]*\)", "var()", re.sub(r"/\*.*?\*/", "", STYLE.read_text(encoding="utf-8"), flags=re.S))
    assert '{% extends "kernel/page.html" %}' in template and not re.search(r"<(table|canvas|svg)\b", template, re.I)
    assert not re.search(r"(?:import\s[^'\"]*?from\s*|import\s*\(?\s*)['\"]([^'\"]+)['\"]", script)
    assert not re.search(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgba?|hsla?)\s*\(|!important|:\s*[^;{}]*\b(?:red|green|blue|black|white|gray|grey|orange|yellow|purple|pink|brown|navy|teal|silver)\b",
                         css, re.I)
    for f in (template, script):
        assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>\s*\S", f, re.I)
        assert not re.search(r"\son[a-z]+\s*=|javascript:|\beval\s*\(|new\s+Function\s*\(|(?:src|href)\s*=\s*['\"]?https?://", f, re.I)
    for f in (MODULE / "console" / "static").rglob("*"):
        assert f.is_dir() or f.name.startswith("drishti_"), f
    assert "drishti-grid" in script and "drishti-chart" in script and "Math.sqrt" not in script and "Math.pow" not in script
    assert "asset('js/drishti_sa_cva_py-playground.js')" in template and "asset('css/drishti_sa_cva_py-playground.css')" in template


def test_the_acceptance_check_reads_the_total_of_the_demo_book():
    doc = yaml.safe_load((MODULE / "tests" / "sa_cva_py.acceptance.yaml").read_text(encoding="utf-8"))
    check = next(c for c in doc["acceptance"]["checks"] if "Playground" in c["name"])
    assert check["get"] == "/m/sa_cva_py/api/sa-cva-sacva/outputs/sacva-playground?book-from=demo" and "via" not in check   # the console, signed in
    assert ("GET", "/sa-cva-sacva/outputs/{output}") in {tuple(e.split()) for e in PLUGIN["api"]["proxy"]}
    loaded = next(c for c in doc["acceptance"]["checks"] if c["name"].endswith("is loaded"))
    assert loaded["get"] == "/modules/sa_cva_py/commands" and "via" not in loaded              # the console page of its commands: /api/v1/modules/<id> is no route
    rows, _ = play(**{"book-from": "demo"})
    names = [n for n, _ in playground.SACVA_COLUMNS]                    # the host's rows are lists in the order of the columns
    want = {w["label"]: (w["field"], w["equals"]) for w in check["expect"]}
    assert {lb: names[int(f.split(".")[4])] for lb, (f, _) in want.items()} == {
        "SA-CVA capital": "CAPITAL", "without the hedges": "CAPITAL_UNHEDGED", "buckets capped": "BUCKETS_CAPPED"}
    for field, value in want.values():
        _, _, _, i, col = field.split(".")
        row = rows[int(i)]
        assert row["LEVEL"] == "TOTAL" and round(row[names[int(col)]], 2 if isinstance(value, float) else 0) == value


def test_the_command_line_prints_the_playground():
    import io
    out = io.StringIO()
    assert cli.main(["playground"], out) == 0
    text = out.getvalue()
    assert "SA-CVA capital 59,698.15" in text and "without the hedges 93,987.46" in text and "buckets capped 4 of 9" in text
    assert "BA-CVA (reduced) 124,201.86" in text and "IR DELTA USD" in text
    out = io.StringIO()
    assert cli.main(["playground", "--netting-set", "NS-003", "--day", SAMPLE_DAY], out) == 0
    assert f"netting set NS-003 of {SAMPLE_DAY}" in out.getvalue() and "buckets capped 4 of 7" in out.getvalue()
