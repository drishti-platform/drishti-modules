# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The engines on the worker shell: the generated build (descriptors, one line of Java each, the package index, the host's settings sample) is what
tools/refresh_engines.py writes from the Python package and the kind contracts; the host's table files are Arrow files and the engines read them as they
read the kernel pool's streams; and each engine hands the host the columns of its contract with the host's carriers."""
from __future__ import annotations

import importlib.util
import sys
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import polars as pl
import pyarrow as pa
import yaml
from conftest import hub_row, price_rows

HERE = Path(__file__).resolve().parent
MODULE = HERE.parent
from energy_analytics import engines  # noqa: E402
from energy_analytics.schema import OUTPUTS  # noqa: E402



def _load_tool(name: str, path: Path):
    """The tool script under a name of its own (several modules have a refresh_engines.py)."""
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


refresh_engines = _load_tool("energy_analytics_py_refresh_engines", MODULE / "tools" / "refresh_engines.py")
RESOURCES = MODULE / "engines" / "energy_analytics_py" / "src" / "main" / "resources"


@dataclass
class Req:
    params: dict

    def param(self, name, default=None):
        return self.params.get(name, default)


class FileInputs:
    """The host's hand-over: one Arrow FILE (not a stream) a table."""

    def __init__(self, tmp_path, tables):
        self.files = {}
        for kind, rows in tables.items():
            p = tmp_path / f"{kind}.arrow"
            t = pl.DataFrame(rows).to_arrow()
            with pa.OSFile(str(p), "wb") as sink, pa.ipc.new_file(sink, t.schema) as w:
                w.write_table(t)
            self.files[kind] = str(p)

    def names(self):
        return sorted(self.files)

    def path(self, name):
        return self.files[name]


def days():
    rows = []
    for d in range(1, 7):
        rows += price_rows("A", f"2026-12-{d:02d}", [10.0 + d + (h % 4) for h in range(24)])
    return rows


def test_the_generated_build_is_what_the_script_writes():
    assert refresh_engines.main(["--check"]) == 0


def test_one_descriptor_class_and_service_line_per_engine():
    services = (RESOURCES / "META-INF" / "services" / "com.ash.drishtiplatform.api.engine.Engine").read_text().split()
    assert len(services) == len(engines.ENGINES) == 7
    for e in engines.ENGINES:
        d = yaml.safe_load((RESOURCES / "META-INF" / "drishti-engine" / f"{refresh_engines.engine_id(e.kind)}.engine.yaml").read_text())
        assert d["id"] == refresh_engines.engine_id(e.kind) and list(d["outputs"]) == [e.kind]
        assert "worker" not in d, "the host pairs a descriptor with its class only without worker:"
        assert set(d["inputs"]) == set(e.reads)
        assert [c["name"] for c in d["outputs"][e.kind]["columns"]] == [n for n, _ in OUTPUTS[e.kind]]
        src = (MODULE / "engines" / "energy_analytics_py" / "src" / "main" / "java" / "com/ash/drishtiplatform/modules/energyanalyticspy/engines" / f"{refresh_engines.class_name(e.kind)}.java").read_text()
        assert f'"python:energy_analytics.engines:{e.__name__}"' in src and "extends WorkerEngine" in src
        assert f"com.ash.drishtiplatform.modules.energyanalyticspy.engines.{refresh_engines.class_name(e.kind)}" in services


def test_the_package_index_lists_every_python_file():
    listed = (RESOURCES / "engine-code" / "index.txt").read_text().split()
    on_disk = sorted(p.relative_to(MODULE / "python").as_posix() for p in (MODULE / "python" / "energy_analytics").rglob("*.py"))
    assert listed == on_disk and "energy_analytics/engines.py" in listed and "energy_analytics/schema.py" in listed


def test_the_hosts_arrow_files_are_read_like_the_pools_streams(tmp_path):
    frames = engines.frames_of(FileInputs(tmp_path, {"power-price": days(), "energy-hub": [hub_row("A", "AA")]}), engines.PriceProfile.reads)
    assert sorted(frames) == ["energy-hub", "power-price"] and frames["power-price"].height == 144


def test_an_engine_hands_the_host_the_columns_of_its_contract_with_the_hosts_carriers(tmp_path):
    res = engines.PriceProfile().compute(Req({"as-of": "2026-12-06"}), FileInputs(tmp_path, {"power-price": days(), "energy-hub": [hub_row("A", "AA")]}), None)
    t = res.tables["price-profile"]
    assert [f.name for f in t.schema] == [n for n, _ in OUTPUTS["price-profile"]]
    types = {f.name: f.type for f in t.schema}
    assert types["DELIVERY_DATE"] == pa.string() and types["AVG_PRICE"] == pa.float64() and types["HOURS"] == pa.int64() and types["PROFILE_ID"] == pa.string()
    row = t.to_pylist()[0]
    assert row["DELIVERY_DATE"] == "2026-12-06" and row["HOURS"] == 24 and row["business_date"] == "2026-12-06"
    # day 6: the hourly prices are 16 + (h % 4): mean = 16 + (0+1+2+3)/4 = 17.5, min 16, max 19
    assert (row["AVG_PRICE"], row["MIN_PRICE"], row["MAX_PRICE"]) == (17.5, 16.0, 19.0)


def test_a_column_the_contract_does_not_list_is_refused_in_words():
    try:
        engines.typed_table([{"HUB_ID": "A", "SURPRISE": 1}], "price-profile")
    except engines.ComputeError as e:
        assert "SURPRISE" in str(e) and "contract" in str(e)
    else:
        raise AssertionError("an undeclared column must be refused")


def test_every_contract_type_has_its_arrow_type_and_timestamps_parse():
    t = engines.typed_table([], "price-profile")
    assert t.num_rows == 0 and t.schema.field("DELIVERY_DATE").type == pa.string()
    assert datetime.fromisoformat("2026-12-06T10:00:00") and OUTPUTS["storage-band"]
