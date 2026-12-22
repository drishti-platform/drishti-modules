# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's engine: ``LargeExposures`` writes the kind ``large-exposures`` (entry point ``large_exposures.engines:LargeExposures``, engine id
``large-exposures``).

It reads its input tables as the host hands them over (Arrow files, or the kernel pool's Arrow streams), asks the pure maths for the figures and
returns the rows of its kind. A derivative's exposure is the SA-CCR exposure at default of its netting set: the sa-ccr engine's output
``saccr-ead`` when the SA-CCR module is installed (an optional input, read as the person who asks), else the EAD the bank supplied, and each
row says which. Its other outputs: ``le-explain`` (one counterparty or group step by step), ``le-osfi930`` (the two worksheets of the OSFI930
return), ``le-playground`` (Tier 1 and up to 50 counterparties and exposures, computed and explained) and ``le-demo-book`` (the Playground's
demo rows). The exposure is computed here, on the server side of the platform; nothing is computed in the console. A refusal is a
``ComputeError`` in words. The module opens no lake."""
from __future__ import annotations

from datetime import date

from . import maths, playground as _play, report
from .params import ParamsError, Rules
from .records import RecordError, capital_of, counterparty_of, exposure_of
from .schema import OUTPUTS
from .version import VERSION

SOURCE = f"large_exposures_py {VERSION}"
COUNTERPARTIES, EXPOSURES, CAPITAL, SACCR = "le-counterparties", "le-exposures", "le-capital", "saccr-ead"

try:                                                   # inside the host's worker: the worker package's engine contract
    from drishti_engine_python.contract import ComputeError, Engine as _Engine, Result as _Result
except ImportError:                                    # anywhere else (the tests, the CLI): the same names, nothing to run
    class ComputeError(Exception):
        """A refusal in words (the worker package's, when there is one)."""

    class _Engine:
        kinds: tuple = ()
        version = "0"

    class _Result:
        def __init__(self, rows=None, tables=None, meta=None, files=None):
            self.rows, self.tables, self.meta, self.files = rows or [], tables or {}, meta or {}, files or []


COLUMNS = {_play.OUTPUT: _play.PLAY_COLUMNS, _play.DEMO_BOOK: _play.BOOK_COLUMNS, _play.EXPLAIN: report.EXPLAIN_COLUMNS,
           _play.OSFI930: report.OSFI930_COLUMNS}


def read_rows(path: str) -> list[dict]:
    """One input table as a list of row dicts: the host's table files are Arrow files, the kernel's pool wrote Arrow streams."""
    import pyarrow as pa
    with open(path, "rb") as f:
        magic = f.read(6)
    with pa.OSFile(path, "rb") as src:
        t = pa.ipc.open_file(src).read_all() if magic == b"ARROW1" else pa.ipc.open_stream(src).read_all()
    return t.to_pylist()


def rules_of(req, what_ifs: bool = False) -> Rules:
    """The parameters (the request's ``parameters-file`` when given, else the file beside the package); with ``what_ifs`` (the Playground and
    the explanation), the request's what-if values over them. The kind and the return are always the file's."""
    try:
        rules = Rules.load(req.param("parameters-file") or None)
        return _play.what_if(rules, {n: req.param(n) for n in _play.WHAT_IF_PARAMS}) if what_ifs else rules
    except (ParamsError, _play.PlaygroundError) as e:
        raise ComputeError(str(e)) from None


def largest_of(req):
    v = req.param("largest")
    if v in (None, "", 0):
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        raise ComputeError(f"largest is a whole number from 1 to 500 (found {v!r}) [LEX-D21]") from None


def typed_table(rows: list[dict], kind: str):
    """The rows of ``kind`` as a ``pyarrow.Table`` with its columns in order and the host's carriers (dates as text)."""
    import pyarrow as pa
    cols = OUTPUTS[kind] if kind in OUTPUTS else COLUMNS[kind]
    names = {n for n, _ in cols}
    for r in rows:
        extra = sorted(set(r) - names)
        if extra:
            raise ComputeError(f"{kind}: the row has columns the contract does not list: {', '.join(extra)}")
    arrow = {"string": pa.string(), "date": pa.string(), "timestamp": pa.string(), "number": pa.float64(), "integer": pa.int64(), "boolean": pa.bool_()}
    return pa.table({n: pa.array([r.get(n) for r in rows], type=arrow[t]) for n, t in cols})


def _need(inputs, kind: str, output: str) -> str:
    if kind not in inputs.names():
        raise ComputeError(f"{output} reads the table {kind}, which is not there")
    return inputs.path(kind)


def _dates(rows: list[dict]) -> list[str]:
    return sorted({str(r.get("business_date")) for r in rows if r.get("business_date") is not None})


def saccr_map(rows: list[dict], as_of: str) -> dict:
    """The SA-CCR EAD of each netting set: the sa-ccr engine's NETTING_SET rows of the business date asked, else of the latest date before it
    (``{netting set: (EAD, date)}``); empty when the engine has none on or before it."""
    days = [d for d in _dates(rows) if d <= as_of]
    if not days:
        return {}
    day = days[-1]
    return {str(r["NETTING_SET_ID"]): (float(r["EAD"]), day) for r in rows
            if str(r.get("business_date")) == day and r.get("LEVEL") == "NETTING_SET" and r.get("NETTING_SET_ID") and r.get("EAD") is not None}


def book_of(cp_rows: list[dict], x_rows: list[dict], cap_rows: list[dict], as_of: str):
    """The capital, counterparties and exposures of one business date, read as the maths takes them; refused in words when a row cannot be read."""
    on = lambda rs: [r for r in rs if str(r.get("business_date")) in (as_of, "None")]           # noqa: E731
    caps = on(cap_rows)
    if len(caps) != 1:
        raise ComputeError(f"le-capital must hold one Tier 1 row for {as_of} (found {len(caps)}; its dates: {', '.join(_dates(cap_rows)) or 'none'}) [LEX-D16]")
    try:
        cap = capital_of(caps[0], f"capital row of {as_of}")
        cps = {c.cp_id: c for c in (counterparty_of(r) for r in on(cp_rows))}
        xs = [exposure_of(r) for r in on(x_rows)]
    except RecordError as e:
        raise ComputeError(str(e)) from None
    if not xs:
        raise ComputeError(f"no exposures for {as_of} in le-exposures (its dates: {', '.join(_dates(x_rows)) or 'none'}) [LEX-D18]")
    return cap, cps, xs


class LargeExposures(_Engine):
    """Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation, against Tier 1, its threshold and its limit."""
    kinds = ("large-exposures", _play.EXPLAIN, _play.OSFI930, _play.OUTPUT, _play.DEMO_BOOK)
    kind = "large-exposures"
    explain_output = _play.EXPLAIN
    osfi930 = _play.OSFI930
    playground = _play.OUTPUT
    demo_book_output = _play.DEMO_BOOK
    word = "LEX"
    reads = ["le-counterparties", "le-exposures", "le-capital"]
    optional = ["saccr-ead"]
    worked = "LargeExposures('Alder group, Tier 1 1,000,000,000: gross 352,000,000, mitigation 81,666,667; share of Tier 1 after mitigation') = 0.27033333"
    version = VERSION

    def compute(self, req, inputs, progress=None):
        kind = getattr(req, "kind", self.kind)
        if kind == self.playground:
            return self.play(req, inputs)
        if kind == self.demo_book_output:
            return self.demo_book(req, inputs)
        rules = rules_of(req, what_ifs=kind == self.explain_output)
        run, as_of = self.day(req, inputs, rules, kind)
        if kind == self.explain_output:
            return self.explain(req, run, as_of, rules)
        if kind == self.osfi930:
            rows = report.osfi930_rows(run, as_of, SOURCE)
            return _Result(tables={self.osfi930: typed_table(rows, self.osfi930)}, meta={"rows": len(rows)})
        rows = report.kind_rows(run, as_of, rules, SOURCE, OUTPUTS[self.kind])
        return _Result(tables={self.kind: typed_table(rows, self.kind)}, meta={"rows": len(rows), "breaches": run.breaches, "large": run.large_count})

    def day(self, req, inputs, rules: Rules, output: str) -> tuple[maths.Run, str]:
        """The run of one business date (``as-of``; blank: the latest date the exposures hold)."""
        cp_rows, x_rows = read_rows(_need(inputs, COUNTERPARTIES, output)), read_rows(_need(inputs, EXPOSURES, output))
        cap_rows = read_rows(_need(inputs, CAPITAL, output))
        v = req.param("as-of")
        if v:
            try:
                as_of = date.fromisoformat(str(v)).isoformat()
            except ValueError:
                raise ComputeError(f"give `as-of` as YYYY-MM-DD (found {v!r})") from None
        else:
            days = _dates(x_rows)
            if not days:
                raise ComputeError("le-exposures holds no rows [LEX-D18]")
            as_of = days[-1]
        cap, cps, xs = book_of(cp_rows, x_rows, cap_rows, as_of)
        saccr = saccr_map(read_rows(inputs.path(SACCR)), as_of) if SACCR in inputs.names() else None
        try:
            return maths.run(cap, cps, xs, rules, saccr, largest_of(req)), as_of
        except (maths.MathsError, ParamsError) as e:
            raise ComputeError(str(e)) from None

    def explain(self, req, run: maths.Run, as_of: str, rules: Rules):
        """One counterparty or group of the lake step by step: why grouped, gross, mitigation, exempt, the share of Tier 1, the threshold, the limit."""
        eid = str(req.param("entity") or "")
        if not eid:
            raise ComputeError("name the counterparty or group to explain (entity, as GRP-CP-001 or CP-007)")
        e = run.entity(eid) or run.entity_of(eid)
        if e is None:
            raise ComputeError(f"no counterparty or group {eid} on {as_of} [LEX-D20]")
        rows = report.explain_rows(run, e, rules, as_of, f"{SOURCE}: {e.entity_id} of {as_of} from the lake")
        return _Result(tables={self.explain_output: typed_table(rows, self.explain_output)}, meta={"rows": len(rows), "share": e.share})

    def play(self, req, inputs):
        """The Large Exposures Playground: Tier 1, counterparties and exposures (the demo book, or up to 50 of each given) computed and explained."""
        rules = rules_of(req, what_ifs=True)
        where = str(req.param("book-from") or "demo")
        try:
            if where == "demo":
                cap, cps, xs = _play.demo_book()
                src = f"{SOURCE}: {_play.demo_name()}"
            elif where == "given":
                given = req.param("capital") or [{}]
                cap, cps, xs = dict(given[0]) if given else {}, list(req.param("counterparties") or []), list(req.param("exposures") or [])
                src = f"{SOURCE}: the rows given"
            else:
                raise _play.PlaygroundError(f"book-from is demo or given (found {where!r})")
            rows = _play.answer(cap, cps, xs, rules, str(req.param("entity") or ""), largest_of(req), str(req.param("as-of") or ""), src)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        return _Result(tables={self.playground: typed_table(rows, self.playground)}, meta={"rows": len(rows)})

    def demo_book(self, req, inputs):
        """The demo book as the Playground's rows to edit (its capital, counterparties and exposures); it reads no table."""
        cap, cps, xs = _play.demo_book()
        rows = _play.book_rows(cap, cps, xs, f"{SOURCE}: {_play.demo_name()}")
        return _Result(tables={self.demo_book_output: typed_table(rows, self.demo_book_output)}, meta={"rows": len(rows)})


ENGINES = [LargeExposures]
