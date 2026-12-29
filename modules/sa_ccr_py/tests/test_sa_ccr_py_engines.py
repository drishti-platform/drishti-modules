# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The engine and its build: the literals the engine carries equal the module's contracts and functions, the generated files (descriptor and the
host's settings) are what tools/refresh_engines.py writes, module.yaml names the engine with its class and the module holds no Java, the worked
example holds, every output answers through the engine's own compute (the lake's tables handed over as the host's Arrow files), and the sample
data is what the generator writes."""
from __future__ import annotations

import gzip
import importlib.util
import json
import sys
from pathlib import Path

import pyarrow as pa
import pytest
import yaml

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_ccr import engines, maths, playground  # noqa: E402
from sa_ccr.params import Rules  # noqa: E402
from sa_ccr.schema import OUTPUTS  # noqa: E402


def load_tool(name: str, path: Path):
    """A tool script of this module under a name of its own (several modules have a refresh_engines.py or generate_data.py)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


refresh_engines = load_tool("sa_ccr_py_refresh_engines", MODULE / "tools" / "refresh_engines.py")
PACK = MODULE / "packs" / "sa_ccr_py"
DATA = MODULE / "data" / "testdata" / "sa_ccr_py"
RULES = Rules.load()
DAYS = ("2026-12-16", "2026-12-17", "2026-12-18")


def contract(kind):
    return yaml.safe_load((PACK / "contracts" / f"{kind}.contract.yaml").read_text(encoding="utf-8"))


def rows(kind, day="2026-12-18"):
    return [json.loads(x) for x in gzip.open(DATA / kind / f"{kind}.{day}.jsonl.gz", "rt")]


class Req:
    def __init__(self, kind, **params):
        self.kind, self.params = kind, params

    def param(self, name):
        return self.params.get(name)


class Inputs:
    """The host's hand-over: each input table as an Arrow file."""
    def __init__(self, tmp: Path, tables: dict):
        self.paths = {}
        for k, rs in tables.items():
            t = pa.Table.from_pylist(rs)
            p = tmp / f"{k}.arrow"
            with pa.OSFile(str(p), "wb") as sink, pa.ipc.new_file(sink, t.schema) as w:
                w.write_table(t)
            self.paths[k] = str(p)

    def names(self):
        return list(self.paths)

    def path(self, k):
        return self.paths[k]


def lake(tmp_path):
    return Inputs(tmp_path, {k: [r for d in DAYS for r in rows(k, d)] for k in ("saccr-trades", "saccr-netting-sets")})


def test_the_engine_literals_equal_the_modules_kinds_words_and_contracts():
    module = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))
    e = engines.SaCcr
    assert e.kind in module["provides"]["kinds"]["sa_ccr_py"] and e.word in {f["word"] for f in module["functions"]}
    assert set(e.reads) <= set(module["provides"]["kinds"]["sa_ccr_py"]) and contract(e.kind)["mnemonic"] == e.word
    assert e.kinds == (e.kind, "saccr-playground", "saccr-book", "saccr-demo-book", "saccr-explain", "saccr-proxy")


def test_the_output_columns_are_the_contracts_columns():
    assert [n for n, _ in OUTPUTS["saccr-ead"]] == [f["name"] for f in contract("saccr-ead")["fields"] if f["name"] != "loaded_at"]


def test_the_generated_build_is_what_the_script_writes():
    assert refresh_engines.main(["--check"]) == 0


def test_one_descriptor_one_manifest_row_and_no_java():
    rows_ = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))["engines"]["python"]
    assert rows_ == [{"id": "sa-ccr", "entry": "sa_ccr.engines:SaCcr"}]
    d = yaml.safe_load((MODULE / "engines" / "descriptors" / "sa-ccr.engine.yaml").read_text())
    assert d["id"] == "sa-ccr" and list(d["outputs"]) == list(engines.SaCcr.kinds) and set(d["inputs"]) == set(engines.SaCcr.reads)
    assert d["outputs"]["saccr-proxy"]["needs"] == [] and d["outputs"]["saccr-playground"]["needs"] == []
    assert set(d["params"]["candidates"]["fields"]) == {"id", "asset-class", "notional", "delta", "life-years"}
    assert [p for p in MODULE.rglob("*") if p.suffix in (".java", ".jar", ".class") or p.name == "pom.xml"] == []


def test_the_worked_example_holds():
    t = maths.Trade("T", "NS", "FX", "EURUSD", "", "", False, "LINEAR", "LONG", 1e7, 0, 0, 1.0, 0, "", "", 0, 0, 0, 0, 0, 0.0)
    ns = maths.NettingSet("NS", "CP", False, False, 0, 0, 0, 0, 0, 1, 0, False)
    assert maths.netting_set_ead(ns, [t], RULES).ead == pytest.approx(560_000, rel=1e-12)
    assert engines.SaCcr.worked.endswith(" = 560000")


def test_the_ead_output_through_compute_equals_the_sample(tmp_path):
    r = engines.SaCcr().compute(Req("saccr-ead", **{"as-of": "2026-12-18"}), lake(tmp_path))
    t = r.tables["saccr-ead"]
    assert t.column_names == [n for n, _ in OUTPUTS["saccr-ead"]]
    assert t.to_pylist() == [{k: v for k, v in x.items()} for x in rows("saccr-ead")]
    assert r.meta["ead"] == pytest.approx(rows("saccr-ead")[0]["EAD"])
    latest = engines.SaCcr().compute(Req("saccr-ead"), lake(tmp_path)).tables["saccr-ead"].to_pylist()   # no as-of: the latest day
    assert latest == t.to_pylist()


def test_the_ead_answer_reports_its_intake_as_a_data_quality_finding(tmp_path):
    """meta.findings (engine API 0.1.12): the netting sets with no trade on the date, counted, with up to 20 of their ids."""
    r = engines.SaCcr().compute(Req("saccr-ead", **{"as-of": "2026-12-18"}), lake(tmp_path))
    (f,) = r.meta["findings"]
    assert f["kind"] == "saccr-netting-sets" and f["date"] == "2026-12-18" and f["rule"] == "netting-set-has-trades" and f["onFail"] == "warn"
    assert f["checked"] == len(rows("saccr-netting-sets")) and len(f["sampleKeys"]) == min(20, f["failing"])
    g = engines.intake_finding([maths.NettingSet("NS-EMPTY")], [], "2026-12-18")
    assert g["checked"] == 1 and g["failing"] == 1 and g["sampleKeys"] == ["NS-EMPTY"] and "no trade" in g["words"]


def test_the_book_the_explanation_and_the_playground_agree(tmp_path):
    inputs = lake(tmp_path)
    ns = "NS-0007"
    book = engines.SaCcr().compute(Req("saccr-book", **{"netting-set": ns}), inputs).tables["saccr-book"].to_pylist()
    assert book[0]["LEVEL"] == "SET" and book[0]["business_date"] == "2026-12-18" and all(b["NETTING_SET_ID"] == ns for b in book)
    terms = {k: book[0][k] for k in playground.SET_FIELDS}
    trades = [{k: b[k] for k in playground.TRADE_FIELDS} for b in book[1:]]
    play = engines.SaCcr().compute(Req("saccr-playground", **{"book-from": "given", "terms": [terms], "book": trades}), inputs)
    ex = engines.SaCcr().compute(Req("saccr-explain", **{"netting-set": ns}), inputs)
    sample = next(x for x in rows("saccr-ead") if x["LEVEL"] == "NETTING_SET" and x["NETTING_SET_ID"] == ns)
    assert play.meta["ead"] == pytest.approx(sample["EAD"], rel=1e-12) and ex.meta["ead"] == pytest.approx(sample["EAD"], rel=1e-12)
    steps = ex.tables["saccr-explain"].to_pylist()
    assert steps[-1]["LABEL"] == "EAD" and steps[-1]["VALUE"] == pytest.approx(sample["EAD"]) and all(s["PARA"] for s in steps)


def test_the_proxy_output_answers_each_candidate_in_order():
    r = engines.SaCcr().compute(Req("saccr-proxy", candidates=[{"id": "A", "asset-class": "FX", "notional": 1e7, "delta": 1, "life-years": 1},
                                                              {"id": "B", "asset-class": "Rates", "notional": 1e7, "delta": -1, "life-years": 5}]), None)
    t = r.tables["saccr-proxy"].to_pylist()
    assert [x["ROW_NO"] for x in t] == [1, 2] and [x["ASSET_CLASS"] for x in t] == ["FX", "IR"]
    assert t[0]["SCALE"] == 400_000.0 and t[1]["SCALE"] == pytest.approx(0.005 * 1e7 * (1 - 2.718281828459045 ** -0.25) / 0.05, rel=1e-12)
    with pytest.raises(engines.ComputeError, match="no candidates"):
        engines.SaCcr().compute(Req("saccr-proxy", candidates=[]), None)


@pytest.mark.parametrize("bad, code", [({"ASSET_CLASS": "XX"}, "SACCR-D07"), ({"MATURITY_YEARS": 0}, "SACCR-D11"),
                                       ({"NETTING_SET_ID": "NS-9999"}, "SACCR-D15"), ({"NETTING_SET_ID": None}, "SACCR-D19")])
def test_a_bad_row_is_refused_in_words_with_its_code(tmp_path, bad, code):
    trades = rows("saccr-trades")
    trades[0] = {**trades[0], **bad}
    inputs = Inputs(tmp_path, {"saccr-trades": trades, "saccr-netting-sets": rows("saccr-netting-sets")})
    with pytest.raises(engines.ComputeError, match=code):
        engines.SaCcr().compute(Req("saccr-ead", **{"as-of": "2026-12-18"}), inputs)


def test_a_number_given_as_text_is_refused_with_its_code():
    trades = rows("saccr-trades")
    trades[0] = {**trades[0], "NOTIONAL": "ten"}
    with pytest.raises(engines.ComputeError, match="NOTIONAL must be a number.*SACCR-D16"):
        engines.book_of(rows("saccr-netting-sets"), trades, "2026-12-18")


def test_a_day_the_lake_does_not_hold_is_refused(tmp_path):
    with pytest.raises(engines.ComputeError, match="SACCR-D21"):
        engines.SaCcr().compute(Req("saccr-ead", **{"as-of": "2026-12-01"}), lake(tmp_path))


def test_the_hosts_arrow_files_are_read_like_the_pools_streams(tmp_path):
    t = pa.table({"a": [1, 2]})
    with pa.OSFile(str(tmp_path / "f.arrow"), "wb") as sink, pa.ipc.new_file(sink, t.schema) as w:
        w.write_table(t)
    with pa.OSFile(str(tmp_path / "s.arrows"), "wb") as sink, pa.ipc.new_stream(sink, t.schema) as w:
        w.write_table(t)
    assert engines.read_rows(str(tmp_path / "f.arrow")) == engines.read_rows(str(tmp_path / "s.arrows")) == [{"a": 1}, {"a": 2}]


def test_the_sample_data_is_what_the_generator_writes():
    generate_data = load_tool("sa_ccr_py_generate_data", MODULE / "tools" / "generate_data.py")
    for kind in ("saccr-netting-sets", "saccr-trades", "saccr-ead"):
        assert sorted(p.name for p in (DATA / kind).glob("*.jsonl.gz")) == [f"{kind}.{d}.jsonl.gz" for d in DAYS]
    sets, trades = engines.book_of(rows("saccr-netting-sets"), rows("saccr-trades"), "2026-12-18")
    assert engines.ead_rows(maths.ead_all(sets, trades, RULES), "2026-12-18", RULES) == rows("saccr-ead")
    assert 200 <= len(sets) <= 500 and len(trades) <= 10_000
    assert generate_data.SOURCE.format(seed=13) == rows("saccr-trades")[0]["source"]


def test_the_command_line_reads_the_same_figures():
    import io
    from sa_ccr import cli
    out = io.StringIO()
    assert cli.main(["ead", "--day", "2026-12-18", "--top", "2"], out) == 0
    assert f"SA-CCR EAD 2026-12-18: {rows('saccr-ead')[0]['EAD']:,.0f}" in out.getvalue()
    out = io.StringIO()
    assert cli.main(["explain", "--day", "2026-12-18", "--netting-set", "NS-0007"], out) == 0 and "[Ch.7 para 93" in out.getvalue()
    out = io.StringIO()
    assert cli.main(["proxy", "--asset-class", "FX", "--notional", "1e7"], out) == 0 and "= 400,000.00" in out.getvalue()
    out = io.StringIO()
    assert cli.main(["explain", "--day", "2026-12-18", "--netting-set", "NS-9999"], out) == 2 and out.getvalue().startswith("refused")


def test_the_book_output_gives_the_demo_book_without_a_table():
    """Reset to demo book: saccr-demo-book reads no table and gives the demo book, which computes to the golden."""
    book = engines.SaCcr().compute(Req("saccr-demo-book"), None).tables["saccr-demo-book"].to_pylist()
    terms = {k: v for k, v in next(r for r in book if r["LEVEL"] == "SET").items() if k in playground.SET_FIELDS and v is not None}
    trades = [{k: v for k, v in r.items() if k in playground.TRADE_FIELDS and v is not None} for r in book if r["LEVEL"] == "TRADE"]
    assert terms["NETTING_SET_ID"] == "NS-DEMO" and len(trades) == 11
    play = engines.SaCcr().compute(Req("saccr-playground", **{"book-from": "given", "terms": [terms], "book": trades}), None)
    assert next(r for r in play.tables["saccr-playground"].to_pylist() if r["LEVEL"] == "SET")["EAD"] == pytest.approx(2_347_926.78, abs=0.01)
