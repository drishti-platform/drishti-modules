# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module's engine: ``SaCcr`` writes the kind ``saccr-ead`` (entry point ``sa_ccr.engines:SaCcr``, engine id ``sa-ccr``).

It reads its input tables as the host hands them over (Arrow files, or the kernel pool's Arrow streams), asks the pure maths for the figures and
returns the rows of its kind. Its other outputs: ``saccr-playground`` (one netting set of 1 to 50 trades, computed and explained), ``saccr-book``
(a netting set of the lake as the Playground's rows), ``saccr-explain`` (one netting set of the lake step by step) and ``saccr-proxy`` (the
supervisory scale of the exposure what-if's and the pre-deal check's candidates, which Banking asks by engine id). The exposure is computed here,
on the server side of the platform; nothing is computed in the console. A refusal is a ``ComputeError`` in words. The module opens no lake."""
from __future__ import annotations

from datetime import date

from . import maths, playground as _play
from .params import ParamsError, Rules
from .records import RecordError, set_of, trade_of
from .schema import OUTPUTS
from .version import VERSION

SOURCE = f"sa_ccr_py {VERSION}"
TRADES = "saccr-trades"
SETS = "saccr-netting-sets"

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


def read_rows(path: str) -> list[dict]:
    """One input table as a list of row dicts: the host's table files are Arrow files, the kernel's pool wrote Arrow streams."""
    import pyarrow as pa
    with open(path, "rb") as f:
        magic = f.read(6)
    with pa.OSFile(path, "rb") as src:
        t = pa.ipc.open_file(src).read_all() if magic == b"ARROW1" else pa.ipc.open_stream(src).read_all()
    return t.to_pylist()


def as_of_of(req) -> str:
    v = req.param("as-of")
    try:
        return date.fromisoformat(str(v)).isoformat()
    except ValueError:
        raise ComputeError(f"the request names no business date: give `as-of` as YYYY-MM-DD (found {v!r})") from None


def rules_of(req) -> Rules:
    """The parameters: the request's ``parameters-file`` when given, else the file beside the package."""
    try:
        return Rules.load(req.param("parameters-file") or None)
    except ParamsError as e:
        raise ComputeError(str(e)) from None


def what_if_rules(req) -> Rules:
    """The parameters of a request with its what-if values (``alpha``, ``multiplier-floor``, ``supervisory-duration-rate``)."""
    try:
        return _play.what_if(rules_of(req), {n: req.param(n) for n in _play.WHAT_IF_PARAMS})
    except _play.PlaygroundError as e:
        raise ComputeError(str(e)) from None


def typed_table(rows: list[dict], kind: str):
    """The rows of ``kind`` (the kind, or another output) as a ``pyarrow.Table`` with its columns in order and the host's carriers (dates as text)."""
    import pyarrow as pa
    cols = OUTPUTS[kind] if kind in OUTPUTS else _play.COLUMNS[kind]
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


def _on(rows: list[dict], as_of: str) -> list[dict]:
    return [r for r in rows if str(r.get("business_date")) in (as_of, "None")]


def book_of(set_rows: list[dict], trade_rows: list[dict], as_of: str) -> tuple[list, list]:
    """The netting sets and trades of one business date, read as the maths takes them; a row that cannot be read is refused naming it."""
    try:
        sets = [set_of(r, f"netting set row {r.get('NETTING_SET_ID')}") for r in _on(set_rows, as_of)]
        trades = [trade_of(r, str(r.get("NETTING_SET_ID") or ""), f"trade {r.get('TRADE_ID')}") for r in _on(trade_rows, as_of)]
    except RecordError as e:
        raise ComputeError(str(e)) from None
    bad = [t.trade_id for t in trades if not t.netting_set]
    if bad:
        raise ComputeError(f"trades without a netting set (NETTING_SET_ID): {', '.join(bad[:5])} [SACCR-D19]")
    return sets, trades


def intake_finding(sets: list, trades: list, as_of: str) -> dict:
    """The intake as a data quality finding of the netting sets (the engine API's findings, kept by Drishti's data quality): the netting sets
    of the date that no trade of the date names (an EAD of zero: often a trade feed that is late or cut). Counts and up to 20 netting set ids,
    never a value; a warn. A trade naming a set with no terms row is refused before this (SACCR-D15)."""
    used = {t.netting_set for t in trades}
    empty = sorted(x.netting_set for x in sets if x.netting_set not in used)
    words = (f"{len(empty)} of {len(sets)} netting sets have no trade on {as_of}: their EAD is zero" if empty
             else f"every one of the {len(sets)} netting sets has a trade on {as_of}")
    return {"kind": SETS, "date": as_of, "rule": "netting-set-has-trades", "onFail": "warn", "checked": len(sets), "failing": len(empty),
            "words": words, "sampleKeys": empty[:20]}


def ead_rows(results: list, as_of: str, rules: Rules) -> list[dict]:
    """The rows of ``saccr-ead``: TOTAL, each asset class across the netting sets, COUNTERPARTY, NETTING_SET (with its margin terms), and each
    set's ASSET_CLASS and HEDGING_SET add-ons."""
    d = as_of.replace("-", "")

    def row(level, rid, **v):
        base = {n: None for n, _ in OUTPUTS["saccr-ead"]}
        base.update(ROW_ID=f"SACCR-{d}-{rid}", business_date=as_of, LEVEL=level, PARAMS_VERSION=rules.version, source=SOURCE)
        base.update(v)
        return base

    rows = [row("TOTAL", "TOTAL", EAD=sum(r.ead for r in results), RC=sum(r.rc for r in results), PFE=sum(r.pfe for r in results),
                ADDON=sum(r.addon for r in results), NETTING_SETS=len(results), TRADES=sum(len(r.trades) for r in results))]
    for ac in maths.ORDER:                                  # each asset class across the netting sets: the sum of their add-ons (before each set's multiplier)
        mine = [a for r in results for a in r.classes if a.asset_class == ac]
        if mine:
            rows.append(row("ASSET_CLASS", f"CLASS-{ac}", ASSET_CLASS=ac, ADDON=sum(a.addon for a in mine),
                            NETTING_SETS=sum(1 for r in results if any(a.asset_class == ac for a in r.classes))))
    by_cp: dict = {}
    for r in results:
        by_cp.setdefault(r.netting_set.counterparty or "", []).append(r)
    for cp in sorted(by_cp):
        rs = by_cp[cp]
        rows.append(row("COUNTERPARTY", f"CP-{cp or 'NONE'}", COUNTERPARTY_ID=cp or None, EAD=sum(r.ead for r in rs), RC=sum(r.rc for r in rs),
                        PFE=sum(r.pfe for r in rs), ADDON=sum(r.addon for r in rs), NETTING_SETS=len(rs), TRADES=sum(len(r.trades) for r in rs)))
    for r in results:
        ns = r.netting_set
        common = {"COUNTERPARTY_ID": ns.counterparty or None, "NETTING_SET_ID": ns.netting_set}
        rows.append(row("NETTING_SET", f"NS-{ns.netting_set}", **common, MARGINED=ns.margined, THRESHOLD=ns.threshold if ns.margined else None,
                        MTA=ns.mta if ns.margined else None, NICA=ns.nica, V=r.v, C=r.c, RC=r.rc, ADDON=r.addon,
                        MULTIPLIER=r.multiplier, PFE=r.pfe, EAD=r.ead, EAD_UNMARGINED=r.ead_unmargined, CAPPED=r.capped,
                        MPOR=r.mpor if ns.margined else None, NETTING_SETS=1, TRADES=len(r.trades)))
        for a in r.classes:
            rows.append(row("ASSET_CLASS", f"NS-{ns.netting_set}-{a.asset_class}", **common, MARGINED=ns.margined, ASSET_CLASS=a.asset_class, ADDON=a.addon))
            for h in a.hedging_sets:
                rows.append(row("HEDGING_SET", f"NS-{ns.netting_set}-{a.asset_class}-{h.key}", **common, MARGINED=ns.margined, ASSET_CLASS=a.asset_class,
                                HEDGING_SET=h.key, EFFECTIVE_NOTIONAL=h.effective_notional, ADDON=h.addon))
    return rows


class SaCcr(_Engine):
    """SA-CCR exposure at default (OSFI CAR Ch.7 para 93-162) of the supplied trades and margin terms, per netting set, asset class and hedging set."""
    kinds = ("saccr-ead", _play.OUTPUT, _play.BOOK, _play.DEMO_BOOK, _play.EXPLAIN, _play.PROXY)
    kind = "saccr-ead"
    playground = _play.OUTPUT
    book = _play.BOOK
    demo_book_output = _play.DEMO_BOOK
    explain_output = _play.EXPLAIN
    proxy = _play.PROXY
    word = "SACCR"
    reads = ["saccr-trades", "saccr-netting-sets"]
    worked = "SaCcr('FX forward EURUSD 10,000,000, 1 year, unmargined, MTM 0') = 560000"
    version = VERSION

    def compute(self, req, inputs, progress=None):
        kind = getattr(req, "kind", self.kind)
        if kind == self.playground:
            return self.play(req, inputs)
        if kind == self.book:
            return self.lake_book(req, inputs)
        if kind == self.demo_book_output:
            return self.demo_book(req, inputs)
        if kind == self.explain_output:
            return self.explain(req, inputs)
        if kind == self.proxy:
            return self.scales(req, inputs)
        rules = rules_of(req)
        set_rows, trade_rows = read_rows(_need(inputs, SETS, self.kind)), read_rows(_need(inputs, TRADES, self.kind))
        as_of = as_of_of(req) if req.param("as-of") else _play.latest(set_rows, "")[0]     # blank: the latest date the netting sets hold
        sets, trades = book_of(set_rows, trade_rows, as_of)
        if not sets:
            raise ComputeError(f"no netting sets for {as_of or 'any date'} in {SETS} [SACCR-D21]")
        try:
            results = maths.ead_all(sets, trades, rules)
        except (maths.MathsError, ParamsError) as e:
            raise ComputeError(str(e)) from None
        rows = ead_rows(results, as_of, rules)
        return _Result(tables={self.kind: typed_table(rows, self.kind)},
                       meta={"rows": len(rows), "ead": rows[0]["EAD"], "findings": [intake_finding(sets, trades, as_of)]})

    def play(self, req, inputs):
        """The SA-CCR Playground: one netting set (the demo book, or the terms and 1 to 50 trades given) computed and explained step by step."""
        rules = what_if_rules(req)
        as_of = str(req.param("as-of") or "")
        where = str(req.param("book-from") or "demo")
        try:
            if where == "demo":
                terms, book = _play.demo_book()
                src = f"{SOURCE}: demo book {_play.demo_name()}"
            elif where == "given":
                given = req.param("terms") or [{}]
                terms, book, src = dict(given[0]) if given else {}, list(req.param("book") or []), f"{SOURCE}: the rows given"
            else:
                raise _play.PlaygroundError(f"book-from is demo or given (found {where!r})")
            rows = _play.answer(terms, book, rules, as_of, src)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        s = next(r for r in rows if r["LEVEL"] == "SET")
        return _Result(tables={self.playground: typed_table(rows, self.playground)}, meta={"rows": len(rows), "ead": s["EAD"]})

    def demo_book(self, req, inputs):
        """The demo book as the Playground's rows to edit (its netting set's terms and its trades); it reads no table."""
        terms, trades = _play.demo_book()
        rows = _play.book_rows(terms, trades, "", f"{SOURCE}: {_play.demo_name()}")
        return _Result(tables={self.demo_book_output: typed_table(rows, self.demo_book_output)}, meta={"rows": len(rows)})

    def lake_book(self, req, inputs):
        """One netting set of the lake (its terms and trades of a business date, the latest when none is given) as the Playground's rows to edit."""
        ns = str(req.param("netting-set") or "")
        try:
            terms, trades, day = _play.book_of_lake(read_rows(_need(inputs, SETS, self.book)), read_rows(_need(inputs, TRADES, self.book)),
                                                    str(req.param("as-of") or ""), ns)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        rows = _play.book_rows(terms, trades, day, f"{SOURCE}: netting set {ns} of {day} from the lake")
        return _Result(tables={self.book: typed_table(rows, self.book)}, meta={"rows": len(rows)})

    def explain(self, req, inputs):
        """One netting set of the lake step by step: V and C, RC, each trade, each asset class, the multiplier, PFE and EAD, each with its paragraph."""
        ns = str(req.param("netting-set") or "")
        if not ns:
            raise ComputeError("name the netting set to explain (netting-set, as NS-0003)")
        set_rows, trade_rows = read_rows(_need(inputs, SETS, self.explain_output)), read_rows(_need(inputs, TRADES, self.explain_output))
        day, dates = _play.latest(set_rows, str(req.param("as-of") or ""))
        sets, trades = book_of([r for r in set_rows if str(r.get("NETTING_SET_ID")) == ns], trade_rows, day)
        if not sets:
            raise ComputeError(f"the lake has no netting set {ns} on {day or 'any date'}" + (f" (its dates: {', '.join(dates)})" if dates else ""))
        rules = what_if_rules(req)
        try:
            r = maths.netting_set_ead(sets[0], [t for t in trades if t.netting_set == ns], rules)
        except (maths.MathsError, ParamsError) as e:
            raise ComputeError(str(e)) from None
        rows = _play.explain_rows(r, rules, day, f"{SOURCE}: netting set {ns} of {day} from the lake")
        return _Result(tables={self.explain_output: typed_table(rows, self.explain_output)}, meta={"rows": len(rows), "ead": r.ead})

    def scales(self, req, inputs):
        """The supervisory scale SF x d x |delta| of each candidate of the exposure what-if and the pre-deal check (Drishti's own proxy on SA-CCR's
        factors): the class read from the candidate's asset-class words, d its notional times the supervisory duration for interest rate."""
        try:
            rows = _play.proxy_rows(list(req.param("candidates") or []), rules_of(req), SOURCE)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        return _Result(tables={self.proxy: typed_table(rows, self.proxy)}, meta={"rows": len(rows)})


ENGINES = [SaCcr]
