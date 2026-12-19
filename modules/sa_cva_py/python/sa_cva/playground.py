# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The SA-CVA Playground's computation: a small book (1 to 50 sensitivity rows, or the netting sets of the BA-CVA), the capital of it by the module's
maths, and every figure the page shows, each step in words with its OSFI paragraph. The engines answer it as their ``sacva-playground`` and
``bacva-playground`` outputs, so the Playground's numbers are computed on the server; the page only draws them.

The book is the demo book (``playground-book.yaml``, the one home of the 25 rows the Playground opens with) or the rows the caller gives (the
grid, edited). A book of the lake is one netting set of a business date, read by the outputs ``sacva-book`` and ``bacva-book`` (they need the
input tables; the Playground outputs need none) and then given. A row that cannot be computed is refused in words naming its row.

The answer is one table, one row per thing shown, told apart by ``LEVEL``: ``ROW`` (a grid row with its weight and weighted sensitivity), ``FACTOR``
(a factor of a bucket, CVA and hedge added), ``PAIR`` (a pair of factors and its correlation), ``BUCKET`` (Σ WS, K_b with and without the hedge
term, S_b and the cap), ``CLASS`` (the terms across the buckets and the class capital), ``TOTAL`` (the capital, without the hedges, the buckets
capped), ``STEP`` (the explain ladder: weight, K_b, S_b per bucket, the class, the total) and ``PARAM`` (each parameter in use with its paragraph)."""
from __future__ import annotations

import math
from pathlib import Path

from . import explain, maths
from .params import WHAT_IF, ParamsError, Rules

BOOK_FILE = "playground-book.yaml"
MAX_ROWS = 50
SACVA_OUTPUT = "sacva-playground"
BACVA_OUTPUT = "bacva-playground"
SACVA_BOOK = "sacva-book"           # one netting set of the lake's cva-sensitivities as grid rows (the Playground's Load from the lake)
BACVA_BOOK = "bacva-book"           # the lake's cva-exposures of one netting set (or of every one) as netting-set rows
#: the fields of one grid row (the records parameter ``book`` of ``sacva-playground``)
BOOK_FIELDS = ("RISK_CLASS", "SENS_TYPE", "BUCKET", "RISK_FACTOR", "SENS_SOURCE", "SENSITIVITY", "REFERENCE_NAME", "CREDIT_QUALITY")
#: the fields of one netting set (the records parameter ``exposures`` of ``bacva-playground``)
EXPOSURE_FIELDS = ("NETTING_SET_ID", "COUNTERPARTY_ID", "SECTOR", "CREDIT_QUALITY", "EAD", "EFFECTIVE_MATURITY")
def field(name: str) -> str:
    """A column's name as a field of a records parameter (lower case and hyphens: ``RISK_CLASS`` is ``risk-class``)."""
    return name.lower().replace("_", "-")


def _columns(row: dict) -> dict:
    """A row given with record fields (``risk-class``) or with column names (``RISK_CLASS``), keyed by the column names."""
    return {str(k).upper().replace("-", "_"): v for k, v in row.items()}


#: the what-if parameters as the request names them, and the parameter each changes
WHAT_IF_PARAMS = {p.replace("_", "-"): p for p in WHAT_IF}
#: the request's ways to name the book
BOOK_FROM = ("demo", "given")

SACVA_COLUMNS = [
    ("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer"), ("RISK_CLASS", "string"), ("SENS_TYPE", "string"), ("BUCKET", "string"),
    ("RISK_FACTOR", "string"), ("REFERENCE_NAME", "string"), ("CREDIT_QUALITY", "string"), ("SENS_SOURCE", "string"), ("SENSITIVITY", "number"),
    ("S_HDG", "number"), ("RW", "number"), ("WS", "number"), ("WS_CVA", "number"), ("WS_HDG", "number"), ("K_B", "number"), ("K_B_NO_R", "number"),
    ("R_TERM", "number"), ("S_B", "number"), ("CAPPED", "boolean"), ("SUM_KB2", "number"), ("CROSS", "number"), ("ROOT_OWN", "number"),
    ("GAMMA", "number"), ("GAMMA_ADDS", "number"), ("M_CVA", "number"), ("M_ADDS", "number"), ("CAPITAL", "number"), ("CAPITAL_UNHEDGED", "number"),
    ("HEDGE_SAVES", "number"), ("SHARE", "number"), ("BUCKETS", "integer"), ("BUCKETS_CAPPED", "integer"), ("RHO", "number"), ("TERM", "number"),
    ("LABEL", "string"), ("FORMULA", "string"), ("VALUE", "number"), ("PARA", "string"), ("NOTE", "string"), ("EDITABLE", "boolean"),
    ("PARAMS_VERSION", "integer"), ("business_date", "date"), ("source", "string"),
]
BACVA_COLUMNS = [
    ("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer"), ("NETTING_SET_ID", "string"), ("COUNTERPARTY_ID", "string"), ("SECTOR", "string"),
    ("CREDIT_QUALITY", "string"), ("EAD", "number"), ("EFFECTIVE_MATURITY", "number"), ("DF", "number"), ("RW", "number"), ("SCVA", "number"),
    ("K_REDUCED", "number"), ("CAPITAL", "number"), ("RATIO", "number"), ("FORMULA", "string"), ("PARA", "string"), ("PARAMS_VERSION", "integer"),
    ("business_date", "date"), ("source", "string"),
]
SACVA_BOOK_COLUMNS = [("ROW_ID", "string"), ("ROW_NO", "integer"), ("NETTING_SET_ID", "string")] + [
    (f, "number" if f == "SENSITIVITY" else "string") for f in BOOK_FIELDS] + [("business_date", "date"), ("source", "string")]
BACVA_BOOK_COLUMNS = [("ROW_ID", "string"), ("ROW_NO", "integer")] + [
    (f, "number" if f in ("EAD", "EFFECTIVE_MATURITY") else "string") for f in EXPOSURE_FIELDS] + [("business_date", "date"), ("source", "string")]
COLUMNS = {SACVA_OUTPUT: SACVA_COLUMNS, BACVA_OUTPUT: BACVA_COLUMNS, SACVA_BOOK: SACVA_BOOK_COLUMNS, BACVA_BOOK: BACVA_BOOK_COLUMNS}


class PlaygroundError(ValueError):
    """A refusal in words: the book cannot be read or computed (the engines answer it as a ComputeError)."""


# ---- the demo book -------------------------------------------------------------------------------------------------------------------------
def book_path() -> Path:
    """The demo book: beside the package (the engine JAR carries it there), else the module's pack (a checkout)."""
    here = Path(__file__).resolve().parent
    for p in (here / BOOK_FILE, here.parent.parent / "packs" / "sa_cva_py" / "config" / BOOK_FILE):
        if p.is_file():
            return p
    raise PlaygroundError(f"{BOOK_FILE} was not found beside the sa_cva package or in the module's packs/sa_cva_py/config folder")


def _demo() -> dict:
    try:
        import yaml
    except ImportError:
        raise PlaygroundError("reading the demo book needs PyYAML in the worker's Python (it is not installed there)") from None
    return yaml.safe_load(book_path().read_text(encoding="utf-8"))


def demo_book() -> list[dict]:
    """The demo book's 25 sensitivity rows as grid rows (``BOOK_FIELDS``)."""
    out = []
    for r in _demo()["sensitivities"]:
        rc, st, b, f, src, amt = r[:6]
        out.append({"RISK_CLASS": rc, "SENS_TYPE": st, "BUCKET": str(b), "RISK_FACTOR": str(f), "SENS_SOURCE": src, "SENSITIVITY": float(amt),
                    "REFERENCE_NAME": r[6] if len(r) > 6 else None, "CREDIT_QUALITY": r[7] if len(r) > 7 else None})
    return out


def demo_exposures() -> list[dict]:
    """The demo book's netting sets (``EXPOSURE_FIELDS``)."""
    return [dict(zip(EXPOSURE_FIELDS, (ns, cp, sector, q, float(ead), float(m)))) for ns, cp, sector, q, ead, m in _demo()["exposures"]]


def demo_name() -> str:
    return str(_demo()["book"])


# ---- reading a book ------------------------------------------------------------------------------------------------------------------------
def _text(row: dict, key: str) -> str:
    v = row.get(key)
    return "" if v is None else str(v).strip()


def _number(row: dict, key: str, where: str) -> float:
    v = row.get(key)
    try:
        x = float(v)
    except (TypeError, ValueError):
        raise PlaygroundError(f"{where}: {key} must be a number (found {v!r})") from None
    if not math.isfinite(x):
        raise PlaygroundError(f"{where}: {key} must be a finite number (found {v!r})")
    return x


def sens_of_book(book: list[dict], rules: Rules) -> list[maths.Sens]:
    """The grid rows as the maths' sensitivities, each checked on its own so a refusal names its row (``row 7: ...``)."""
    if not book:
        raise PlaygroundError("the book has no rows: add a row, load a netting set from the lake or reset to the demo book")
    if len(book) > MAX_ROWS:
        raise PlaygroundError(f"the Playground holds at most {MAX_ROWS} rows; this book has {len(book)}: keep one netting set, or open SACVA for a whole day")
    out = []
    for i, r in enumerate(book, 1):
        r = _columns(r)
        where = f"row {i}"
        rc, st, b, f, src = (_text(r, k).upper() for k in ("RISK_CLASS", "SENS_TYPE", "BUCKET", "RISK_FACTOR", "SENS_SOURCE"))
        amount = _number(r, "SENSITIVITY", where)
        name, quality = (_text(r, "REFERENCE_NAME"), _text(r, "CREDIT_QUALITY").upper()) if rc == "CCS" else ("", "")
        if src not in ("CVA", "HEDGE"):
            raise PlaygroundError(f"{where}: the source must be CVA or HEDGE (found {src or 'nothing'!r})")
        if not b or not f:
            raise PlaygroundError(f"{where}: give the bucket and the risk factor")
        if rc == "CCS" and not name:
            raise PlaygroundError(f"{where}: a counterparty credit-spread row names its reference entity (the name column)")
        s = maths.Sens(rc, st, b, f, src, amount, name, quality)
        try:
            maths.aggregate([s], rules)
        except (maths.MathsError, ParamsError) as e:
            raise PlaygroundError(f"{where}: {e}") from None
        out.append(s)
    return out


def book_of_lake(rows: list[dict], as_of: str, netting_set: str) -> tuple[list[dict], str]:
    """One netting set of the cva-sensitivities rows as grid rows, for ``as_of`` (blank: the latest date the rows hold); the date used."""
    if not netting_set:
        raise PlaygroundError("name the netting set to load from the lake (netting-set, as NS-003): the Playground holds one small book")
    dates = sorted({str(r.get("business_date")) for r in rows if r.get("business_date") is not None})
    day = as_of or (dates[-1] if dates else "")
    picked = [r for r in rows if str(r.get("business_date")) == day and str(r.get("NETTING_SET_ID")) == netting_set]
    if not picked:
        raise PlaygroundError(f"the lake has no sensitivities of netting set {netting_set} on {day or 'any date'}"
                              + (f" (its dates: {', '.join(dates)})" if dates else " (cva-sensitivities is empty or not loaded)"))
    picked.sort(key=lambda r: str(r.get("SENS_ID")))
    book = [{"RISK_CLASS": r.get("RISK_CLASS"), "SENS_TYPE": r.get("SENS_TYPE"), "BUCKET": r.get("BUCKET"), "RISK_FACTOR": r.get("RISK_FACTOR"),
             "SENS_SOURCE": r.get("SENS_SOURCE"), "SENSITIVITY": r.get("SENSITIVITY"),
             "REFERENCE_NAME": (r.get("REFERENCE_NAME") or r.get("COUNTERPARTY_ID")) if r.get("RISK_CLASS") == "CCS" else None,
             "CREDIT_QUALITY": r.get("CREDIT_QUALITY") if r.get("RISK_CLASS") == "CCS" else None} for r in picked]
    return book, day


def exposures_of_lake(rows: list[dict], as_of: str, netting_set: str) -> tuple[list[dict], str]:
    """The cva-exposures rows of one netting set (blank: every netting set) for ``as_of`` (blank: the latest date)."""
    dates = sorted({str(r.get("business_date")) for r in rows if r.get("business_date") is not None})
    day = as_of or (dates[-1] if dates else "")
    picked = [r for r in rows if str(r.get("business_date")) == day and (not netting_set or str(r.get("NETTING_SET_ID")) == netting_set)]
    if not picked:
        raise PlaygroundError(f"the lake has no exposures of {('netting set ' + netting_set) if netting_set else 'any netting set'} on {day or 'any date'}")
    return [{k: r.get(k) for k in EXPOSURE_FIELDS} for r in sorted(picked, key=lambda r: str(r.get("NETTING_SET_ID")))], day


def book_rows(book: list[dict], day: str, source: str, netting_set: str) -> list[dict]:
    """The rows of ``sacva-book``: a lake book as the grid takes it."""
    return [{"ROW_ID": f"ROW-{i:03d}", "ROW_NO": i, "NETTING_SET_ID": netting_set, **{f: r.get(f) for f in BOOK_FIELDS},
             "SENSITIVITY": None if r.get("SENSITIVITY") is None else float(r["SENSITIVITY"]), "business_date": day or None, "source": source}
            for i, r in enumerate(book, 1)]


def exposure_rows(expo: list[dict], day: str, source: str) -> list[dict]:
    """The rows of ``bacva-book``: the lake's netting sets as the BA-CVA grid takes them."""
    return [{"ROW_ID": f"ROW-{i:03d}", "ROW_NO": i, **{f: r.get(f) for f in EXPOSURE_FIELDS},
             **{f: None if r.get(f) is None else float(r[f]) for f in ("EAD", "EFFECTIVE_MATURITY")}, "business_date": day or None, "source": source}
            for i, r in enumerate(expo, 1)]


def what_if(rules: Rules, params: dict) -> Rules:
    """The parameters with the request's what-if values (``m-cva``, ``hedging-disallowance-r``, ``ir-gamma``, ``fx-gamma``; absent: the file's)."""
    values = {pid: params[name] for name, pid in WHAT_IF_PARAMS.items() if params.get(name) is not None}
    try:
        return rules.with_values(values) if values else rules
    except ParamsError as e:
        raise PlaygroundError(str(e)) from None


# ---- the answer ----------------------------------------------------------------------------------------------------------------------------
def _blank(cols) -> dict:
    return {n: None for n, _ in cols}


def _params_in_use(rules: Rules, sens: list[maths.Sens], result: maths.SaCvaResult) -> list[dict]:
    """The parameters the book used, each with its value as text, its paragraph, its note and whether a what-if may change it."""
    classes = {s.risk_class for s in sens}
    ids = ["m_cva", "hedging_disallowance_r"]
    for c in result.classes:
        for b in c.buckets:
            ids.append(explain.weight_entry(rules, c.risk_class, c.sens_type, b.bucket))
        ids.append(explain.gamma_entry(c.risk_class))
    if "CCS" in classes:
        ids += ["ccs_delta_rho", "ccs_delta_tenors"]
    ids = list(dict.fromkeys(i for i in ids if i in rules.entries))
    used_ccs = sorted({(b.bucket, f.raw_bucket, f.quality) for c in result.classes if c.risk_class == "CCS" for b in c.buckets for f in b.factors})
    ccs_buckets = sorted({b.bucket for c in result.classes if c.risk_class == "CCS" for b in c.buckets}, key=lambda x: int(x))
    out = []
    for pid in ids:
        e = rules.entries[pid]
        if "value" in e:
            value, text = float(e["value"]), f"{float(e['value']):g}"
        elif pid in ("ir_delta_major", "ir_delta_other", "ir_vega", "fx_delta", "fx_vega"):
            value = None
            text = ", ".join(f"{o} {w:.2%}" for o, w in zip(e["order"], e["risk_weight"])) + ("; correlations of the table" if "correlation" in e else "")
        elif pid == "ccs_delta_risk_weight":
            value, text = None, ", ".join(f"bucket {rb} {q}: {float(e[q][rb]):.2%}" for _, rb, q in used_ccs)
        elif pid == "ccs_delta_gamma":
            pairs = [f"{a}-{b}" for i, a in enumerate(ccs_buckets) for b in ccs_buckets[i + 1:]]
            value, text = None, ", ".join(f"{p}: {float(e['pairs'][p]):g}" for p in pairs if p in e["pairs"]) or "one bucket: no pair"
        elif pid == "ccs_delta_rho":
            value, text = None, f"tenor {e['tenor_other']:g} × name {e['name_other']:g} × quality {e['quality_other']:g} (when they differ)"
        elif pid == "ccs_delta_tenors":
            value, text = None, ", ".join(e["tenors"])
        else:
            value, text = None, ""
        note = str(e.get("note") or "")
        if pid in rules.changed:
            note = f"what-if: the file's value is {rules.changed[pid]:g}. " + note
        out.append({"id": pid, "value": value, "text": text, "para": str(e["osfi"]), "note": note, "editable": pid in WHAT_IF})
    return out


def sacva_answer(book: list[dict], rules: Rules, as_of: str = "", source: str = "") -> list[dict]:
    """The rows of ``sacva-playground`` for a book of grid rows (see the module docstring for the levels)."""
    sens = sens_of_book(book, rules)
    try:
        result = maths.sa_cva(sens, rules)
        unhedged = maths.sa_cva([s for s in sens if s.source == "CVA"], rules)
    except (maths.MathsError, ParamsError) as e:
        raise PlaygroundError(str(e)) from None
    day = as_of or None
    rows: list[dict] = []

    def add(rid: str, level: str, **v) -> None:
        r = _blank(SACVA_COLUMNS)
        r.update(ROW_ID=rid, LEVEL=level, PARAMS_VERSION=rules.version, business_date=day, source=source, **v)
        rows.append(r)

    for i, s in enumerate(sens, 1):
        rw = rules.risk_weight(s.risk_class, s.sens_type, s.bucket, s.factor, s.quality)
        ws = rw * s.amount if s.source == "CVA" else -rw * s.amount
        add(f"ROW-{i:03d}", "ROW", ROW_NO=i, RISK_CLASS=s.risk_class, SENS_TYPE=s.sens_type, BUCKET=s.bucket, RISK_FACTOR=s.factor,
            REFERENCE_NAME=s.name or None, CREDIT_QUALITY=s.quality or None, SENS_SOURCE=s.source, SENSITIVITY=s.amount, RW=rw, WS=ws)
    n_buckets = sum(len(c.buckets) for c in result.classes)
    n_capped = sum(1 for c in result.classes for b in c.buckets if abs(b.sum_ws) > b.k_b)
    for c in result.classes:
        key = f"{c.risk_class}-{c.sens_type}"
        for b in c.buckets:
            e = explain.explain_bucket(b, rules)
            bkey = f"{key}-{b.bucket}"
            add(f"BUCKET-{bkey}", "BUCKET", RISK_CLASS=b.risk_class, SENS_TYPE=b.sens_type, BUCKET=b.bucket, WS=b.sum_ws, WS_CVA=b.ws_cva, WS_HDG=b.ws_hdg,
                K_B=b.k_b, K_B_NO_R=e["k_b_without_r"], R_TERM=e["r_term"], S_B=b.s_b, CAPPED=e["capped"], SUM_KB2=e["own"], CROSS=e["cross"],
                PARA=f"{explain.PARA_BUCKET}; {explain.PARA_CAP}")
            for j, f in enumerate(b.factors, 1):
                formula = (f"WS = {f.rw:.2%} × (CVA {explain.n2(f.s_cva)} − hedge {explain.n2(f.s_hdg)}) = {explain.n2(f.ws)}")
                add(f"FACTOR-{bkey}-{j:02d}", "FACTOR", ROW_NO=j, RISK_CLASS=f.risk_class, SENS_TYPE=f.sens_type, BUCKET=b.bucket, RISK_FACTOR=explain.label(f),
                    SENSITIVITY=f.s_cva, S_HDG=f.s_hdg, RW=f.rw, WS=f.ws, WS_CVA=f.ws_cva, WS_HDG=f.ws_hdg, FORMULA=formula, PARA=e["para_weights"])
            for j, p in enumerate(e["pairs"], 1):
                add(f"PAIR-{bkey}-{j:03d}", "PAIR", ROW_NO=j, RISK_CLASS=b.risk_class, SENS_TYPE=b.sens_type, BUCKET=b.bucket, LABEL=f"{p['a']} × {p['b']}",
                    RHO=p["rho"], TERM=p["term"])
            for st in explain.bucket_steps(b, rules):
                add(f"STEP-{bkey}-{st['step']}", "STEP", ROW_NO=st["step"], RISK_CLASS=b.risk_class, SENS_TYPE=b.sens_type, BUCKET=b.bucket, LABEL=st["title"],
                    FORMULA=st["formula"], VALUE=st["value"], PARA=st["para"], NOTE=st["note"], CAPPED=e["capped"])
        ce = explain.explain_class(c, rules)
        add(f"CLASS-{key}", "CLASS", RISK_CLASS=c.risk_class, SENS_TYPE=c.sens_type, SUM_KB2=ce["own"], CROSS=ce["cross"], ROOT_OWN=ce["root_own"],
            GAMMA=ce["gamma"], GAMMA_ADDS=ce["gamma_adds"], M_CVA=ce["m_cva"], M_ADDS=ce["m_adds"], CAPITAL=c.capital, BUCKETS=len(c.buckets),
            BUCKETS_CAPPED=ce["capped"], PARA=f"{ce['para_gamma']}; {ce['para_m']}")
        st = explain.class_step(c, rules)
        add(f"STEP-{key}-4", "STEP", ROW_NO=4, RISK_CLASS=c.risk_class, SENS_TYPE=c.sens_type, LABEL=st["title"], FORMULA=st["formula"], VALUE=st["value"],
            PARA=st["para"], NOTE=st["note"])
    te = explain.explain_total(result, unhedged)
    not_here = rules.table.get("not_in_this_release") or []
    add("TOTAL", "TOTAL", ROW_NO=len(book), CAPITAL=result.capital, CAPITAL_UNHEDGED=unhedged.capital, HEDGE_SAVES=te["hedges_save"], SHARE=te["share"],
        BUCKETS=n_buckets, BUCKETS_CAPPED=n_capped, M_CVA=rules.m_cva, PARA=explain.PARA_TOTAL,
        NOTE="Not in this release: " + " ".join(str(x) for x in not_here) if not_here else None)
    st = explain.total_step(result, unhedged)
    add("STEP-TOTAL-5", "STEP", ROW_NO=5, LABEL=st["title"], FORMULA=st["formula"], VALUE=st["value"], PARA=st["para"], NOTE=st["note"])
    for j, p in enumerate(_params_in_use(rules, sens, result), 1):
        add(f"PARAM-{p['id']}", "PARAM", ROW_NO=j, LABEL=p["id"], VALUE=p["value"], FORMULA=p["text"], PARA=p["para"], NOTE=p["note"], EDITABLE=p["editable"])
    return rows


def exposures_of_book(exposures: list[dict]) -> list[maths.Exposure]:
    if not exposures:
        raise PlaygroundError("there are no netting sets: give at least one (netting set, counterparty, sector, quality, EAD, maturity)")
    if len(exposures) > MAX_ROWS:
        raise PlaygroundError(f"the Playground holds at most {MAX_ROWS} netting sets; this book has {len(exposures)}")
    out = []
    for i, r in enumerate(exposures, 1):
        r = _columns(r)
        where = f"netting set row {i}"
        ns, cp = _text(r, "NETTING_SET_ID") or f"NS-{i}", _text(r, "COUNTERPARTY_ID")
        if not cp:
            raise PlaygroundError(f"{where}: give the counterparty")
        out.append(maths.Exposure(ns, cp, _text(r, "SECTOR").upper(), _text(r, "CREDIT_QUALITY").upper(), _number(r, "EAD", where),
                                  _number(r, "EFFECTIVE_MATURITY", where)))
    return out


def bacva_answer(exposures: list[dict], rules: Rules, as_of: str = "", source: str = "", sa_cva: float | None = None) -> list[dict]:
    """The rows of ``bacva-playground``: each netting set with its discount factor and weight, each counterparty's stand-alone CVA, and the total
    (with the SA-CVA to BA-CVA ratio when the SA-CVA figure of the same book is given)."""
    es = exposures_of_book(exposures)
    try:
        result = maths.ba_cva(es, rules)
    except (maths.MathsError, ParamsError) as e:
        raise PlaygroundError(str(e)) from None
    day = as_of or None
    rows: list[dict] = []

    def add(rid: str, level: str, **v) -> None:
        r = _blank(BACVA_COLUMNS)
        r.update(ROW_ID=rid, LEVEL=level, PARAMS_VERSION=rules.version, business_date=day, source=source, **v)
        rows.append(r)

    alpha, rho, ds = rules.ba("ba_cva_alpha"), rules.ba("ba_cva_rho"), rules.ba("ba_cva_discount_scalar")
    for i, e in enumerate(es, 1):
        df = maths.discount_factor(e.maturity, rules)
        rw = rules.ba_weight(e.sector, e.quality)
        add(f"ROW-{i:03d}", "ROW", ROW_NO=i, NETTING_SET_ID=e.netting_set, COUNTERPARTY_ID=e.counterparty, SECTOR=e.sector, CREDIT_QUALITY=e.quality,
            EAD=e.ead, EFFECTIVE_MATURITY=e.maturity, DF=df, RW=rw, FORMULA=f"M × EAD × DF = {e.maturity:g} × {explain.n2(e.ead)} × {df:.6f}",
            PARA=str(rules.entries["ba_cva_discount_rate"]["osfi"]))
    for i, c in enumerate(result.counterparties, 1):
        add(f"CP-{c.counterparty}", "COUNTERPARTY", ROW_NO=i, COUNTERPARTY_ID=c.counterparty, RW=c.rw, SCVA=c.scva,
            FORMULA=f"SCVA = RW / α × Σ M × EAD × DF = {c.rw:.2%} / {alpha:g} × … = {explain.n2(c.scva)}", PARA=str(rules.entries["ba_cva_risk_weight"]["osfi"]))
    ratio = (sa_cva / result.capital) if sa_cva is not None and result.capital else None
    add("TOTAL", "TOTAL", ROW_NO=len(es), SCVA=result.sum_scva, K_REDUCED=result.k_reduced, CAPITAL=result.capital, RATIO=ratio,
        FORMULA=(f"K_reduced = √( (ρ Σ SCVA)² + (1 − ρ²) Σ SCVA² ) = {explain.n2(result.k_reduced)}; capital = DS × K_reduced = {ds:g} × "
                 f"{explain.n2(result.k_reduced)} = {explain.n2(result.capital)}" + (f"; SA-CVA is {ratio:.2f} × BA-CVA" if ratio is not None else "")),
        PARA=f"{rules.entries['ba_cva_rho']['osfi']} (ρ = {rho:g}); {rules.entries['ba_cva_discount_scalar']['osfi']} (DS = {ds:g})")
    return rows


def summary(rows: list[dict]) -> dict:
    """The headline of a ``sacva-playground`` answer: capital, without the hedges, buckets capped of buckets, m_CVA."""
    t = next(r for r in rows if r["LEVEL"] == "TOTAL")
    return {"capital": t["CAPITAL"], "unhedged": t["CAPITAL_UNHEDGED"], "capped": t["BUCKETS_CAPPED"], "buckets": t["BUCKETS"], "m_cva": t["M_CVA"]}
