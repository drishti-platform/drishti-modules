# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The Large Exposures Playground's answer: Tier 1, 1 to 50 counterparties and 1 to 50 exposures, computed by the module's maths, and every
figure the page shows, each step in words with its paragraph. The engine answers it as its ``le-playground`` output, so the Playground's
numbers are computed on the server; the page only draws them.

The book is the demo book (``playground-book.yaml``, the engine's ``le-demo-book``) or the rows the caller gives (the grids, edited). The
answer is one table, one row per thing shown, told apart by ``LEVEL``: ``ENTITY`` (a group or a counterparty alone against Tier 1), ``MEMBER``
(each counterparty, with why it is in its group), ``EXPOSURE`` (each exposure measured: CCF, mitigation, who it moved to), ``STEP`` (the ladder
of one entity) and ``PARAM`` (each parameter in use with its paragraph)."""
from __future__ import annotations

from pathlib import Path

from . import explain, maths
from .params import WHAT_IF, ParamsError, Rules
from .records import (CAPITAL_FIELDS, COUNTERPARTY_FIELDS, EXPOSURE_FIELDS, NUMBERS, FLAGS, RecordError, capital_of, counterparty_of,
                      exposure_of)

BOOK_FILE = "playground-book.yaml"
MAX_ROWS = 50
OUTPUT = "le-playground"
DEMO_BOOK = "le-demo-book"
EXPLAIN = "le-explain"
OSFI930 = "le-osfi930"
WHAT_IF_PARAMS = {p.replace("_", "-"): p for p in WHAT_IF}

PLAY_COLUMNS = [
    ("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer"), ("ENTITY_ID", "string"), ("ENTITY_TYPE", "string"), ("ENTITY_NAME", "string"),
    ("COUNTERPARTY_ID", "string"), ("NAME", "string"), ("EXPOSURE_ID", "string"), ("EXPOSURE_TYPE", "string"), ("LINK_REASON", "string"),
    ("LINK_TEST", "string"), ("AMOUNT", "number"), ("CCF", "number"), ("GROSS", "number"), ("CRM", "number"), ("CRM_PROVIDER_ID", "string"),
    ("CRM_PROVIDER", "number"), ("AFTER_CRM", "number"), ("EXEMPT_CODE", "string"), ("NET", "number"), ("EXEMPT_TOTAL", "number"),
    ("SHARE_OF_TIER1", "number"), ("EXEMPT_SHARE_OF_TIER1", "number"), ("LIMIT", "number"), ("LARGE", "boolean"), ("BREACH", "boolean"),
    ("OVER_AMOUNT", "number"), ("RANK", "integer"), ("TIER1", "number"), ("LABEL", "string"), ("FORMULA", "string"), ("VALUE", "number"),
    ("PARA", "string"), ("NOTE", "string"), ("EDITABLE", "boolean"), ("PARAMS_VERSION", "integer"), ("business_date", "date"), ("source", "string"),
]


def _type(f: str) -> str:
    return "number" if f in NUMBERS else "boolean" if f in FLAGS else "string"


_BOOK_FIELDS = list(dict.fromkeys(CAPITAL_FIELDS + COUNTERPARTY_FIELDS + EXPOSURE_FIELDS))
BOOK_COLUMNS = ([("ROW_ID", "string"), ("LEVEL", "string"), ("ROW_NO", "integer")] + [(f, _type(f)) for f in _BOOK_FIELDS]
                + [("business_date", "date"), ("source", "string")])


class PlaygroundError(ValueError):
    """A refusal in words: the book cannot be read or computed (the engine answers it as a ComputeError)."""


def _demo() -> dict:
    p = Path(__file__).resolve().parent / BOOK_FILE
    if not p.is_file():
        raise PlaygroundError(f"{BOOK_FILE} was not found beside the large_exposures package")
    try:
        import yaml
    except ImportError:
        raise PlaygroundError("reading the demo book needs PyYAML in the worker's Python (it is not installed there)") from None
    return yaml.safe_load(p.read_text(encoding="utf-8"))


def demo_book() -> tuple[dict, list[dict], list[dict]]:
    d = _demo()
    return dict(d["capital"]), [dict(c) for c in d["counterparties"]], [dict(x) for x in d["exposures"]]


def demo_name() -> str:
    return str(_demo()["book"])


def what_if(rules: Rules, params: dict) -> Rules:
    values = {pid: params[name] for name, pid in WHAT_IF_PARAMS.items() if params.get(name) not in (None, "")}
    try:
        return rules.with_values(values) if values else rules
    except ParamsError as e:
        raise PlaygroundError(str(e)) from None


def read_book(capital: dict, counterparties: list[dict], exposures: list[dict]):
    """The book as the maths takes it; a row that cannot be read is refused naming it."""
    if not counterparties or not exposures:
        raise PlaygroundError("the book needs at least one counterparty and one exposure: add rows, or reset to the demo book")
    for rows, what in ((counterparties, "counterparties"), (exposures, "exposures")):
        if len(rows) > MAX_ROWS:
            raise PlaygroundError(f"the Playground holds at most {MAX_ROWS} {what}; this book has {len(rows)}: open LEX for the whole book")
    try:
        cap = capital_of(capital or {}, "the capital row")
        cps = [counterparty_of(r, f"counterparty row {i}") for i, r in enumerate(counterparties, 1)]
        xs = [exposure_of(r, f"exposure row {i}") for i, r in enumerate(exposures, 1)]
    except RecordError as e:
        raise PlaygroundError(str(e)) from None
    for ids, what in (([c.cp_id for c in cps], "counterparty"), ([x.exposure_id for x in xs], "exposure")):
        dup = sorted({i for i in ids if ids.count(i) > 1})
        if dup:
            raise PlaygroundError(f"the {what} id {dup[0]} is given twice: each row names its own [LEX-D19]")
    return cap, {c.cp_id: c for c in cps}, xs


def compute(cap, cps, xs, rules: Rules, largest=None) -> maths.Run:
    try:
        return maths.run(cap, cps, xs, rules, None, largest)
    except (maths.MathsError, ParamsError) as e:
        raise PlaygroundError(str(e)) from None


def _params_in_use(rules: Rules, run: maths.Run) -> list[dict]:
    ids = ["reporting_threshold", "limit_general", "sib_limits", "largest_n", "interdependence_investigation", "control_voting_share",
           "dependence_revenue_share"]
    types = {m.exposure.etype for m in run.measured}
    if "OFF_BALANCE" in types:
        ids += ["ccf_floor", "ccf"]
    if any(m.exposure.crm_type != "NONE" for m in run.measured):
        ids += ["crm_types", "crm_maturity"]
    if any(c.exempt for c in run.counterparties.values()) or any(m.exempt for m in run.measured):
        ids += ["exemptions"]
    out = []
    for pid in ids:
        e = rules.e(pid)
        v = e.get("value")
        value = float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None
        if pid == "sib_limits":
            text = "; ".join(f"{k} bank → {', '.join(f'{a} {b:.0%}' for a, b in e[k].items())}" for k in ("DSIB", "GSIB"))
        elif pid == "ccf":
            used = sorted({m.exposure.ccf_category for m in run.measured if m.exposure.etype == "OFF_BALANCE"})
            text = "; ".join(f"{c} {rules.ccf(c):.0%}" for c in used)
        elif pid == "crm_maturity":
            text = f"original ≥ {e['min_original_years']:g} year, residual ≥ {e['min_residual_years']:g} year; T capped at {e['cap_years']:g} years"
        elif pid == "crm_types":
            text = ", ".join(rules.crm_kinds())
        elif pid == "exemptions":
            codes = sorted({c.exempt for c in run.counterparties.values() if c.exempt} | {m.exempt for m in run.measured if m.exempt})
            text = "; ".join(f"{c}: {rules.exemption(c)}" for c in codes)
        elif value is not None and value < 1:
            text = f"{value:.0%}"
        else:
            text = str(v)
        note = str(e.get("note") or "")
        if pid in rules.changed:
            note = f"what-if: the file's value is {rules.changed[pid]:g}. " + note
        out.append({"id": pid, "value": value, "text": text, "para": rules.ref(pid), "note": note.strip(), "editable": pid in WHAT_IF})
    return out


def answer(capital: dict, counterparties: list[dict], exposures: list[dict], rules: Rules, entity: str = "", largest=None, as_of: str = "",
           source: str = "") -> list[dict]:
    cap, cps, xs = read_book(capital, counterparties, exposures)
    return result_rows(compute(cap, cps, xs, rules, largest), rules, entity, as_of, source)


def result_rows(run: maths.Run, rules: Rules, entity: str = "", as_of: str = "", source: str = "") -> list[dict]:
    rows: list[dict] = []
    t1 = run.capital.tier1

    def add(rid: str, level: str, **v) -> None:
        row = {n: None for n, _ in PLAY_COLUMNS}
        row.update(ROW_ID=rid, LEVEL=level, PARAMS_VERSION=rules.version, business_date=as_of or None, source=source, TIER1=t1)
        row.update(v)
        rows.append(row)

    for i, e in enumerate(run.entities, 1):
        f = e.figures
        add(f"ENTITY-{e.entity_id}", "ENTITY", ROW_NO=i, ENTITY_ID=e.entity_id, ENTITY_TYPE=e.kind, ENTITY_NAME=e.name, GROSS=f.gross,
            CRM=f.CRM_SFT + f.CRM_OTHER, CRM_PROVIDER=f.CRM_PROVIDER, NET=f.net, EXEMPT_TOTAL=f.exempt_total, EXEMPT_CODE=e.exempt_code or None,
            SHARE_OF_TIER1=e.share, EXEMPT_SHARE_OF_TIER1=e.exempt_share, LIMIT=e.limit, LARGE=e.large or e.exempt_large, BREACH=e.breach,
            OVER_AMOUNT=e.over if e.breach else None, RANK=e.rank, PARA=e.limit_para, NOTE=e.connection or None)
        for m in e.members:
            c, k, mf = run.counterparties[m], run.links[m], run.members[m]
            add(f"MEMBER-{m}", "MEMBER", ROW_NO=i, ENTITY_ID=e.entity_id, ENTITY_TYPE=e.kind, ENTITY_NAME=e.name, COUNTERPARTY_ID=m, NAME=c.name,
                LINK_REASON=k.reason or None, LINK_TEST=k.test or None, GROSS=mf.gross, CRM=mf.CRM_SFT + mf.CRM_OTHER, CRM_PROVIDER=mf.CRM_PROVIDER,
                NET=mf.net, EXEMPT_TOTAL=mf.exempt_total, EXEMPT_CODE=c.exempt or None, SHARE_OF_TIER1=mf.net / t1, NOTE=k.note or None)
    for j, m in enumerate(run.measured, 1):
        x = m.exposure
        add(f"EXPOSURE-{x.exposure_id}", "EXPOSURE", ROW_NO=j, COUNTERPARTY_ID=x.cp_id, NAME=run.counterparties[x.cp_id].name, EXPOSURE_ID=x.exposure_id,
            EXPOSURE_TYPE=x.etype, AMOUNT=x.amount if x.etype != "DERIVATIVE" else None, CCF=m.ccf, GROSS=m.gross, CRM=m.reduction,
            CRM_PROVIDER_ID=m.provider or None, AFTER_CRM=m.after, EXEMPT_CODE=m.exempt or None, NOTE="; ".join(n for n in (m.source, m.note) if n) or None)
    chosen = run.entity(entity) if entity else (run.entities[0] if run.entities else None)
    if entity and chosen is None:
        raise PlaygroundError(f"the book has no counterparty or group {entity}: name one of {', '.join(e.entity_id for e in run.entities)} [LEX-D20]")
    if chosen:
        for s in explain.steps(run, chosen, rules):
            add(f"STEP-{s['step']:02d}", "STEP", ROW_NO=s["step"], ENTITY_ID=chosen.entity_id, ENTITY_NAME=chosen.name, LABEL=s["title"],
                FORMULA=s["formula"], VALUE=s["value"], PARA=s["para"], NOTE=s["note"] or None)
    for j, p in enumerate(_params_in_use(rules, run), 1):
        add(f"PARAM-{p['id']}", "PARAM", ROW_NO=j, LABEL=p["id"], VALUE=p["value"], FORMULA=p["text"], PARA=p["para"], NOTE=p["note"] or None,
            EDITABLE=p["editable"])
    not_here = rules.table.get("not_in_this_release") or []
    if not_here:
        add("NOTE", "NOTE", NOTE="Not in this release: " + " ".join(str(x) for x in not_here))
    return rows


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
        else:
            r[k] = str(v)
    return r


def book_rows(capital: dict, counterparties: list[dict], exposures: list[dict], source: str) -> list[dict]:
    """The rows of ``le-demo-book``: the capital (LEVEL CAPITAL), one row a counterparty (COUNTERPARTY) and one an exposure (EXPOSURE)."""
    blank = {n: None for n, _ in BOOK_COLUMNS}
    out = [{**blank, "ROW_ID": "CAPITAL", "LEVEL": "CAPITAL", "ROW_NO": 0, **{k: capital.get(k) for k in CAPITAL_FIELDS}, "source": source}]
    out += [{**blank, "ROW_ID": f"COUNTERPARTY-{i:03d}", "LEVEL": "COUNTERPARTY", "ROW_NO": i, **{k: c.get(k) for k in COUNTERPARTY_FIELDS}, "source": source}
            for i, c in enumerate(counterparties, 1)]
    out += [{**blank, "ROW_ID": f"EXPOSURE-{i:03d}", "LEVEL": "EXPOSURE", "ROW_NO": i, **{k: x.get(k) for k in EXPOSURE_FIELDS}, "source": source}
            for i, x in enumerate(exposures, 1)]
    return [_typed(r, BOOK_COLUMNS) for r in out]
