# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The engine and its build: the literals the engine carries equal the module's contracts and functions, the generated files (schema, descriptor
and the host's settings) are what tools/refresh_engines.py writes, module.yaml names the engine with its class and the module holds no Java, the
worked example holds, every output answers through the engine's own compute (the lake's tables handed over as the host's Arrow files), the
optional SA-CCR input is used when served and named when not, and the sample data is what the generator writes."""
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
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402
sys.path.insert(0, str(MODULE / "python"))
from large_exposures import cli, engines, maths, playground, report  # noqa: E402
from large_exposures.params import Rules  # noqa: E402
from large_exposures.schema import OUTPUTS  # noqa: E402


def load_tool(name: str, path: Path):
    """A tool script of this module under a name of its own (several modules have a refresh_engines.py or generate_data.py)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


refresh_engines = load_tool("large_exposures_py_refresh_engines", MODULE / "tools" / "refresh_engines.py")
PACK = MODULE / "packs" / "large_exposures_py"
DATA = MODULE / "data" / "testdata" / "large_exposures_py"
SACCR = sorted((MODULE.parent / "sa_ccr_py" / "data" / "testdata" / "sa_ccr_py" / "saccr-ead").glob("*.jsonl.gz"))[-1]
RULES = Rules.load()
DAYS = tuple(sample_dates.written(MODULE))
QUARTER = sample_dates.latest_quarter_end(MODULE)
INPUTS = ("le-counterparties", "le-exposures", "le-capital")


def contract(kind):
    return yaml.safe_load((PACK / "contracts" / f"{kind}.contract.yaml").read_text(encoding="utf-8"))


def rows(kind, day=QUARTER):
    return [json.loads(x) for x in gzip.open(DATA / kind / f"{kind}.{day}.jsonl.gz", "rt")]


class Req:
    def __init__(self, kind, **params):
        self.kind, self.params = kind, params

    def param(self, name):
        return self.params.get(name)


def Inputs(tmp_path, tables):
    """The host's hand-over as the SDK reads it: each input table as a table file under the scratch folder."""
    from drishti_engine_python import frames
    from drishti_engine_python.contract import Inputs as SdkInputs
    files = {}
    for kind, rs in tables.items():
        (tmp_path / "in").mkdir(exist_ok=True)
        cols = list(dict.fromkeys(c for r in rs for c in r))         # the host hands every column of the table, empty where a row has none
        t = pa.Table.from_pylist([{c: r.get(c) for c in cols} for r in rs])
        frames.write_file(t, tmp_path / "in" / f"{kind}.arrows")
        files[kind] = f"in/{kind}.arrows"
    return SdkInputs(str(tmp_path), files)


def lake(tmp_path, saccr=False):
    tables = {k: [r for d in DAYS for r in rows(k, d)] for k in INPUTS}
    if saccr:
        tables["saccr-ead"] = [{**json.loads(x), "business_date": QUARTER} for x in gzip.open(SACCR, "rt")]   # the SA-CCR sample, dated the quarter end
    return Inputs(tmp_path, tables)


def test_the_engine_literals_equal_the_modules_kinds_words_and_contracts():
    module = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))
    e = engines.LargeExposures
    kinds = module["provides"]["kinds"]["large_exposures_py"]
    assert e.kind in kinds and set(e.reads) <= set(kinds) and contract(e.kind)["mnemonic"] == e.word
    assert e.word in {f["word"] for f in module["functions"]} and module["version"] == "0.1.3" and module["kernel"] == ">=1.2 <2.0"
    assert e.kinds == (e.kind, "le-explain", "le-osfi930", "le-playground", "le-demo-book") and e.optional == ["saccr-ead"]
    assert module["requires"] == {"optional": {"sa_ccr_py": ">=0.1 <1"}}


def test_the_output_columns_are_the_contracts_columns():
    assert [n for n, _ in OUTPUTS["large-exposures"]] == [f["name"] for f in contract("large-exposures")["fields"] if f["name"] != "loaded_at"]


def test_the_generated_build_is_what_the_script_writes():
    assert refresh_engines.main(["--check"]) == 0


def test_one_descriptor_one_manifest_row_and_no_java():
    rows_ = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))["engines"]["python"]
    assert rows_ == [{"id": "large-exposures", "entry": "large_exposures.engines:LargeExposures"}]
    d = yaml.safe_load((MODULE / "engines" / "descriptors" / "large-exposures.engine.yaml").read_text())
    assert d["id"] == "large-exposures" and list(d["outputs"]) == list(engines.LargeExposures.kinds)
    assert set(d["inputs"]) == set(INPUTS) | {"saccr-ead"} and d["inputs"]["saccr-ead"]["contract"] == "sa-ccr-py/saccr-ead@1"
    assert d["outputs"]["le-playground"]["needs"] == [] and d["outputs"]["large-exposures"]["optional"] == ["saccr-ead"]
    s = yaml.safe_load((MODULE / "engines" / "large-exposures.yaml").read_text())["drishti"]["engines"]["large-exposures"]
    assert s["inputs"]["saccr-ead"] == {"kinds": ["saccr-ead"]} and s["access"] == {"visibility": "row-rules"}
    assert [p for p in MODULE.rglob("*") if p.suffix in (".java", ".jar", ".class") or p.name == "pom.xml"] == []


def test_the_worked_example_holds():
    run = playground.compute(*playground.read_book(*playground.demo_book()), RULES)
    g = run.entity("GRP-CP-A")
    w = engines.LargeExposures.worked
    assert f"gross {g.figures.gross:,.0f}" in w and f"mitigation {g.figures.CRM_SFT + g.figures.CRM_OTHER:,.0f}" in w
    assert float(w.rsplit("= ", 1)[1]) == pytest.approx(g.share, abs=5e-9) and g.breach


def test_the_kind_through_compute_equals_the_sample(tmp_path):
    for day in DAYS:
        r = engines.LargeExposures().compute(Req("large-exposures", **{"as-of": day}), lake(tmp_path))
        t = r.tables["large-exposures"]
        assert t.column_names == [n for n, _ in OUTPUTS["large-exposures"]]
        got = [{k: v for k, v in x.items() if k != "source"} for x in t.to_pylist()]
        assert got == [{k: v for k, v in x.items() if k != "source"} for x in rows("large-exposures", day)]
    latest = engines.LargeExposures().compute(Req("large-exposures"), lake(tmp_path))
    assert latest.meta == {"rows": t.num_rows, "breaches": 1, "large": 5}


def test_the_sa_ccr_input_gives_the_same_figures_and_says_so(tmp_path):
    """The sample's supplied EAD is the SA-CCR sample's: served or not, the figures are the same; the explanation says where they came from."""
    plain = engines.LargeExposures().compute(Req("large-exposures"), lake(tmp_path)).tables["large-exposures"].to_pylist()
    tmp2 = tmp_path / "s"
    tmp2.mkdir()
    withs = engines.LargeExposures().compute(Req("large-exposures"), lake(tmp2, saccr=True)).tables["large-exposures"].to_pylist()
    assert [r["NET"] for r in plain] == pytest.approx([r["NET"] for r in withs])
    ex = engines.LargeExposures().compute(Req("le-explain", entity="GRP-CP-001"), lake(tmp2, saccr=True)).tables["le-explain"].to_pylist()
    assert f"sa-ccr engine's EAD ({QUARTER})" in next(r for r in ex if r["LABEL"] == "Gross exposure")["NOTE"]
    ex = engines.LargeExposures().compute(Req("le-explain", entity="GRP-CP-001"), lake(tmp_path)).tables["le-explain"].to_pylist()
    assert "the SA-CCR module is not installed" in next(r for r in ex if r["LABEL"] == "Gross exposure")["NOTE"]


def test_the_sample_shows_what_the_overview_shows():
    """The approved mock-up's figures: Tier 1 9,850 million; 5 at or above 10 %; Maple Group (12) 27.4 % over 25 % by 2.4 %; Northbank AG 18.9 %;
    the Province of Ontario exempt 16.2 %; Atlas Energy 12.7 %; Pacific Rail Fund 10.3 %."""
    ents = {r["ENTITY_ID"]: r for r in rows("large-exposures") if r["LEVEL"] == "ENTITY"}
    total = next(r for r in rows("large-exposures") if r["LEVEL"] == "TOTAL")
    assert (total["TIER1"], total["LARGE_COUNT"], total["BREACHES"], total["LARGEST_N"]) == (9_850_000_000.0, 5, 1, 20)
    m = ents["GRP-CP-001"]
    assert (m["MEMBERS"], round(m["SHARE_OF_TIER1"], 3), round(m["OVER_SHARE"], 3), m["BREACH"]) == (12, 0.274, 0.024, True)
    assert round(ents["CP-201"]["SHARE_OF_TIER1"], 3) == 0.189 and ents["CP-201"]["LIMIT"] == 0.20
    assert round(ents["CP-202"]["EXEMPT_SHARE_OF_TIER1"], 3) == 0.162 and ents["CP-202"]["EXEMPT_CODE"] == "14F"
    assert round(ents["GRP-CP-203"]["SHARE_OF_TIER1"], 3) == 0.127 and round(ents["CP-206"]["SHARE_OF_TIER1"], 3) == 0.103
    reasons = {r["COUNTERPARTY_ID"]: r["LINK_REASON"] for r in rows("large-exposures") if r["LEVEL"] == "MEMBER" and r["ENTITY_ID"] == "GRP-CP-001"}
    assert sorted(reasons.values()).count("CONTROL") == 8 and list(reasons.values()).count("DEPENDENCE") == 3 and reasons["CP-001"] == "PARENT"


def test_the_explanation_and_the_osfi930_output(tmp_path):
    ex = engines.LargeExposures().compute(Req("le-explain", entity="CP-002"), lake(tmp_path)).tables["le-explain"].to_pylist()
    assert ex[0]["ENTITY_ID"] == "GRP-CP-001" and [r["LABEL"] for r in ex][:3] == ["Tier 1 capital", "Why grouped", "Gross exposure"]
    assert all(r["PARA"] for r in ex)
    o = engines.LargeExposures().compute(Req("le-osfi930"), lake(tmp_path)).tables["le-osfi930"].to_pylist()
    assert {r["SHEET"] for r in o} == {"CONNECTED", "INDIVIDUAL"}
    first = next(r for r in o if r["SHEET"] == "CONNECTED")
    assert first["COMMON_RISK_NAME"] == "Maple Group Holdings Inc." and first["AGGREGATE_PCT"] == pytest.approx(27.4, abs=0.005)
    assert first["AGGREGATE"] == pytest.approx(2_698_900.0, abs=0.5)                                  # thousands


@pytest.mark.parametrize("params, code", [({"as-of": "2026-03-31"}, "LEX-D16"), ({"largest": 501}, "LEX-D21"),
                                          ({"as-of": "30/12/2026"}, "YYYY-MM-DD")])
def test_a_bad_request_is_refused_in_words(tmp_path, params, code):
    with pytest.raises(Exception, match=code):
        engines.LargeExposures().compute(Req("large-exposures", **params), lake(tmp_path))


def test_an_entity_that_is_not_there_is_refused(tmp_path):
    with pytest.raises(Exception, match="LEX-D20"):
        engines.LargeExposures().compute(Req("le-explain", entity="CP-999"), lake(tmp_path))


def test_a_missing_table_is_named(tmp_path):
    with pytest.raises(Exception, match="le-capital"):
        engines.LargeExposures().compute(Req("large-exposures"), Inputs(tmp_path, {k: rows(k) for k in INPUTS[:2]}))


def test_the_largest_n_setting_reaches_the_kind(tmp_path):
    t = engines.LargeExposures().compute(Req("large-exposures", largest=100), lake(tmp_path)).tables["large-exposures"].to_pylist()
    ents = [r for r in t if r["LEVEL"] == "ENTITY"]
    assert t[0]["LARGEST_N"] == 100 and sum(1 for r in ents if r["IN_LARGEST"]) == min(100, sum(1 for r in ents if r["RANK"]))


def test_the_what_ifs_change_the_explanation_not_the_kind(tmp_path):
    ex = engines.LargeExposures().compute(Req("le-explain", entity="GRP-CP-001", **{"limit-general": 0.3}), lake(tmp_path)).tables["le-explain"]
    assert "within the limit" in next(r for r in ex.to_pylist() if r["LABEL"] == "Limit")["FORMULA"]
    kind = engines.LargeExposures().compute(Req("large-exposures", **{"limit-general": 0.3}), lake(tmp_path)).meta
    assert kind["breaches"] == 1


def test_the_sample_data_is_what_the_generator_writes(tmp_path):
    generate_data = load_tool("large_exposures_py_generate_data", MODULE / "tools" / "generate_data.py")
    for kind in INPUTS + ("large-exposures",):
        assert sorted(p.name for p in (DATA / kind).glob("*.jsonl.gz")) == [f"{kind}.{d}.jsonl.gz" for d in DAYS]
    cap, cps, xs = engines.book_of(rows("le-counterparties"), rows("le-exposures"), rows("le-capital"), QUARTER)
    run = maths.run(cap, cps, xs, RULES)
    src = rows("large-exposures")[0]["source"]
    assert report.kind_rows(run, QUARTER, RULES, src, OUTPUTS["large-exposures"]) == rows("large-exposures")
    assert 200 <= len(cps) <= 500 and 2000 <= len(xs) <= 10_000 and len([g for g in run.entities if g.kind == "GROUP"]) >= 30
    assert generate_data.SOURCE.format(seed=13) == rows("le-exposures")[0]["source"]
    assert {x.etype for x in xs} == set(RULES.exposure_types())


def test_the_command_line_reads_the_same_figures(tmp_path, capsys):
    assert cli.main(["run", "--date", QUARTER, "--data", str(DATA)]) == 0
    out = capsys.readouterr().out
    assert "Maple Group Holdings Inc." in out and "27.40 %  OVER LIMIT" in out
    assert cli.main(["explain", "GRP-CP-001", "--data", str(DATA)]) == 0 and "[B-2 ¶7.2.2" in capsys.readouterr().out
    assert cli.main(["osfi930", "--data", str(DATA), "--csv-dir", str(tmp_path), "--xlsx", str(tmp_path / "le.xlsx")]) == 0
    assert (tmp_path / "connected.csv").is_file() and (tmp_path / "le.xlsx").stat().st_size > 2000
    capsys.readouterr()
    assert cli.main(["explain", "CP-999", "--data", str(DATA)]) == 2 and "LEX-D20" in capsys.readouterr().err
    assert cli.main(["playground"]) == 0 and "GRP-CP-A" in capsys.readouterr().out
