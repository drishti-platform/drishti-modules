# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The pool's entry: ``compute(req, inputs, progress)`` reads the input frames as the kernel wrote them (Arrow streams), refuses in words, and
returns the rows of its kind as a table. The conformance run through the kernel's pool waits for the SDK rebuild after the i9f drill."""
from dataclasses import dataclass
from datetime import date

import pytest

pl = pytest.importorskip("polars", reason="the node's Python must have polars (python.host-requires)")
from conftest import hub_row, price_rows
from energy_analytics import engines


@dataclass
class Req:
    params: dict

    def param(self, name, default=None):
        return self.params.get(name, default)


class Inputs:
    def __init__(self, tmp_path, tables):
        self.files = {}
        for kind, rows in tables.items():
            p = tmp_path / f"{kind}.arrows"
            pl.DataFrame(rows).write_ipc_stream(p)
            self.files[kind] = str(p)

    def names(self):
        return sorted(self.files)

    def path(self, name):
        return self.files[name]


def six_days():
    rows = []
    for d in range(1, 7):
        rows += price_rows("A", f"2026-12-{d:02d}", [10.0 + d + (h % 4) for h in range(24)])
    return rows


def test_params_come_from_the_request_with_the_defaults_otherwise():
    p = engines.params_of(Req({"price-type": "REAL_TIME", "threshold": "55.5", "vol-window": 10}))
    assert (p.price_type, p.threshold, p.vol_window, p.peak_from) == ("REAL_TIME", 55.5, 10, 7)


def test_a_missing_or_bad_business_date_is_refused_in_words():
    with pytest.raises(engines.ComputeError, match="as-of"):
        engines.as_of_of(Req({}))
    assert engines.as_of_of(Req({"as-of": "2026-12-06"})) == date(2026, 12, 6)


def test_the_frames_are_read_from_the_arrow_files_the_kernel_wrote(tmp_path):
    inputs = Inputs(tmp_path, {"power-price": six_days(), "energy-hub": [hub_row("A", "AA")]})
    frames = engines.frames_of(inputs, engines.PriceProfile.reads)
    assert sorted(frames) == ["energy-hub", "power-price"] and frames["power-price"].height == 144


def test_an_engine_without_its_input_refuses_naming_it(tmp_path):
    with pytest.raises(engines.ComputeError, match="power-price"):
        engines.PriceVolatility().compute(Req({"as-of": "2026-12-06"}), Inputs(tmp_path, {}), None)


def test_compute_returns_the_rows_of_its_kind_as_a_table(tmp_path):
    pytest.importorskip("drishti_engine_python.contract", reason="the worker package is on the worker's path only")
    pytest.importorskip("pyarrow", reason="the worker package needs pyarrow")
    inputs = Inputs(tmp_path, {"power-price": six_days(), "energy-hub": [hub_row("A", "AA")]})
    res = engines.PriceProfile().compute(Req({"as-of": "2026-12-06"}), inputs, None)
    assert list(res.tables) == ["price-profile"] and res.meta["rows"] == 1
    assert "AVG_PRICE" in res.tables["price-profile"].column_names


def test_table_of_gives_explicit_arrow_types_never_large_or_view_types():
    pa = pytest.importorskip("pyarrow", reason="the worker package needs pyarrow")
    t = engines.table_of([{"HUB": "A", "N": 1, "X": 1.5, "OK": True, "NOTE": None}, {"HUB": "B", "N": 2, "X": None, "OK": False, "NOTE": {"k": 1}}])
    assert [(f.name, f.type) for f in t.schema] == [("HUB", pa.string()), ("N", pa.int64()), ("X", pa.float64()), ("OK", pa.bool_()), ("NOTE", pa.string())]
    assert t.column("NOTE").to_pylist() == [None, '{"k": 1}']


def test_each_engine_names_its_kind_for_the_pool():
    assert [e.kinds for e in engines.ENGINES] == [(e.kind,) for e in engines.ENGINES]
