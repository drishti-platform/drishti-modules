#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
"""The module's engines are real, named once and documented from the code: engines.py equals the registry the worker runs, every engine
builds through its analytic module, and the README and GUIDE tables are the generated ones (tools/functions_doc.py --check)."""
from __future__ import annotations

import sys

import pytest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "python"))
sys.path.insert(0, str(HERE.parents[2] / "tools"))

pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")
import functions_doc  # noqa: E402
import yaml  # noqa: E402
from energy_analytics import engines, registry  # noqa: E402

MID = "energy_analytics_py"


def test_every_engine_equals_the_registry():
    assert [e.kind for e in engines.ENGINES] == list(registry.ANALYTICS)
    for e in engines.ENGINES:
        assert e.word == registry.WORDS[e.kind], e.kind
        assert e.reads == registry.READS[e.kind], e.kind
        assert e.module is registry.ANALYTICS[e.kind], e.kind
        assert callable(e.module.build), e.kind
        assert (e.__doc__ or "").strip(), f"{e.__name__} has no description"


def test_the_engines_are_the_jar_the_manifest_ships_and_not_python_engines():
    m = yaml.safe_load((HERE.parent / "module.yaml").read_text(encoding="utf-8"))
    assert "engines" not in m["python"] and "pool" not in m["python"]            # the old form (removed in i14) is not used: the engines are one JAR
    assert m["engines"] == {"jars": ["energy_analytics_py.jar"]}
    kinds = m["provides"]["kinds"]["energy_analytics_py"]
    assert kinds == [e.kind for e in engines.ENGINES]
    ids = [f"energy-analytics-{e.kind}" for e in engines.ENGINES]
    assert all((HERE.parent / "engines" / f"{i}.yaml").is_file() for i in ids)     # each engine's settings: engines/<id>.yaml
    java = HERE.parent / "engines" / "energy_analytics_py" / "src" / "main" / "java"
    named = sorted(x for f in java.rglob("*Engine.java") for x in __import__("re").findall(r'"python:energy_analytics\.engines:(\w+)"', f.read_text(encoding="utf-8")))
    assert named == sorted(e.__name__ for e in engines.ENGINES)                   # the classes the JAR runs are the seven the manifest used to list


def test_the_generator_reads_the_same_engines():
    rows = functions_doc.rows(MID)["engines"]
    assert [r["name"] for r in rows] == [e.__name__ for e in engines.ENGINES]
    assert all(r["entry"] == f"energy_analytics.engines:{r['name']}" for r in rows)


def test_the_docs_tables_are_generated_from_the_code():
    assert functions_doc.run([MID], check=True) == 0


ENGINE_NAMES = ["PriceProfile", "PriceVolatility", "HubCorrelation", "PriceDuration", "MixShare", "LoadPriceFit", "StorageBand"]


def test_each_engine_class_named_in_functions_yaml_exists():
    declared = [e["name"] for e in yaml.safe_load((HERE.parent / "functions.yaml").read_text(encoding="utf-8"))["engines"]]
    assert declared == ENGINE_NAMES
    for name in ENGINE_NAMES:
        cls = getattr(engines, name)
        assert issubclass(cls, engines.Engine) and cls.kind and cls.word, name
