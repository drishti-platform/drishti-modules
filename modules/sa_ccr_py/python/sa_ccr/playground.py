# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The SA-CCR Playground's answer: a netting set of 1 to 50 trades with its margin terms, computed by the module's maths, and every figure the
page shows, each step in words with its paragraph. The engine answers it as its ``saccr-playground`` output, so the Playground's numbers are
computed on the server; the page only draws them.

The book is the demo book (``playground-book.yaml``) or the rows the caller gives (the grid, edited); a netting set of the lake is read by the
output ``saccr-book`` and then given. A row that cannot be computed is refused in words naming its row.

The answer is one table, one row per thing shown, told apart by ``LEVEL``: ``TRADE`` (each trade's SD, d, delta, MF and D), ``PART`` (an IR
maturity bucket, an FX pair, a credit or equity entity, a commodity type), ``HEDGING_SET``, ``ASSET_CLASS``, ``SET`` (V, C, RC, the add-on, the
multiplier, PFE, EAD, margined and unmargined, the cap), ``STEP`` (the explain ladder) and ``PARAM`` (each parameter in use with its paragraph)."""
from __future__ import annotations

from pathlib import Path

from . import explain, maths
from .params import WHAT_IF, ParamsError, Rules
from .records import SET_FIELDS, TRADE_FIELDS, RecordError, columns, number, set_of, trade_of

BOOK_FILE = "playground-book.yaml"
MAX_ROWS = 50
MAX_CANDIDATES = 200
OUTPUT = "saccr-playground"
BOOK = "saccr-book"
EXPLAIN = "saccr-explain"
PROXY = "saccr-proxy"
WHAT_IF_PARAMS = {p.replace("_", "-"): p for p in WHAT_IF}

PLAY_COLUMNS = [
    ("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer"), ("NETTING_SET_ID", "string"), ("TRADE_ID", "string"), ("ASSET_CLASS", "string"),
    ("HEDGING_SET", "string"), ("PART", "string"), ("SUBCLASS", "string"), ("REFERENCE", "string"), ("TRANSACTION_TYPE", "string"),
    ("DIRECTION", "string"), ("NOTIONAL", "number"), ("MTM", "number"), ("SD", "number"), ("ADJUSTED_NOTIONAL", "number"), ("DELTA", "number"),
    ("D1", "number"), ("MF", "number"), ("EFFECTIVE_NOTIONAL", "number"), ("BUCKET", "integer"), ("SF", "number"), ("RHO", "number"),
    ("SIGMA", "number"), ("ADDON", "number"), ("SYSTEMATIC", "number"), ("IDIOSYNCRATIC", "number"), ("V", "number"), ("C", "number"),
    ("RC", "number"), ("RC_UNMARGINED", "number"), ("MULTIPLIER", "number"), ("PFE", "number"), ("EAD", "number"), ("EAD_MARGINED", "number"),
    ("EAD_UNMARGINED", "number"), ("CAPPED", "boolean"), ("MARGINED", "boolean"), ("MPOR", "number"), ("TRADES", "integer"), ("LABEL", "string"),
    ("FORMULA", "string"), ("VALUE", "number"), ("PARA", "string"), ("NOTE", "string"), ("EDITABLE", "boolean"), ("PARAMS_VERSION", "integer"),
    ("business_date", "date"), ("source", "string"),
    # the inputs as given, so the page sends the book back whole: a trade's own fields (TRADE rows) and the set's terms (the SET row)
    ("IS_INDEX", "boolean"), ("START_YEARS", "number"), ("END_YEARS", "number"), ("MATURITY_YEARS", "number"), ("EXERCISE_YEARS", "number"),
    ("OPTION_TYPE", "string"), ("BOUGHT_SOLD", "string"), ("STRIKE", "number"), ("UNDERLYING_PRICE", "number"), ("SHIFT", "number"),
    ("ATTACHMENT", "number"), ("DETACHMENT", "number"), ("COUNTERPARTY_ID", "string"), ("CLEARED", "boolean"), ("THRESHOLD", "number"),
    ("MTA", "number"), ("NICA", "number"), ("VM_HELD", "number"), ("MPOR_DAYS", "number"), ("MARGIN_FREQUENCY_DAYS", "number"),
    ("DISPUTES", "integer"), ("ILLIQUID_COLLATERAL", "boolean"),
]
_NUMBER_FIELDS = {"NOTIONAL", "START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS", "STRIKE", "UNDERLYING_PRICE", "SHIFT", "ATTACHMENT",
                  "DETACHMENT", "MTM", "THRESHOLD", "MTA", "NICA", "VM_HELD", "MPOR_DAYS", "MARGIN_FREQUENCY_DAYS"}
_FLAG_FIELDS = {"IS_INDEX", "MARGINED", "CLEARED", "ILLIQUID_COLLATERAL"}


def _type(f: str) -> str:
    return "number" if f in _NUMBER_FIELDS else "integer" if f == "DISPUTES" else "boolean" if f in _FLAG_FIELDS else "string"


BOOK_COLUMNS = ([("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer")] + [(f, _type(f)) for f in SET_FIELDS]
                + [(f, _type(f)) for f in TRADE_FIELDS] + [("business_date", "date"), ("source", "string")])
EXPLAIN_COLUMNS = [("ROW_ID", "string"), ("NETTING_SET_ID", "string"), ("COUNTERPARTY_ID", "string"), ("STEP", "integer"), ("LABEL", "string"),
                   ("FORMULA", "string"), ("VALUE", "number"), ("PARA", "string"), ("NOTE", "string"), ("PARAMS_VERSION", "integer"),
                   ("business_date", "date"), ("source", "string")]
PROXY_COLUMNS = [("ROW_ID", "string"), ("ROW_NO", "integer"), ("ID", "string"), ("ASSET_CLASS_GIVEN", "string"), ("ASSET_CLASS", "string"),
                 ("SUBCLASS", "string"), ("SF", "number"), ("SD", "number"), ("ADJUSTED_NOTIONAL", "number"), ("DELTA", "number"), ("SCALE", "number"),
                 ("PARA", "string"), ("PARAMS_VERSION", "integer"), ("source", "string")]
COLUMNS = {OUTPUT: PLAY_COLUMNS, BOOK: BOOK_COLUMNS, EXPLAIN: EXPLAIN_COLUMNS, PROXY: PROXY_COLUMNS}


class PlaygroundError(ValueError):
    """A refusal in words: the book cannot be read or computed (the engine answers it as a ComputeError)."""


# ---- the demo book -------------------------------------------------------------------------------------------------------------------------
def _demo() -> dict:
    p = Path(__file__).resolve().parent / BOOK_FILE
    if not p.is_file():
        raise PlaygroundError(f"{BOOK_FILE} was not found beside the sa_ccr package")
    try:
        import yaml
    except ImportError:
        raise PlaygroundError("reading the demo book needs PyYAML in the worker's Python (it is not installed there)") from None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def demo_book() -> tuple[dict, list[dict]]:
    """The demo book's netting set and trades as rows."""
    d = _demo()
    return dict(d["netting_set"]), [dict(t) for t in d["trades"]]


def demo_name() -> str:
    return str(_demo()["book"])


def what_if(rules: Rules, params: dict) -> Rules:
    """The parameters with the request's what-if values (``alpha``, ``multiplier-floor``, ``supervisory-duration-rate``; absent: the file's)."""
    values = {pid: params[name] for name, pid in WHAT_IF_PARAMS.items() if params.get(name) not in (None, "")}
    try:
        return rules.with_values(values) if values else rules
    except ParamsError as e:
        raise PlaygroundError(str(e)) from None


# ---- reading a book ------------------------------------------------------------------------------------------------------------------------
def read_book(terms: dict, book: list[dict]) -> tuple[maths.NettingSet, list[maths.Trade]]:
    if not book:
        raise PlaygroundError("the book has no trades: add a row, load a netting set from the lake or reset to the demo book")
    if len(book) > MAX_ROWS:
        raise PlaygroundError(f"the Playground holds at most {MAX_ROWS} trades; this book has {len(book)}: open SACCR for a whole netting set")
    try:
        ns = set_of(terms or {"NETTING_SET_ID": "NS-PLAYGROUND"})
        trades = [trade_of(r, ns.netting_set, f"row {i}") for i, r in enumerate(book, 1)]
    except RecordError as e:
        raise PlaygroundError(str(e)) from None
    seen = set()
    for t in trades:
        if t.trade_id in seen:
            raise PlaygroundError(f"the trade id {t.trade_id} is given twice: each row names its own trade [SACCR-D20]")
        seen.add(t.trade_id)
    return ns, trades


def compute(ns: maths.NettingSet, trades: list, rules: Rules) -> maths.SetResult:
    try:
        return maths.netting_set_ead(ns, trades, rules)
    except (maths.MathsError, ParamsError) as e:
        raise PlaygroundError(str(e)) from None


# ---- the answer ----------------------------------------------------------------------------------------------------------------------------
def _param_text(pid: str, e: dict, r: maths.SetResult) -> str:
    if pid == "supervisory_table":
        used = sorted({(f.trade.asset_class, f.trade.subclass, f.trade.is_index, f.sf, f.rho, f.sigma) for f in r.trades}, key=str)
        return "; ".join(f"{ac}{(' ' + sub) if sub else ''}{' index' if idx else ''}: SF {sf:.2%}" + (f", ρ {rho:g}" if rho else "")
                         + (f", σ {sg:.0%}" if sg else "") for ac, sub, idx, sf, rho, sg in used)
    if pid == "time":
        return f"{e['business_days_per_year']} business days a year; floor {e['min_business_days']} business days"
    if pid == "mpor_floors":
        return (f"bilateral {e['bilateral']}, cleared {e['cleared']}, large or illiquid {e['large_or_illiquid']} days; "
                f"× {e['dispute_factor']} after more than {e['disputes_over']} disputes")
    if pid == "ir_maturity_buckets":
        b = e.get("bounds_years") or e.get("value")
        return f"< {b[0]}y, {b[0]}-{b[1]}y, > {b[1]}y"
    if pid == "ir_bucket_correlations":
        return f"{e['b1b2']} (1-2), {e['b2b3']} (2-3), {e['b1b3']} (1-3)" + ("" if e.get("offset", True) else "; offsets off")
    if pid == "cdo_delta":
        return f"±{e['numerator']} / ((1 + {e['slope']} A)(1 + {e['slope']} D))"
    return str(e.get("value"))


def _params_in_use(rules: Rules, r: maths.SetResult) -> list[dict]:
    ids = ["alpha", "multiplier_floor", "supervisory_duration_rate", "time", "supervisory_table"]
    if r.netting_set.margined:
        ids += ["mpor_floors", "margined_maturity_factor", "cap_at_unmargined"]
    if any(a.asset_class == "IR" for a in r.classes):
        ids += ["ir_maturity_buckets", "ir_bucket_correlations"]
    types = {f.trade.ttype for f in r.trades}
    ids += [pid for pid, tt in (("basis_factor", "BASIS"), ("volatility_factor", "VOLATILITY"), ("cdo_delta", "CDO_TRANCHE")) if tt in types]
    out = []
    for pid in ids:
        e = rules.e(pid)
        v = e.get("value")
        value = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None
        note = str(e.get("note") or "")
        if pid in rules.changed:
            note = f"what-if: the file's value is {rules.changed[pid]:g}. " + note
        out.append({"id": pid, "value": value, "text": _param_text(pid, e, r), "para": rules.ref(pid), "note": note.strip(), "editable": pid in WHAT_IF})
    return out


def answer(terms: dict, book: list[dict], rules: Rules, as_of: str = "", source: str = "") -> list[dict]:
    """The rows of ``saccr-playground`` for one netting set's terms and trades (see the module docstring for the levels)."""
    ns, trades = read_book(terms, book)
    return result_rows(compute(ns, trades, rules), rules, as_of, source)


def result_rows(r: maths.SetResult, rules: Rules, as_of: str = "", source: str = "") -> list[dict]:
    rows: list[dict] = []
    nsid = r.netting_set.netting_set

    def add(rid: str, level: str, **v) -> None:
        row = {n: None for n, _ in PLAY_COLUMNS}
        row.update(ROW_ID=rid, LEVEL=level, NETTING_SET_ID=nsid, PARAMS_VERSION=rules.version, business_date=as_of or None, source=source)
        row.update(v)
        rows.append(row)

    for i, f in enumerate(r.trades, 1):
        t = f.trade
        add(f"TRADE-{t.trade_id}", "TRADE", ROW_NO=i, TRADE_ID=t.trade_id, ASSET_CLASS=t.asset_class, HEDGING_SET=f.hedging_key, SUBCLASS=t.subclass or None,
            REFERENCE=t.reference or None, TRANSACTION_TYPE=t.ttype, DIRECTION=None if t.ttype == "OPTION" else t.direction, NOTIONAL=t.notional,
            MTM=t.mtm, SD=f.sd, ADJUSTED_NOTIONAL=f.d, DELTA=f.delta, D1=f.d1, MF=f.mf, EFFECTIVE_NOTIONAL=f.eff, BUCKET=f.bucket, SF=f.sf,
            RHO=f.rho or None, SIGMA=f.sigma, FORMULA=explain.trade_formula(f), PARA=explain.PARA["TRADE"], IS_INDEX=t.is_index,
            START_YEARS=t.start, END_YEARS=t.end, MATURITY_YEARS=t.maturity, EXERCISE_YEARS=t.exercise or None, OPTION_TYPE=t.option_type or None,
            BOUGHT_SOLD=t.bought_sold or None, STRIKE=t.strike if t.ttype == "OPTION" else None, UNDERLYING_PRICE=t.price if t.ttype == "OPTION" else None,
            SHIFT=t.shift or None, ATTACHMENT=t.attachment if t.ttype == "CDO_TRANCHE" else None, DETACHMENT=t.detachment if t.ttype == "CDO_TRANCHE" else None)
    for a in r.classes:
        for h in a.hedging_sets:
            for j, p in enumerate(h.parts, 1):
                add(f"PART-{a.asset_class}-{h.key}-{j:02d}", "PART", ROW_NO=j, ASSET_CLASS=a.asset_class, HEDGING_SET=h.key, PART=p.key,
                    EFFECTIVE_NOTIONAL=p.eff, SF=p.sf, RHO=p.rho or None, ADDON=None if a.asset_class == "IR" else p.addon)
            add(f"HS-{a.asset_class}-{h.key}", "HEDGING_SET", ASSET_CLASS=a.asset_class, HEDGING_SET=h.key, EFFECTIVE_NOTIONAL=h.effective_notional,
                ADDON=h.addon, SF=h.parts[0].sf if h.parts else None, SYSTEMATIC=h.systematic, IDIOSYNCRATIC=h.idiosyncratic,
                PARA=explain.PARA[a.asset_class])
        add(f"CLASS-{a.asset_class}", "ASSET_CLASS", ASSET_CLASS=a.asset_class, ADDON=a.addon, FORMULA=explain.class_formula(a),
            PARA=explain.PARA[a.asset_class])
    ns = r.netting_set
    not_here = rules.table.get("not_in_this_release") or []
    add("SET", "SET", ROW_NO=len(r.trades), V=r.v, C=r.c, RC=r.rc, RC_UNMARGINED=r.rc_unmargined, ADDON=r.addon, MULTIPLIER=r.multiplier, PFE=r.pfe,
        EAD=r.ead, EAD_MARGINED=r.ead_margined, EAD_UNMARGINED=r.ead_unmargined, CAPPED=r.capped, MARGINED=ns.margined, MPOR=r.mpor,
        TRADES=len(r.trades), LABEL=ns.counterparty or None, COUNTERPARTY_ID=ns.counterparty or None, CLEARED=ns.cleared, THRESHOLD=ns.threshold,
        MTA=ns.mta, NICA=ns.nica, VM_HELD=ns.vm, MPOR_DAYS=ns.mpor_days, MARGIN_FREQUENCY_DAYS=ns.margin_frequency, DISPUTES=ns.disputes,
        ILLIQUID_COLLATERAL=ns.illiquid, PARA=f"{explain.PARA['EAD']}; {explain.PARA['MULT']}",
        NOTE=("Not in this release: " + " ".join(str(x) for x in not_here)) if not_here else None)
    for s in explain.steps(r, rules):
        add(f"STEP-{s['step']:02d}", "STEP", ROW_NO=s["step"], LABEL=s["title"], FORMULA=s["formula"], VALUE=s["value"], PARA=s["para"], NOTE=s["note"] or None)
    for j, p in enumerate(_params_in_use(rules, r), 1):
        add(f"PARAM-{p['id']}", "PARAM", ROW_NO=j, LABEL=p["id"], VALUE=p["value"], FORMULA=p["text"], PARA=p["para"], NOTE=p["note"] or None,
            EDITABLE=p["editable"])
    return rows


# ---- a netting set of the lake -------------------------------------------------------------------------------------------------------------
def latest(rows: list[dict], as_of: str) -> tuple[str, list[str]]:
    dates = sorted({str(r.get("business_date")) for r in rows if r.get("business_date") is not None})
    return (as_of or (dates[-1] if dates else "")), dates


def book_of_lake(set_rows: list[dict], trade_rows: list[dict], as_of: str, netting_set: str) -> tuple[dict, list[dict], str]:
    """One netting set of the lake: its terms and its trades for ``as_of`` (blank: the latest date the terms hold)."""
    if not netting_set:
        raise PlaygroundError("name the netting set to load from the lake (netting-set, as NS-0003): the Playground holds one netting set")
    day, dates = latest(set_rows, as_of)
    terms = [r for r in set_rows if str(r.get("business_date")) == day and str(r.get("NETTING_SET_ID")) == netting_set]
    if not terms:
        raise PlaygroundError(f"the lake has no netting set {netting_set} on {day or 'any date'}"
                              + (f" (its dates: {', '.join(dates)})" if dates else " (saccr-netting-sets is empty or not loaded)"))
    trades = sorted((r for r in trade_rows if str(r.get("business_date")) == day and str(r.get("NETTING_SET_ID")) == netting_set),
                    key=lambda r: str(r.get("TRADE_ID")))
    if len(trades) > MAX_ROWS:
        raise PlaygroundError(f"the netting set {netting_set} holds {len(trades)} trades on {day}; the Playground holds at most {MAX_ROWS}: "
                              "its Explain tab shows the whole set")
    return {k: terms[0].get(k) for k in SET_FIELDS}, [{k: t.get(k) for k in TRADE_FIELDS} for t in trades], day


def _typed(r: dict, cols: list) -> dict:
    for k, ty in cols:
        v = r.get(k)
        if v is None or v == "":
            r[k] = None
        elif ty == "number":
            r[k] = float(v)
        elif ty == "integer":
            r[k] = int(v)
        elif ty == "boolean":
            r[k] = v if isinstance(v, bool) else str(v).strip().lower() in ("true", "yes", "y", "1")
    return r


def book_rows(terms: dict, trades: list[dict], day: str, source: str) -> list[dict]:
    """The rows of ``saccr-book``: the terms (LEVEL SET) and one row a trade (LEVEL TRADE)."""
    blank = {n: None for n, _ in BOOK_COLUMNS}
    out = [{**blank, "ROW_ID": "SET", "LEVEL": "SET", "ROW_NO": 0, **{k: terms.get(k) for k in SET_FIELDS}, "business_date": day or None, "source": source}]
    for i, t in enumerate(trades, 1):
        out.append({**blank, "ROW_ID": f"TRADE-{i:03d}", "LEVEL": "TRADE", "ROW_NO": i, "NETTING_SET_ID": terms.get("NETTING_SET_ID"),
                    **{k: t.get(k) for k in TRADE_FIELDS}, "business_date": day or None, "source": source})
    return [_typed(r, BOOK_COLUMNS) for r in out]


def explain_rows(r: maths.SetResult, rules: Rules, day: str, source: str) -> list[dict]:
    """The rows of ``saccr-explain``: one netting set's ladder, a row a step."""
    ns = r.netting_set
    return [{"ROW_ID": f"{ns.netting_set}-STEP-{s['step']:02d}", "NETTING_SET_ID": ns.netting_set, "COUNTERPARTY_ID": ns.counterparty or None,
             "STEP": s["step"], "LABEL": s["title"], "FORMULA": s["formula"], "VALUE": s["value"], "PARA": s["para"], "NOTE": s["note"] or None,
             "PARAMS_VERSION": rules.version, "business_date": day or None, "source": source} for s in explain.steps(r, rules)]


# ---- the exposure what-if's proxy ----------------------------------------------------------------------------------------------------------
def proxy_rows(candidates: list[dict], rules: Rules, source: str) -> list[dict]:
    """The rows of ``saccr-proxy``: one a candidate, in the order given, with its SA-CCR scale SF x d x |delta|."""
    if not candidates:
        raise PlaygroundError("the proxy has no candidates: give candidates [{id, asset-class, notional, delta, life-years}]")
    if len(candidates) > MAX_CANDIDATES:
        raise PlaygroundError(f"the proxy takes at most {MAX_CANDIDATES} candidates; {len(candidates)} were given")
    para = f"{rules.ref('supervisory_table')}; {rules.ref('supervisory_duration_rate')}; the proxy's class words: Drishti's own"
    out = []
    for i, c in enumerate(candidates, 1):
        r = columns(c)
        where = f"candidate {i}"
        try:
            life = number(r, "LIFE_YEARS", where, 1.0)
            delta = number(r, "DELTA", where, 1.0)
            notional = number(r, "NOTIONAL", where)
        except RecordError as e:
            raise PlaygroundError(str(e)) from None
        if life < 0:
            raise PlaygroundError(f"{where}: life-years must not be below 0 (found {life:g})")
        s = maths.proxy_scale(str(r.get("ID") or f"CANDIDATE-{i}"), str(r.get("ASSET_CLASS") or ""), notional, delta, life, rules)
        out.append({"ROW_ID": f"CANDIDATE-{i:03d}", "ROW_NO": i, "ID": s.candidate, "ASSET_CLASS_GIVEN": s.given_class, "ASSET_CLASS": s.asset_class,
                    "SUBCLASS": s.subclass or None, "SF": s.sf, "SD": s.sd, "ADJUSTED_NOTIONAL": s.adjusted_notional, "DELTA": s.delta, "SCALE": s.scale,
                    "PARA": para, "PARAMS_VERSION": rules.version, "source": source})
    return out
