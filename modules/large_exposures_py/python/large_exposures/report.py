# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The rows a run is told in: the kind ``large-exposures`` (TOTAL, ENTITY: a group or a counterparty alone, MEMBER: each counterparty),
``le-explain`` (one entity's ladder) and ``le-osfi930`` (the two worksheets of the OSFI930 Large Exposures Return, laid out for the bank's own
review: amounts in thousands, shares in percent). Every figure is the maths'; nothing is computed here but units and order."""
from __future__ import annotations

from . import explain, maths
from .params import Rules

EXPLAIN_COLUMNS = [("ROW_ID", "string"), ("ENTITY_ID", "string"), ("ENTITY_NAME", "string"), ("STEP", "integer"), ("LABEL", "string"),
                   ("FORMULA", "string"), ("VALUE", "number"), ("PARA", "string"), ("NOTE", "string"), ("PARAMS_VERSION", "integer"),
                   ("business_date", "date"), ("source", "string")]
OSFI930_AMOUNTS = ["ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVES", "TRADING", "STRUCTURES", "CCP_CLEARING", "TOTAL_BEFORE_CRM", "CRM_PROVIDER",
                   "CRM_SFT", "CRM_OTHER", "AGGREGATE", "AGGREGATE_PCT", "EXEMPT_AFTER_CRM", "EXEMPT_PROVIDER", "EXEMPT_TOTAL", "EXEMPT_PCT"]
OSFI930_COLUMNS = ([("ROW_ID", "string"), ("SHEET", "string"), ("ROW_NO", "integer"), ("COMMON_RISK_NAME", "string"), ("COMMON_RISK_ID", "string"),
                    ("SIB_INDICATOR", "integer"), ("COUNTERPARTY_NAME", "string"), ("COUNTERPARTY_LEI", "string"), ("INDUSTRY_SYSTEM", "string"),
                    ("INDUSTRY_CODE", "string"), ("CONNECTION_TYPE", "string")] + [(c, "number") for c in OSFI930_AMOUNTS]
                   + [("COMMENTS", "string"), ("business_date", "date"), ("source", "string")])
#: the return's own column titles, in its order (the instructions' field names); SHEET and the ids are ours
OSFI930_TITLES = {
    "COMMON_RISK_NAME": "Common risk name", "COMMON_RISK_ID": "Common risk Unique Identifier", "SIB_INDICATOR": "Canadian DSIB / GSIB indicator",
    "COUNTERPARTY_NAME": "Counterparty name", "COUNTERPARTY_LEI": "Counterparty Legal Entity Identifier",
    "INDUSTRY_SYSTEM": "Industry Classification System and Version", "INDUSTRY_CODE": "Industry Classification Code", "CONNECTION_TYPE": "Connection type",
    "ON_BALANCE": "Before CRM: Banking book, On-balance sheet exposures", "OFF_BALANCE": "Before CRM: Banking book, Off-balance sheet exposures",
    "SFT": "Gross SFT exposures", "DERIVATIVES": "Instruments with counterparty credit risk (SA-CCR EAD)", "TRADING": "Trading book (after offsetting)",
    "STRUCTURES": "Securitization vehicles and other structures", "CCP_CLEARING": "Clearing Exposures to central counterparties",
    "TOTAL_BEFORE_CRM": "Total Exposure before Credit Risk Mitigation", "CRM_PROVIDER": "Exposures arising from the counterparty acting as a CRM provider",
    "CRM_SFT": "Eligible CRM: SFTs (comprehensive approach)", "CRM_OTHER": "Eligible CRM: Other",
    "AGGREGATE": "Aggregate exposures subject to large exposures limits", "AGGREGATE_PCT": "Aggregate exposures as % of Tier 1 Capital",
    "EXEMPT_AFTER_CRM": "Exempted exposures, after CRM", "EXEMPT_PROVIDER": "Exempted exposures, counterparty acting as CRM provider",
    "EXEMPT_TOTAL": "Total Exempted Exposures", "EXEMPT_PCT": "Total exempted exposures as % of Tier 1 Capital", "COMMENTS": "Comments"}
SHEETS = {"CONNECTED": "Connected Counterparties", "INDIVIDUAL": "Individual Counterparties"}
INDIVIDUAL_FLOOR = 0.001                     # OSFI930 instructions: a counterparty at or above 0.1 % of Tier 1 on its own row, the rest as "Other"


def _figure_cols(f: maths.Figures) -> dict:
    return {**{c: getattr(f, c) for c in maths.COLUMNS}, "GROSS": f.gross, "CRM_PROVIDER": f.CRM_PROVIDER, "CRM_SFT": f.CRM_SFT,
            "CRM_OTHER": f.CRM_OTHER, "NET": f.net, "EXEMPT_NET": f.EXEMPT_NET, "EXEMPT_PROVIDER": f.EXEMPT_PROVIDER, "EXEMPT_TOTAL": f.exempt_total}


def kind_rows(run: maths.Run, as_of: str, rules: Rules, source: str, columns: list) -> list[dict]:
    """The rows of ``large-exposures``: TOTAL, then each ENTITY (largest first) followed by its MEMBER rows."""
    d, t1 = as_of.replace("-", ""), run.capital.tier1

    def row(level, rid, **v):
        base = {n: None for n, _ in columns}
        base.update(ROW_ID=f"LEX-{d}-{rid}", business_date=as_of, LEVEL=level, PARAMS_VERSION=rules.version, source=source, TIER1=t1)
        base.update(v)
        return base

    total = maths.Figures()
    for e in run.entities:
        total.add(e.figures)
    out = [row("TOTAL", "TOTAL", **_figure_cols(total), SHARE_OF_TIER1=total.net / t1, EXEMPT_SHARE_OF_TIER1=total.exempt_total / t1,
               INSTITUTION_TYPE=run.capital.institution, LARGEST_N=run.largest, ENTITIES=len(run.entities), LARGE_COUNT=run.large_count,
               BREACHES=run.breaches, NOTE=f"Tier 1 from {run.capital.capital_id}; limits as for a {run.capital.institution}")]
    for e in run.entities:
        notes = [f"over the {explain.pc(e.limit)} limit by {explain.m0(e.over)}" if e.breach else "",
                 "a large exposure before mitigation only" if e.large_before_crm and not e.large else "",
                 f"above {explain.pc(rules.investigate)} of Tier 1 and alone: investigate economic interdependence (B-2 ¶68)" if e.investigate else ""]
        out.append(row("ENTITY", f"E-{e.entity_id}", ENTITY_ID=e.entity_id, ENTITY_TYPE=e.kind, ENTITY_NAME=e.name, MEMBERS=len(e.members),
                       CONNECTION_TYPE=e.connection or None, COMMON_RISK_NAME=e.common_risk, SIB_INDICATOR=e.sib, **_figure_cols(e.figures),
                       EXEMPT_CODE=e.exempt_code or None, SHARE_OF_TIER1=e.share, GROSS_SHARE_OF_TIER1=e.gross_share, EXEMPT_SHARE_OF_TIER1=e.exempt_share,
                       LIMIT=e.limit, LIMIT_PARA=e.limit_para, LARGE=e.large, LARGE_BEFORE_CRM=e.large_before_crm, EXEMPT_LARGE=e.exempt_large,
                       BREACH=e.breach, OVER_AMOUNT=e.over if e.breach else None, OVER_SHARE=(e.share - e.limit) if e.breach else None, RANK=e.rank,
                       IN_LARGEST=e.in_largest, INVESTIGATE=e.investigate, NOTE="; ".join(n for n in notes if n) or None,
                       COUNTERPARTY_ID=e.members[0] if e.kind == "COUNTERPARTY" else None,
                       NAME=e.name if e.kind == "COUNTERPARTY" else None))
        for m in sorted(e.members, key=lambda c: (-(run.members[c].net + run.members[c].exempt_total), c)):
            c, k, f = run.counterparties[m], run.links[m], run.members[m]
            out.append(row("MEMBER", f"M-{m}", ENTITY_ID=e.entity_id, ENTITY_TYPE=e.kind, ENTITY_NAME=e.name, COUNTERPARTY_ID=m, NAME=c.name,
                           LEI=c.lei or None, LINK_REASON=k.reason or None, LINK_TEST=k.test or None, SIB_INDICATOR=rules.sib_indicator(c.sib),
                           **_figure_cols(f), EXEMPT_CODE=c.exempt or None, SHARE_OF_TIER1=f.net / t1, GROSS_SHARE_OF_TIER1=f.gross / t1,
                           EXEMPT_SHARE_OF_TIER1=f.exempt_total / t1, NOTE=k.note or None, INDUSTRY_SYSTEM=c.industry_system or None,
                           INDUSTRY_CODE=c.industry_code or None))
    return out


def explain_rows(run: maths.Run, e: maths.Entity, rules: Rules, as_of: str, source: str) -> list[dict]:
    return [{"ROW_ID": f"{e.entity_id}-STEP-{s['step']:02d}", "ENTITY_ID": e.entity_id, "ENTITY_NAME": e.name, "STEP": s["step"], "LABEL": s["title"],
             "FORMULA": s["formula"], "VALUE": s["value"], "PARA": s["para"], "NOTE": s["note"] or None, "PARAMS_VERSION": rules.version,
             "business_date": as_of or None, "source": source} for s in explain.steps(run, e, rules)]


def reported(run: maths.Run) -> list[maths.Entity]:
    """The entities the return holds (B-2 ¶4): every large exposure (a), one large before mitigation (b), an exempt one that meets the
    definition (c), and the largest N subject to the limits (d); largest first."""
    return [e for e in run.entities if e.large or e.large_before_crm or e.exempt_large or e.in_largest]


def _comment(e: maths.Entity) -> str:
    out = []
    if e.breach:
        out.append(f"Breach: over the {explain.pc(e.limit)} limit by {explain.m0(e.over)}")
    if e.exempt_code:
        out.append(f"Exempt: B-2 ¶14 ({e.exempt_code})")
    if e.large_before_crm and not e.large:
        out.append("Large before credit risk mitigation only")
    return "; ".join(out)


def osfi930_rows(run: maths.Run, as_of: str, source: str) -> list[dict]:
    """The two worksheets: CONNECTED (one row an entity) and INDIVIDUAL (each counterparty of an entity at or above 0.1 % of Tier 1, the
    rest of the entity as one row named Other); amounts in thousands of the reporting currency, shares in percent."""
    t1, out = run.capital.tier1, []
    k = lambda x: round(x / 1000.0, 3)                                                       # noqa: E731
    pct = lambda x: round(x / t1 * 100.0, 4)                                                 # noqa: E731

    def amounts(f: maths.Figures) -> dict:
        return {**{c: k(getattr(f, c)) for c in maths.COLUMNS}, "TOTAL_BEFORE_CRM": k(f.gross), "CRM_PROVIDER": k(f.CRM_PROVIDER), "CRM_SFT": k(f.CRM_SFT),
                "CRM_OTHER": k(f.CRM_OTHER), "AGGREGATE": k(f.net), "AGGREGATE_PCT": pct(f.net), "EXEMPT_AFTER_CRM": k(f.EXEMPT_NET),
                "EXEMPT_PROVIDER": k(f.EXEMPT_PROVIDER), "EXEMPT_TOTAL": k(f.exempt_total), "EXEMPT_PCT": pct(f.exempt_total)}

    def ident(cid: str) -> str:
        c = run.counterparties[cid]
        return c.lei or c.cp_id

    entities = reported(run)
    for i, e in enumerate(entities, 1):
        common = next((m for m in e.members if run.counterparties[m].name == e.common_risk), e.members[0])
        base = {"business_date": as_of, "source": source, "COMMON_RISK_NAME": e.common_risk, "COMMON_RISK_ID": ident(common), "SIB_INDICATOR": e.sib}
        out.append({**base, "ROW_ID": f"CONNECTED-{i:03d}", "SHEET": "CONNECTED", "ROW_NO": i, "CONNECTION_TYPE": e.connection or None,
                    **amounts(e.figures), "COMMENTS": _comment(e) or None})
    j = 0
    for e in entities:
        common = next((m for m in e.members if run.counterparties[m].name == e.common_risk), e.members[0])
        base = {"business_date": as_of, "source": source, "COMMON_RISK_NAME": e.common_risk, "COMMON_RISK_ID": ident(common), "SIB_INDICATOR": e.sib}
        other = maths.Figures()
        n_other = 0
        for m in sorted(e.members, key=lambda c: (-(run.members[c].net + run.members[c].exempt_total), c)):
            f, c = run.members[m], run.counterparties[m]
            if max(abs(f.net), f.exempt_total, f.gross) >= INDIVIDUAL_FLOOR * t1:
                j += 1
                out.append({**base, "ROW_ID": f"INDIVIDUAL-{j:04d}", "SHEET": "INDIVIDUAL", "ROW_NO": j, "COUNTERPARTY_NAME": c.name,
                            "COUNTERPARTY_LEI": c.lei or None, "INDUSTRY_SYSTEM": c.industry_system or None, "INDUSTRY_CODE": c.industry_code or None,
                            "CONNECTION_TYPE": explain.REASONS.get(run.links[m].reason) or None, **amounts(f), "COMMENTS": None})
            else:
                other.add(f)
                n_other += 1
        if n_other:
            j += 1
            out.append({**base, "ROW_ID": f"INDIVIDUAL-{j:04d}", "SHEET": "INDIVIDUAL", "ROW_NO": j, "COUNTERPARTY_NAME": "Other", **amounts(other),
                        "COMMENTS": f"{n_other} counterpart{'y' if n_other == 1 else 'ies'} below 0.1 % of Tier 1 each"})
    blank = {n: None for n, _ in OSFI930_COLUMNS}
    return [{**blank, **r} for r in out]
