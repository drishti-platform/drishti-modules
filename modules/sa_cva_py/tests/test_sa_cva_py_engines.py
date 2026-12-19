# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. The engines and their build: the literals each engine carries equal the module's contracts and functions, the generated build (descriptors, one line of Java
each, the package index with the parameter file, the host's settings samples) is what tools/refresh_engines.py writes, the worked examples in the docstrings hold, and
the host's table files (Arrow files) are read like the kernel pool's streams."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pyarrow as pa
import yaml

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import engines, maths  # noqa: E402
from sa_cva.params import Rules  # noqa: E402
from sa_cva.schema import OUTPUTS  # noqa: E402



def load_tool(name: str, path: Path):
    """A tool script of this module under a name of its own (several modules have a refresh_engines.py or generate_data.py)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


refresh_engines = load_tool("sa_cva_py_refresh_engines", MODULE / "tools" / "refresh_engines.py")
PACK = MODULE / "packs" / "sa_cva_py"
RESOURCES = MODULE / "engines" / "sa_cva_py" / "src" / "main" / "resources"
RULES = Rules.load()


def contract(kind):
    return yaml.safe_load((PACK / "contracts" / f"{kind}.contract.yaml").read_text(encoding="utf-8"))


def test_the_engine_literals_equal_the_modules_kinds_words_and_contracts():
    module = yaml.safe_load((MODULE / "module.yaml").read_text(encoding="utf-8"))
    words = {f["word"] for f in module["functions"]}
    kinds = set(module["provides"]["kinds"]["sa_cva_py"])
    for e in engines.ENGINES:
        assert e.kind in kinds and e.word in words and set(e.reads) <= kinds and e.kinds == (e.kind, e.playground, e.book)
        assert contract(e.kind)["mnemonic"] == e.word


def test_the_output_columns_are_the_contracts_columns():
    for e in engines.ENGINES:
        assert [n for n, _ in OUTPUTS[e.kind]] == [f["name"] for f in contract(e.kind)["fields"] if f["name"] != "loaded_at"]


def test_the_generated_build_is_what_the_script_writes():
    assert refresh_engines.main(["--check"]) == 0


def test_one_descriptor_class_and_service_line_per_engine():
    services = (RESOURCES / "META-INF" / "services" / "com.ash.drishtiplatform.api.engine.Engine").read_text().split()
    assert len(services) == len(engines.ENGINES) == 2
    for e in engines.ENGINES:
        eid = refresh_engines.engine_id(e.kind)
        d = yaml.safe_load((RESOURCES / "META-INF" / "drishti-engine" / f"{eid}.engine.yaml").read_text())
        assert d["id"] == eid and list(d["outputs"]) == [e.kind, e.playground, e.book] and "worker" not in d and set(d["inputs"]) == set(e.reads)
        assert [c["name"] for c in d["outputs"][e.kind]["columns"]] == [n for n, _ in OUTPUTS[e.kind]]
        src = (MODULE / "engines" / "sa_cva_py" / "src" / "main" / "java" / "com/ash/drishtiplatform/modules/sacvapy/engines" / f"{refresh_engines.class_name(e.kind)}.java").read_text()
        assert f'"python:sa_cva.engines:{e.__name__}"' in src and "extends WorkerEngine" in src
        assert f"{refresh_engines.PACKAGE}.{refresh_engines.class_name(e.kind)}" in services


def test_the_package_index_lists_every_python_file_and_the_parameter_file():
    listed = (RESOURCES / "engine-code" / "index.txt").read_text().split()
    on_disk = sorted(p.relative_to(MODULE / "python").as_posix() for p in (MODULE / "python" / "sa_cva").rglob("*.py"))
    assert listed == sorted(on_disk + ["sa_cva/sacva-parameters.yaml", "sa_cva/playground-book.yaml"])


def test_the_worked_examples_hold():
    assert maths.sa_cva([maths.Sens("IR", "DELTA", "USD", "5Y", "CVA", 1000.0)], RULES).capital == pytest_approx(7.4)
    assert maths.ba_cva([maths.Exposure("N", "A", "SOV", "IG", 1e6, 1.0)], RULES).capital == pytest_approx(2264.35, 1e-6)
    assert "= 7.4" in engines.SaCva.worked and "= 2264.35" in engines.BaCva.worked


def pytest_approx(v, rel=1e-12):
    import pytest
    return pytest.approx(v, rel=rel)


def test_the_hosts_arrow_files_are_read_like_the_pools_streams(tmp_path):
    t = pa.table({"a": [1, 2]})
    with pa.OSFile(str(tmp_path / "f.arrow"), "wb") as sink, pa.ipc.new_file(sink, t.schema) as w:
        w.write_table(t)
    with pa.OSFile(str(tmp_path / "s.arrows"), "wb") as sink, pa.ipc.new_stream(sink, t.schema) as w:
        w.write_table(t)
    assert engines.read_rows(str(tmp_path / "f.arrow")) == engines.read_rows(str(tmp_path / "s.arrows")) == [{"a": 1}, {"a": 2}]


def test_the_sample_data_is_what_the_generator_writes_and_the_engines_agree(tmp_path):
    import gzip
    import json
    generate_data = load_tool("sa_cva_py_generate_data", MODULE / "tools" / "generate_data.py")
    data = MODULE / "data" / "testdata" / "sa_cva_py"
    for kind in ("cva-sensitivities", "cva-exposures", "sacva-capital", "bacva-capital"):
        assert sorted(p.name for p in (data / kind).glob("*.jsonl.gz")) == [f"{kind}.2026-12-0{d}.jsonl.gz" for d in (4, 5, 6)]
    day = "2026-12-04"
    rows = lambda kind: [json.loads(x) for x in gzip.open(data / kind / f"{kind}.{day}.jsonl.gz", "rt")]  # noqa: E731
    sa = engines.sacva_rows(maths.sa_cva(engines.sens_of(rows("cva-sensitivities"), day), RULES), day, RULES)
    assert sa == rows("sacva-capital")
    assert sum(len(rows(k)) for k in ("cva-sensitivities", "cva-exposures", "sacva-capital", "bacva-capital")) < 3_000
    assert generate_data.SOURCE.format(seed=12) == rows("cva-exposures")[0]["source"]
