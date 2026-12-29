# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Explain and the engines on a small hand-checked input: the words show the numbers of the maths, and the engines' rows equal the maths' answer."""
from __future__ import annotations

import sys
from pathlib import Path

import pyarrow as pa
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "python"))
from sa_cva import engines, explain, maths  # noqa: E402
from sa_cva.params import Rules  # noqa: E402

RULES = Rules.load()


class Req:
    def __init__(self, **p):
        self.p = p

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


def sens_row(i, rc, st, bucket, factor, source, amount, **extra):
    return {"SENS_ID": f"S{i}", "business_date": "2026-12-01", "COUNTERPARTY_ID": "CP1", "NETTING_SET_ID": "NS1", "RISK_CLASS": rc, "SENS_TYPE": st,
            "BUCKET": bucket, "RISK_FACTOR": factor, "SENS_SOURCE": source, "SENSITIVITY": amount, **extra}


ROWS = [sens_row(1, "IR", "DELTA", "USD", "1Y", "CVA", 1000.0), sens_row(2, "IR", "DELTA", "USD", "2Y", "CVA", 500.0),
        sens_row(3, "IR", "DELTA", "USD", "2Y", "HEDGE", 100.0), sens_row(4, "IR", "DELTA", "EUR", "5Y", "CVA", -200.0)]


def test_explain_shows_the_numbers_of_the_bucket():
    r = maths.sa_cva([maths.Sens("IR", "DELTA", "USD", "1Y", "CVA", 1000.0), maths.Sens("IR", "DELTA", "USD", "30Y", "CVA", 1500.0)], RULES)
    text = explain.explain_text(r.classes[0].buckets[0], RULES)
    assert "WS 1Y: RW 1.1100% x (CVA 1,000.00 - hedge 0.00) = 11.1000" in text and "rho(1Y, 30Y) = 0.3100" in text and "(capped)" in text
    e = explain.explain_bucket(r.classes[0].buckets[0], RULES)
    assert e["capped"] and e["k_b"] == r.classes[0].buckets[0].k_b and len(e["pairs"]) == 1


def test_the_sacva_engine_returns_the_rows_the_maths_gives(tmp_path):
    res = engines.SaCva().compute(Req(**{"as-of": "2026-12-01"}), In(tmp_path, {"cva-sensitivities": ROWS}), None)
    t = res.tables["sacva-capital"]
    assert [f.name for f in t.schema] == [n for n, _ in engines.OUTPUTS["sacva-capital"]]
    rows = t.to_pylist()
    expected = maths.sa_cva(engines.sens_of(ROWS, "2026-12-01"), RULES).capital
    total = [r for r in rows if r["LEVEL"] == "TOTAL"][0]
    assert total["CAPITAL"] == expected and total["PARAMS_VERSION"] == 1 and total["business_date"] == "2026-12-01"
    assert sum(1 for r in rows if r["LEVEL"] == "RISK_CLASS") == 1 and sum(1 for r in rows if r["LEVEL"] == "BUCKET") == 2
    assert sum(1 for r in rows if r["LEVEL"] == "FACTOR") == 3
    assert res.meta["capital"] == expected


def test_the_bacva_engine_returns_the_rows_the_maths_gives(tmp_path):
    exp = [{"NETTING_SET_ID": "N1", "business_date": "2026-12-01", "COUNTERPARTY_ID": "A", "SECTOR": "SOV", "CREDIT_QUALITY": "IG", "EAD": 1e6, "EFFECTIVE_MATURITY": 1.0}]
    rows = engines.BaCva().compute(Req(**{"as-of": "2026-12-01"}), In(tmp_path, {"cva-exposures": exp}), None).tables["bacva-capital"].to_pylist()
    r = maths.ba_cva(engines.exposures_of(exp, "2026-12-01"), RULES)
    assert [x["LEVEL"] for x in rows] == ["TOTAL", "COUNTERPARTY"] and rows[0]["CAPITAL"] == r.capital and rows[1]["SCVA"] == r.counterparties[0].scva


def test_the_engines_refuse_in_words(tmp_path):
    with pytest.raises(engines.ComputeError, match="as-of"):
        engines.SaCva().compute(Req(), In(tmp_path, {}), None)
    with pytest.raises(engines.ComputeError, match="cva-sensitivities, which is not there"):
        engines.SaCva().compute(Req(**{"as-of": "2026-12-01"}), In(tmp_path, {}), None)
    with pytest.raises(engines.ComputeError, match="no sensitivities for 2026-12-02"):
        engines.SaCva().compute(Req(**{"as-of": "2026-12-02"}), In(tmp_path, {"cva-sensitivities": ROWS}), None)
    bad = [sens_row(1, "IR", "DELTA", "USD", "7Y", "CVA", 1.0)]
    with pytest.raises(engines.ComputeError, match="not one of"):
        engines.SaCva().compute(Req(**{"as-of": "2026-12-01"}), In(tmp_path, {"cva-sensitivities": bad}), None)
    with pytest.raises(engines.ComputeError, match="contract does not list"):
        engines.typed_table([{"SURPRISE": 1}], "bacva-capital")


def test_the_engine_literals_are_what_the_pool_needs():
    assert [(e.kinds, e.kind, e.reads) for e in engines.ENGINES] == [(("sacva-capital", "sacva-playground", "sacva-book"), "sacva-capital", ["cva-sensitivities"]),
                                                                     (("bacva-capital", "bacva-playground", "bacva-book"), "bacva-capital", ["cva-exposures"])]
