# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's engines: one class per output kind, the entry points the module's functions.yaml lists as ``energy_analytics.engines:<Class>``.

Each class carries its facts as literals (kind, command word, the energy_markets tables it reads) and its first docstring line is what the
docs say it does: tools/functions_doc.py reads this file (without importing it) and writes the engines table of the README and GUIDE, and
tests/test_energy_analytics_py_engines.py proves the literals equal the registry. The maths stays in the analytic modules.

The kernel runs these in its Python worker pool (module.yaml ``python:``): ``compute`` is handed the energy_markets tables as Arrow frames (read as the
caller, row rules applied) and returns the rows of its kind as a frame; the kernel writes the produced kind, only on success. The module opens no lake."""
from __future__ import annotations

import json
from dataclasses import fields
from datetime import date

import polars as pl

from . import correlation, duration, loadfit, mix, price_profile, storage, volatility
from .base import SOURCE, Context, MissingInput, Params

try:                                                   # inside the host's worker: the worker package's engine contract
    from drishti_engine_python.contract import ComputeError, Engine as _PoolEngine, Result as _PoolResult
except ImportError:                                    # anywhere else (the tests, the CLI): the same names, nothing to run
    class ComputeError(Exception):
        """A refusal in words (the worker package's, when there is one)."""

    class _PoolEngine:
        kinds: tuple = ()
        version = "0"

    class _PoolResult:
        def __init__(self, rows=None, tables=None, meta=None, files=None):
            self.rows, self.tables, self.meta, self.files = rows or [], tables or {}, meta or {}, files or []


def params_of(req) -> Params:
    """The analytics' constants from the request's parameters (``price-type``, ``threshold``, ``vol-window`` ...); the defaults otherwise."""
    given = {}
    for f in fields(Params):
        for name in (f.name.replace("_", "-"), f.name):
            v = req.param(name)
            if v is not None:
                default = getattr(Params, f.name)
                given[f.name] = tuple(v) if isinstance(default, tuple) else type(default)(v)
                break
    return Params(**given)


def as_of_of(req) -> date:
    """The business date asked for (``as-of``); a refusal in words when it is missing or not a date."""
    v = req.param("as-of")
    try:
        return date.fromisoformat(str(v))
    except ValueError:
        raise ComputeError(f"the request names no business date: give `as-of` as YYYY-MM-DD (found {v!r})") from None


def read_frame(path: str):
    """One input as a polars frame: the host's table files are Arrow files, the kernel's pool wrote Arrow streams; either is read the same way."""
    with open(path, "rb") as f:
        magic = f.read(6)
    return pl.read_ipc(path) if magic == b"ARROW1" else pl.read_ipc_stream(path)


def frames_of(inputs, kinds) -> dict:
    """The input frames the engine reads, from the Arrow files the host wrote (polars reads them without pyarrow)."""
    return {k: read_frame(inputs.path(k)) for k in kinds if k in inputs.names()}


def typed_table(rows: list[dict], kind: str):
    """The rows of ``kind`` as a ``pyarrow.Table`` with the columns of the kind's contract in its order (schema.py) and the host's carriers: dates and
    timestamps as ISO text (the Data Protocol's carrier, which the host's table files require), numbers float64, integers int64, booleans bool, text
    string. A row key the contract does not list is a refusal in words (a column nobody declared)."""
    import pyarrow as pa
    from .schema import OUTPUTS
    spec = OUTPUTS[kind]
    extra = sorted({k for r in rows for k in r} - {n for n, _ in spec})
    if extra:
        raise ComputeError(f"the rows of {kind} carry {', '.join(extra)}, which its contract does not list")
    text = lambda v: v if isinstance(v, str) else v.isoformat() if hasattr(v, "isoformat") else json.dumps(v, ensure_ascii=False)  # noqa: E731
    make = {"date": text, "timestamp": text, "number": float, "integer": int, "boolean": bool, "string": text}
    arrow = {"date": pa.string(), "timestamp": pa.string(), "number": pa.float64(), "integer": pa.int64(), "boolean": pa.bool_(), "string": pa.string()}
    cols = []
    for name, t in spec:
        vals = []
        for r in rows:
            v = clean(r.get(name)) if t not in ("date", "timestamp") else r.get(name)
            vals.append(None if v is None or (isinstance(v, float) and v != v) else make[t](v))
        cols.append(pa.array(vals, arrow[t]))
    return pa.table(cols, names=[n for n, _ in spec])


def table_of(rows: list[dict]):
    """The rows of one kind as a ``pyarrow.Table``: a column per key (first-seen order), typed from its values (bool, int, float, else text) with
    explicit types (``bool``, ``int64``, ``float64``, ``string``). Never ``polars.to_arrow()``: it can give ``large_string`` or ``string_view``,
    which the host's table files do not carry."""
    import pyarrow as pa
    names = list(dict.fromkeys(k for r in rows for k in r))
    cols = []
    for n in names:
        vals = [clean(r.get(n)) for r in rows]
        seen = [v for v in vals if v is not None]
        if seen and all(isinstance(v, bool) for v in seen):
            cols.append(pa.array(vals, pa.bool_()))
        elif seen and all(isinstance(v, int) and not isinstance(v, bool) for v in seen):
            cols.append(pa.array(vals, pa.int64()))
        elif seen and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in seen):
            cols.append(pa.array([None if v is None else float(v) for v in vals], pa.float64()))
        else:
            cols.append(pa.array([None if v is None else v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for v in vals], pa.string()))
    return pa.table(cols, names=names)


def clean(v):
    """A value as the JSONL standard wrote it: dates as ISO text, NaN and infinity as null, floats to six places."""
    if isinstance(v, float):
        return None if v != v or v in (float("inf"), float("-inf")) else round(v, 6)
    if isinstance(v, date):
        return v.isoformat()
    return v


class Engine(_PoolEngine):
    """A named analytic: ``rows(ctx)`` returns the rows of its kind for the context's business date; ``compute`` is the pool's entry."""

    kind = ""
    word = ""
    reads: list[str] = []
    optional: list[str] = []                           # the reads the engine answers without (the descriptor says so; the rest are required)
    module = None
    version = SOURCE

    kinds: tuple = ()

    def __init_subclass__(cls, **kw):                  # the pool reads ``kinds`` from the class
        super().__init_subclass__(**kw)
        cls.kinds = (cls.kind,)

    @classmethod
    def rows(cls, ctx: Context) -> list[dict]:
        return [{k: clean(v) for k, v in r.items()} for r in cls.module.build(ctx)]

    def compute(self, req, inputs, progress):
        ctx = Context(frames=frames_of(inputs, self.reads), as_of=as_of_of(req), p=params_of(req))
        try:
            rows = self.rows(ctx)
        except MissingInput as e:
            raise ComputeError(str(e)) from None
        return _PoolResult(tables={self.kind: typed_table(rows, self.kind)}, meta={"kind": self.kind, "rows": len(rows), "source": SOURCE})


class PriceProfile(Engine):
    """Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold."""

    worked = "PriceProfile('hourly prices 1 to 24 on 2026-12-02') = 12.5"

    kind, word, reads, module = "price-profile", "PPROF", ["power-price", "energy-hub"], price_profile
    optional = ["energy-hub"]


class PriceVolatility(Engine):
    """Per hub: the rolling annualised volatility of the daily log changes of the daily average price."""

    worked = "PriceVolatility('daily average prices 100, 105, 110.25') = 0.0"

    kind, word, reads, module = "price-volatility", "PVOL", ["power-price"], volatility


class HubCorrelation(Engine):
    """The pairwise Pearson correlation of the hubs' daily average prices over a window."""

    worked = "HubCorrelation('hub A daily 10, 12, 11, 15, 14, 18', 'hub C the negatives') = -1.0"

    kind, word, reads, module = "hub-correlation", "HCORR", ["power-price"], correlation


class PriceDuration(Engine):
    """Per hub and month: the price duration curve at percentiles 0 to 100 and the share of hours at or above each level."""

    worked = "PriceDuration('hourly prices 0 to 24', 95) = 22.8"

    kind, word, reads, module = "price-duration", "PDUR", ["power-price"], duration


class MixShare(Engine):
    """Per operator area and day: each fuel's share of the generation and the area's low-carbon share."""

    worked = "MixShare('wind 300, gas 800, storage -200 MWh', 'wind') = 33.3333"

    kind, word, reads, module = "mix-share", "MIXSH", ["generation-mix", "energy-hub"], mix
    optional = ["energy-hub"]


class LoadPriceFit(Engine):
    """Per hub and month: the straight-line fit of the hourly price on the hourly load of the hub's area."""

    worked = "LoadPriceFit('price = 0.01 * load + 5') = 0.01"

    kind, word, reads, module = "load-price-fit", "LPFIT", ["power-price", "power-load", "energy-hub"], loadfit


class StorageBand(Engine):
    """The latest weekly gas storage of each region against the min, max and average of earlier years for the same week."""

    worked = "StorageBand('1000 Bcf against earlier years 900 and 1100') = 'WITHIN'"

    kind, word, reads, module = "storage-band", "SBAND", ["gas-storage"], storage


ENGINES = [PriceProfile, PriceVolatility, HubCorrelation, PriceDuration, MixShare, LoadPriceFit, StorageBand]
