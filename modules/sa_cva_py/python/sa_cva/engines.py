# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The sample's engines: ``SaCva`` writes kind ``sacva-capital`` and ``BaCva`` writes ``bacva-capital``, the entry points ``sa_cva.engines:<Class>``.

Each reads its input tables as the host hands them over (Arrow files, or the kernel pool's Arrow streams), asks the pure maths for the figures and returns the
rows of its kind. The capital is computed here, on the server side of the platform; nothing is computed in the console. A refusal is a ``ComputeError`` in
words. The module opens no lake. Facts are literals so the docs and the tests read them without importing this file."""
from __future__ import annotations

from datetime import date

from . import explain as _explain, maths, playground as _play
from .params import ParamsError, Rules
from .schema import OUTPUTS
from .version import VERSION

SOURCE = f"sa_cva_py {VERSION}"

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
    """The parameters: the request's ``parameters-file`` when given, else the file beside the package or in the module's pack."""
    try:
        return Rules.load(req.param("parameters-file"))
    except ParamsError as e:
        raise ComputeError(str(e)) from None


def typed_table(rows: list[dict], kind: str):
    """The rows of ``kind`` (a kind, or a Playground output) as a ``pyarrow.Table`` with its columns in order and the host's carriers (dates as text)."""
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


def _num(row: dict, key: str, what: str) -> float:
    v = row.get(key)
    if v is None:
        raise ComputeError(f"{what}: the column {key} is empty")
    return float(v)


def sens_of(rows: list[dict], as_of: str) -> list:
    out = []
    for r in rows:
        if str(r.get("business_date")) not in (as_of, "None"):
            continue
        name = r.get("REFERENCE_NAME") or r.get("COUNTERPARTY_ID") or ""
        quality = r.get("CREDIT_QUALITY") or ""
        out.append(maths.Sens(str(r["RISK_CLASS"]), str(r["SENS_TYPE"]), str(r["BUCKET"]), str(r["RISK_FACTOR"]), str(r["SENS_SOURCE"]),
                              _num(r, "SENSITIVITY", f"sensitivity {r.get('SENS_ID')}"), str(name) if r["RISK_CLASS"] == "CCS" else "",
                              str(quality) if r["RISK_CLASS"] == "CCS" else ""))
    return out


def exposures_of(rows: list[dict], as_of: str) -> list:
    return [maths.Exposure(str(r["NETTING_SET_ID"]), str(r["COUNTERPARTY_ID"]), str(r["SECTOR"]), str(r["CREDIT_QUALITY"]), _num(r, "EAD", f"netting set {r['NETTING_SET_ID']}"),
                           _num(r, "EFFECTIVE_MATURITY", f"netting set {r['NETTING_SET_ID']}"))
            for r in rows if str(r.get("business_date")) in (as_of, "None")]


def sacva_rows(result: maths.SaCvaResult, as_of: str, rules: Rules) -> list[dict]:
    """The output rows: TOTAL, one RISK_CLASS row a class and sensitivity type, a BUCKET row a bucket, a FACTOR row a factor."""
    def row(level, rc="", st="", bucket="", factor="", **v):
        rid = "-".join(x for x in ("SACVA", as_of.replace("-", ""), level, rc, st, bucket, factor) if x)
        return {"ROW_ID": rid, "business_date": as_of, "LEVEL": level, "RISK_CLASS": rc or None, "SENS_TYPE": st or None, "BUCKET": bucket or None,
                "RISK_FACTOR": factor or None, "WS_CVA": None, "WS_HDG": None, "WS": None, "K_B": None, "S_B": None, "CAPITAL": None,
                "PARAMS_VERSION": rules.version, "source": SOURCE, **v}
    rows = [row("TOTAL", CAPITAL=result.capital)]
    for c in result.classes:
        rows.append(row("RISK_CLASS", c.risk_class, c.sens_type, CAPITAL=c.capital))
        for b in c.buckets:
            rows.append(row("BUCKET", b.risk_class, b.sens_type, b.bucket, WS_CVA=b.ws_cva, WS_HDG=b.ws_hdg, WS=b.sum_ws, K_B=b.k_b, S_B=b.s_b))
            for f in b.factors:
                fid = "-".join(x for x in (f.name, f.factor, f.quality, f.raw_bucket if f.raw_bucket != f.bucket else "") if x)
                rows.append(row("FACTOR", f.risk_class, f.sens_type, b.bucket, fid, WS_CVA=f.ws_cva, WS_HDG=f.ws_hdg, WS=f.ws))
    return rows


def bacva_rows(result: maths.BaCvaResult, as_of: str, rules: Rules) -> list[dict]:
    d = as_of.replace("-", "")
    rows = [{"ROW_ID": f"BACVA-{d}-TOTAL", "business_date": as_of, "LEVEL": "TOTAL", "COUNTERPARTY_ID": None, "SCVA": result.sum_scva,
             "K_REDUCED": result.k_reduced, "CAPITAL": result.capital, "PARAMS_VERSION": rules.version, "source": SOURCE}]
    rows += [{"ROW_ID": f"BACVA-{d}-CP-{c.counterparty}", "business_date": as_of, "LEVEL": "COUNTERPARTY", "COUNTERPARTY_ID": c.counterparty, "SCVA": c.scva,
              "K_REDUCED": None, "CAPITAL": None, "PARAMS_VERSION": rules.version, "source": SOURCE} for c in result.counterparties]
    return rows


def playground_rules(req) -> Rules:
    """The parameters of a Playground request: the file's (or ``parameters-file``), with the request's what-if values."""
    try:
        return _play.what_if(rules_of(req), {n: req.param(n) for n in _play.WHAT_IF_PARAMS})
    except _play.PlaygroundError as e:
        raise ComputeError(str(e)) from None


def book_from(req) -> str:
    v = str(req.param("book-from") or "demo")
    if v not in _play.BOOK_FROM:
        raise ComputeError(f"book-from is one of {', '.join(_play.BOOK_FROM)} (found {v!r})")
    return v


class SaCva(_Engine):
    """SA-CVA capital (OSFI CAR 2027 Ch.8 para 43-54) of the supplied sensitivities, per risk class, bucket and factor."""
    kinds = ("sacva-capital", _play.SACVA_OUTPUT, _play.SACVA_BOOK)
    kind = "sacva-capital"
    playground = _play.SACVA_OUTPUT
    book = _play.SACVA_BOOK
    word = "SACVA"
    reads = ["cva-sensitivities"]
    worked = "SaCva('IR delta, USD 5Y, sensitivity 1000, risk weight 0.74%') = 7.4"
    version = "0.1.0"

    def compute(self, req, inputs, progress=None):
        if getattr(req, "kind", self.kind) == self.playground:
            return self.play(req, inputs)
        if getattr(req, "kind", self.kind) == self.book:
            return self.lake_book(req, inputs)
        as_of, rules = as_of_of(req), rules_of(req)
        sens = sens_of(read_rows(_need(inputs, "cva-sensitivities", self.kind)), as_of)
        if not sens:
            raise ComputeError(f"no sensitivities for {as_of} in cva-sensitivities")
        try:
            result = maths.sa_cva(sens, rules)
        except (maths.MathsError, ParamsError) as e:
            raise ComputeError(str(e)) from None
        rows = sacva_rows(result, as_of, rules)
        return _Result(tables={self.kind: typed_table(rows, self.kind)}, meta={"rows": len(rows), "capital": result.capital})

    def play(self, req, inputs):
        """The SA-CVA Playground: the demo book or the rows given (1 to 50), computed and explained step by step."""
        rules, where = playground_rules(req), book_from(req)
        as_of = str(req.param("as-of") or "")
        try:
            if where == "demo":
                book, src = _play.demo_book(), f"{SOURCE}: demo book {_play.demo_name()}"
            else:
                book, src = list(req.param("book") or []), f"{SOURCE}: the rows given"
            rows = _play.sacva_answer(book, rules, as_of, src)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        return _Result(tables={self.playground: typed_table(rows, self.playground)}, meta={"rows": len(rows), **_play.summary(rows)})

    def lake_book(self, req, inputs):
        """One netting set of the lake's sensitivities of a business date (the latest when none is given) as the Playground's grid rows."""
        ns = str(req.param("netting-set") or "")
        try:
            book, day = _play.book_of_lake(read_rows(_need(inputs, "cva-sensitivities", self.book)), str(req.param("as-of") or ""), ns)
            if len(book) > _play.MAX_ROWS:
                raise _play.PlaygroundError(f"netting set {ns} has {len(book)} sensitivities on {day}; the Playground holds at most {_play.MAX_ROWS}: open SACVA for it")
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        rows = _play.book_rows(book, day, f"{SOURCE}: netting set {ns} of {day} from the lake", ns)
        return _Result(tables={self.book: typed_table(rows, self.book)}, meta={"rows": len(rows)})

    @staticmethod
    def explain(sens, rules: Rules) -> list[str]:
        """The words behind every bucket of ``sens``."""
        return [_explain.explain_text(b, rules) for c in maths.sa_cva(sens, rules).classes for b in c.buckets]


class BaCva(_Engine):
    """Reduced BA-CVA capital (OSFI CAR 2027 Ch.8 para 15-16) of the supplied netting-set exposures."""
    kinds = ("bacva-capital", _play.BACVA_OUTPUT, _play.BACVA_BOOK)
    kind = "bacva-capital"
    playground = _play.BACVA_OUTPUT
    book = _play.BACVA_BOOK
    word = "BACVA"
    reads = ["cva-exposures"]
    worked = "BaCva('sovereign IG, EAD 1,000,000, maturity 1 year') = 2264.35"
    version = "0.1.0"

    def compute(self, req, inputs, progress=None):
        if getattr(req, "kind", self.kind) == self.playground:
            return self.play(req, inputs)
        if getattr(req, "kind", self.kind) == self.book:
            return self.lake_book(req, inputs)
        as_of, rules = as_of_of(req), rules_of(req)
        exposures = exposures_of(read_rows(_need(inputs, "cva-exposures", self.kind)), as_of)
        if not exposures:
            raise ComputeError(f"no netting sets for {as_of} in cva-exposures")
        try:
            result = maths.ba_cva(exposures, rules)
        except (maths.MathsError, ParamsError) as e:
            raise ComputeError(str(e)) from None
        rows = bacva_rows(result, as_of, rules)
        return _Result(tables={self.kind: typed_table(rows, self.kind)}, meta={"rows": len(rows), "capital": result.capital})

    def play(self, req, inputs):
        """The reduced BA-CVA beside the Playground: the netting sets of the demo book or the ones given, with the SA-CVA to BA-CVA ratio."""
        rules, where = playground_rules(req), book_from(req)
        as_of = str(req.param("as-of") or "")
        sa = req.param("sacva-total")
        try:
            if where == "demo":
                expo, src = _play.demo_exposures(), f"{SOURCE}: demo book {_play.demo_name()}"
            else:
                expo, src = list(req.param("exposures") or []), f"{SOURCE}: the netting sets given"
            rows = _play.bacva_answer(expo, rules, as_of, src, None if sa is None else float(sa))
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        return _Result(tables={self.playground: typed_table(rows, self.playground)}, meta={"rows": len(rows), "capital": rows[-1]["CAPITAL"]})

    def lake_book(self, req, inputs):
        """The lake's netting sets of a business date (the latest when none is given): one, or every one when no netting set is named."""
        ns = str(req.param("netting-set") or "")
        try:
            expo, day = _play.exposures_of_lake(read_rows(_need(inputs, "cva-exposures", self.book)), str(req.param("as-of") or ""), ns)
        except _play.PlaygroundError as e:
            raise ComputeError(str(e)) from None
        rows = _play.exposure_rows(expo, day, f"{SOURCE}: {('netting set ' + ns) if ns else 'every netting set'} of {day} from the lake")
        return _Result(tables={self.book: typed_table(rows, self.book)}, meta={"rows": len(rows)})


ENGINES = [SaCva, BaCva]
