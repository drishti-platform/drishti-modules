# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The large exposures maths under OSFI Guideline B-2: pure Python, standard library only, every number from ``Rules``.

1. **Groups of connected counterparties** (B-2 ¶63-74): a counterparty is joined to the one it names as ``PARENT_ID`` when a control test
   (¶66: more than 50 % of the voting rights, or a control indicator (b) to (f)) or an economic-dependence test (¶69: 50 % or more of its gross
   receipts, or an indicator (b) to (g)) holds; never through an exempt sovereign-like entity (¶71). Each member keeps the reason it is there.
2. **Each exposure measured** (¶16-17): on-balance at its value, off-balance × its CCF (at least 10 %), derivatives at their SA-CCR EAD,
   securities financing, trading, structures and central counterparties as supplied.
3. **Credit risk mitigation by substitution** (¶18-25): eligible collateral, guarantees, credit derivatives and netting lower the exposure by
   their value (at most the exposure; a shorter protection only as ¶22 allows); a guarantor's, protection seller's or collateral issuer's
   exposure grows by the same amount.
4. **Exemptions** (¶14-15): an exempt counterparty's or row's exposure after mitigation is kept in its own columns, labelled with its code.
5. **Against Tier 1** (¶2-7): each counterparty and group, its share of Tier 1, the 10 % reporting threshold, the limit (25 %, or the tighter
   limit between systemically important banks), a breach and the amount over; the largest N; the ¶68 investigation threshold.

A row that cannot be read or measured is refused in words naming it, with a code (``LEX-Dnn``); nothing is skipped and no figure is guessed."""
from __future__ import annotations

from dataclasses import dataclass, field

from .params import ParamsError, Rules

COLUMNS = ("ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVES", "TRADING", "STRUCTURES", "CCP_CLEARING")
CONTROL = {"66B": "controls a majority of the voting rights, by agreement with other shareholders (B-2 ¶66(b))",
           "66C": "controls it through ownership or management (B-2 ¶66(c))",
           "66D": "shares substantially common ultimate ownership or management with it (B-2 ¶66(d))",
           "66E": "may appoint or dismiss a majority of its board or senior management (B-2 ¶66(e))",
           "66F": "has a controlling influence over its management or policies by contract (B-2 ¶66(f))"}
DEPENDENCE = {"69B": "has guaranteed its liabilities in a size that would make the guarantor default if called (B-2 ¶69(b))",
              "69C": "buys a significant part of its output, not easily replaced (B-2 ¶69(c))",
              "69D": "is the source both repay their loans from, with no other income (B-2 ¶69(d))",
              "69E": "would, in distress, impair its ability to repay in time (B-2 ¶69(e))",
              "69F": "would, by its insolvency or default, likely bring about its default (B-2 ¶69(f))",
              "69G": "is its only funding source with no realistic alternative (B-2 ¶69(g))"}


class MathsError(ValueError):
    """A refusal in words: a row cannot be measured (it names the row and the column)."""


@dataclass(frozen=True)
class Counterparty:
    cp_id: str
    name: str
    lei: str = ""
    parent: str = ""
    voting_share: float | None = None
    control: str = ""
    revenue_share: float | None = None
    dependence: str = ""
    note: str = ""
    sib: str = "NONE"
    exempt: str = ""
    country: str = ""
    industry_system: str = ""
    industry_code: str = ""


@dataclass(frozen=True)
class Exposure:
    exposure_id: str
    cp_id: str
    etype: str
    amount: float = 0.0
    book: str = "BANKING"
    ccf_category: str = ""
    netting_set: str = ""
    ead_supplied: float | None = None
    crm_type: str = "NONE"
    crm_amount: float = 0.0
    crm_provider: str = ""
    crm_eligible: bool = True
    crm_original_years: float | None = None
    crm_residual_years: float | None = None
    residual_years: float | None = None
    exempt: str = ""


@dataclass(frozen=True)
class Capital:
    capital_id: str
    tier1: float
    institution: str = "DSIB"


@dataclass
class Link:
    """Why a counterparty is where it is: its group, the top of the group, the reason (PARENT, CONTROL, DEPENDENCE, BOTH; blank alone) and the
    test in words with its paragraph."""
    group: str = ""
    top: str = ""
    reason: str = ""
    test: str = ""
    note: str = ""


@dataclass
class Measured:
    """One exposure measured: its value before mitigation, the CCF used, the mitigation recognised, its column, the provider it moves to, the
    exemption code that applies and where a derivative's EAD came from."""
    exposure: Exposure
    gross: float
    ccf: float | None
    reduction: float
    crm_column: str
    provider: str
    exempt: str
    source: str = ""
    note: str = ""

    @property
    def after(self) -> float:
        return self.gross - self.reduction


@dataclass
class Figures:
    """The OSFI930 columns of a counterparty or a group, in the reporting currency."""
    ON_BALANCE: float = 0.0
    OFF_BALANCE: float = 0.0
    SFT: float = 0.0
    DERIVATIVES: float = 0.0
    TRADING: float = 0.0
    STRUCTURES: float = 0.0
    CCP_CLEARING: float = 0.0
    CRM_PROVIDER: float = 0.0
    CRM_SFT: float = 0.0
    CRM_OTHER: float = 0.0
    EXEMPT_NET: float = 0.0
    EXEMPT_PROVIDER: float = 0.0

    @property
    def gross(self) -> float:
        return sum(getattr(self, c) for c in COLUMNS)

    @property
    def net(self) -> float:
        return self.gross + self.CRM_PROVIDER - self.CRM_SFT - self.CRM_OTHER

    @property
    def exempt_total(self) -> float:
        return self.EXEMPT_NET + self.EXEMPT_PROVIDER

    def add(self, other: "Figures") -> None:
        for k in self.__dataclass_fields__:
            setattr(self, k, getattr(self, k) + getattr(other, k))


@dataclass
class Entity:
    """A counterparty standing alone or a group of connected counterparties, measured against Tier 1."""
    entity_id: str
    kind: str                                   # COUNTERPARTY or GROUP
    name: str
    members: list[str]
    figures: Figures
    sib: int = 0
    limit: float = 0.0
    limit_para: str = ""
    share: float = 0.0
    gross_share: float = 0.0
    exempt_share: float = 0.0
    large: bool = False
    large_before_crm: bool = False
    exempt_large: bool = False
    breach: bool = False
    over: float = 0.0
    rank: int | None = None
    in_largest: bool = False
    investigate: bool = False
    exempt_code: str = ""
    common_risk: str = ""
    connection: str = ""


@dataclass
class Run:
    capital: Capital
    largest: int
    entities: list[Entity]
    members: dict[str, Figures]
    links: dict[str, Link]
    measured: list[Measured]
    counterparties: dict[str, Counterparty]
    rules: Rules = field(repr=False, default=None)

    def entity(self, entity_id: str) -> Entity | None:
        return next((e for e in self.entities if e.entity_id == entity_id), None)

    def entity_of(self, cp_id: str) -> Entity | None:
        g = self.links.get(cp_id)
        return self.entity(g.group if g and g.group else cp_id)

    @property
    def large_count(self) -> int:
        return sum(1 for e in self.entities if e.large or e.exempt_large)

    @property
    def breaches(self) -> int:
        return sum(1 for e in self.entities if e.breach)


# ---- 1. groups of connected counterparties -------------------------------------------------------------------------------------------
def _pct(x: float) -> str:
    return f"{x * 100:.4g} %"


def connect(cps: dict[str, Counterparty], rules: Rules) -> dict[str, Link]:
    """Each counterparty's link: the groups are the counterparties joined, through their named parents, by a B-2 test."""
    up: dict[str, str] = {}
    links = {c: Link() for c in cps}
    for cid, c in cps.items():
        if not c.parent:
            continue
        if c.parent not in cps:
            raise MathsError(f"counterparty {cid}: PARENT_ID {c.parent} is not in le-counterparties [LEX-D12]")
        if c.parent == cid:
            raise MathsError(f"counterparty {cid}: PARENT_ID names the counterparty itself [LEX-D12]")
        for share, name in ((c.voting_share, "VOTING_SHARE"), (c.revenue_share, "REVENUE_SHARE")):
            if share is not None and not 0 <= share <= 1:
                raise MathsError(f"counterparty {cid}: {name} is a fraction from 0 to 1 (found {share:g}) [LEX-D11]")
        for code, table, name in ((c.control, CONTROL, "CONTROL_INDICATOR"), (c.dependence, DEPENDENCE, "DEPENDENCE_INDICATOR")):
            if code and code not in table:
                raise MathsError(f"counterparty {cid}: {name} {code!r} is not one of {', '.join(table)} [LEX-D13]")
        p = cps[c.parent]
        control, dependence = [], []
        if c.voting_share is not None and c.voting_share > rules.control_share:
            control.append(f"{p.name} holds {_pct(c.voting_share)} of its voting rights, more than {_pct(rules.control_share)} (B-2 ¶66(a))")
        if c.control:
            control.append(f"{p.name} {CONTROL[c.control]}")
        if c.revenue_share is not None and c.revenue_share >= rules.dependence_share:
            dependence.append(f"{_pct(c.revenue_share)} of its gross receipts come from {p.name}, at least {_pct(rules.dependence_share)} (B-2 ¶69(a))")
        if c.dependence:
            dependence.append(f"{p.name} {DEPENDENCE[c.dependence]}")
        if not control and not dependence:
            links[cid].note = f"names {c.parent} as its parent, but no B-2 test holds: not grouped"
            continue
        if p.exempt and rules.exempt_link(p.exempt):
            links[cid].note = f"connected only through {p.name}, exempt under B-2 ¶{p.exempt[:2]}({p.exempt[2:].lower()}): not grouped (B-2 ¶71)"
            continue
        up[cid] = c.parent
        links[cid].reason = "BOTH" if control and dependence else "CONTROL" if control else "DEPENDENCE"
        links[cid].test = "; ".join(control + dependence)
    parent = {c: c for c in cps}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in up.items():
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    comps: dict[str, list[str]] = {}
    for c in sorted(cps):
        comps.setdefault(find(c), []).append(c)
    for members in comps.values():
        if len(members) < 2:
            continue
        tops = [m for m in members if m not in up]
        top = tops[0] if tops else members[0]                                       # a circle of parents: the smallest id is the top
        gid = f"GRP-{top}"
        for m in members:
            links[m].group, links[m].top = gid, top
        if not links[top].reason:
            links[top].reason = "PARENT"
            n = sum(1 for m in members if m != top)
            links[top].test = f"the top of the group: {n} counterpart{'y is' if n == 1 else 'ies are'} connected to it"
    return links


# ---- 2 and 3. each exposure measured, with its mitigation ----------------------------------------------------------------------------
def measure(x: Exposure, cps: dict[str, Counterparty], rules: Rules, saccr: dict | None = None) -> Measured:
    """One exposure: its value before mitigation (B-2 ¶17), the mitigation recognised (¶18-25) and who it moves to, its exemption (¶14)."""
    where = f"exposure {x.exposure_id}"
    if x.cp_id not in cps:
        raise MathsError(f"{where}: its counterparty {x.cp_id or '(blank)'} is not in le-counterparties [LEX-D05]")
    if x.etype not in rules.exposure_types():
        raise MathsError(f"{where}: EXPOSURE_TYPE {x.etype or '(blank)'!r} is not one of {', '.join(rules.exposure_types())} [LEX-D01]")
    for v, name in ((x.amount, "AMOUNT"), (x.crm_amount, "CRM_AMOUNT"), (x.ead_supplied or 0.0, "EAD_SUPPLIED")):
        if v < 0:
            raise MathsError(f"{where}: {name} must not be below 0 (found {v:g}) [LEX-D08]")
    ccf, source, notes = None, "", []
    if x.etype == "OFF_BALANCE":
        try:
            ccf = max(rules.ccf(x.ccf_category), rules.ccf_floor)
        except ParamsError as e:
            raise MathsError(f"{where}: {e}") from None
        gross = x.amount * ccf
    elif x.etype == "DERIVATIVE":
        hit = (saccr or {}).get(x.netting_set) if x.netting_set else None
        if hit is not None:
            gross, source = float(hit[0]), f"sa-ccr engine, netting set {x.netting_set} of {hit[1]}"
        elif x.ead_supplied is not None:
            gross = x.ead_supplied
            source = "supplied EAD" + (" (no SA-CCR figures: the SA-CCR module is not installed)" if saccr is None
                                       else f" (no SA-CCR figure for netting set {x.netting_set})" if x.netting_set else "")
        else:
            raise MathsError(f"{where}: a derivative needs the SA-CCR EAD of its netting set or EAD_SUPPLIED [LEX-D03]")
    else:
        gross = x.amount
    kind = x.crm_type or "NONE"
    if kind not in rules.crm_kinds():
        raise MathsError(f"{where}: CRM_TYPE {kind!r} is not one of {', '.join(rules.crm_kinds())} [LEX-D07]")
    if x.crm_provider and x.crm_provider not in cps:
        raise MathsError(f"{where}: CRM_PROVIDER_ID {x.crm_provider} is not in le-counterparties [LEX-D06]")
    if x.exempt:
        try:
            rules.exemption(x.exempt)
        except ParamsError as e:
            raise MathsError(f"{where}: {e}") from None
    value = x.crm_amount if kind != "NONE" else 0.0
    if value and not x.crm_eligible:
        notes.append("mitigation not eligible (CRM_ELIGIBLE false): not recognised (B-2 ¶20)")
        value = 0.0
    m = rules.maturity
    if value and x.crm_residual_years is not None and x.residual_years is not None and x.crm_residual_years < x.residual_years:
        orig = x.crm_original_years if x.crm_original_years is not None else x.crm_residual_years
        if orig < m["min_original_years"] or x.crm_residual_years < m["min_residual_years"]:
            notes.append(f"protection of {x.crm_residual_years:g} years left (original {orig:g}) is shorter than the exposure's {x.residual_years:g}: "
                         f"not recognised (B-2 ¶22)")
            value = 0.0
        else:
            big_t = min(m["cap_years"], x.residual_years)
            t = min(big_t, x.crm_residual_years)
            adj = value * (t - m["min_residual_years"]) / (big_t - m["min_residual_years"])
            notes.append(f"maturity mismatch: {value:,.0f} × ({t:g} − 0.25) / ({big_t:g} − 0.25) = {adj:,.0f} (B-2 ¶22)")
            value = adj
    reduction = min(value, gross)
    if value > gross:
        notes.append(f"mitigation {value:,.0f} is more than the exposure: {gross:,.0f} recognised (B-2 ¶24)")
    provider = x.crm_provider if reduction > 0 and rules.substitutes(kind) and x.crm_provider else ""
    exempt = x.exempt or cps[x.cp_id].exempt
    return Measured(x, gross, ccf, reduction, "SFT" if x.etype == "SFT" else "OTHER", provider, exempt, source, "; ".join(notes))


# ---- 4 and 5. counterparties and groups against Tier 1 -------------------------------------------------------------------------------
def figures_of(measured: list[Measured], cps: dict[str, Counterparty], rules: Rules) -> dict[str, Figures]:
    """The OSFI930 columns of each counterparty: its own exposures (exempt ones apart) and what it provides as mitigation."""
    out = {c: Figures() for c in cps}
    for m in measured:
        f = out[m.exposure.cp_id]
        if m.exempt:
            f.EXEMPT_NET += m.after
        else:
            col = rules.column_of(m.exposure.etype)
            setattr(f, col, getattr(f, col) + m.gross)
            if m.crm_column == "SFT":
                f.CRM_SFT += m.reduction
            else:
                f.CRM_OTHER += m.reduction
        if m.provider:
            p = out[m.provider]
            if cps[m.provider].exempt:
                p.EXEMPT_PROVIDER += m.reduction
            else:
                p.CRM_PROVIDER += m.reduction
    return out


def run(capital: Capital, cps: dict[str, Counterparty], exposures: list[Exposure], rules: Rules, saccr: dict | None = None,
        largest: int | None = None) -> Run:
    """Every counterparty and group of one date against Tier 1 (see the module docstring)."""
    if not capital.tier1 or capital.tier1 <= 0:
        raise MathsError(f"Tier 1 capital must be above 0 (found {capital.tier1!r} in {capital.capital_id}) [LEX-D16]")
    n = rules.largest if largest is None else int(largest)
    if not 1 <= n <= 500:
        raise MathsError(f"the list of the largest exposures holds 1 to 500 (found {n}) [LEX-D21]")
    for cid, c in cps.items():
        rules.sib_indicator(c.sib)
        if c.exempt:
            try:
                rules.exemption(c.exempt)
            except ParamsError as e:
                raise MathsError(f"counterparty {cid}: {e}") from None
    seen: dict[str, str] = {}
    for x in exposures:
        if x.etype == "DERIVATIVE" and x.netting_set:
            if x.netting_set in seen:
                raise MathsError(f"netting set {x.netting_set} is on two derivative exposures ({seen[x.netting_set]}, {x.exposure_id}): its EAD would "
                                 "count twice [LEX-D04]")
            seen[x.netting_set] = x.exposure_id
    links = connect(cps, rules)
    measured = [measure(x, cps, rules, saccr) for x in exposures]
    figs = figures_of(measured, cps, rules)
    t1 = capital.tier1
    groups: dict[str, list[str]] = {}
    for cid in sorted(cps):
        groups.setdefault(links[cid].group or cid, []).append(cid)
    entities = []
    for eid, members in groups.items():
        f = Figures()
        for m in members:
            f.add(figs[m])
        if not members[1:] and f.gross == 0 and f.CRM_PROVIDER == 0 and f.exempt_total == 0:
            continue                                                                   # a counterparty alone with nothing to measure
        is_group = eid.startswith("GRP-") and len(members) > 1
        top = links[members[0]].top if is_group else members[0]
        sib = max(rules.sib_indicator(cps[m].sib) for m in members)
        limit, para = rules.limit_for(capital.institution, sib)
        e = Entity(eid, "GROUP" if is_group else "COUNTERPARTY", cps[top].name, members, f, sib, limit, para)
        e.share, e.gross_share, e.exempt_share = f.net / t1, f.gross / t1, f.exempt_total / t1
        e.large = f.net >= rules.threshold * t1
        e.large_before_crm = f.gross >= rules.threshold * t1
        e.exempt_large = f.exempt_total >= rules.threshold * t1
        e.breach = f.net > limit * t1
        e.over = f.net - limit * t1 if e.breach else 0.0
        e.investigate = not is_group and f.net > rules.investigate * t1
        codes = sorted({cps[m].exempt for m in members if cps[m].exempt}
                       | {x.exempt for x in measured if x.exempt and x.exposure.cp_id in members})        # an exposure's own exemption too
        e.exempt_code = ",".join(codes)
        e.common_risk = cps[max(members, key=lambda m: (figs[m].net + figs[m].exempt_total, -members.index(m)))].name
        reasons = {links[m].reason for m in members}
        e.connection = ("control and economic interdependence" if ({"BOTH"} & reasons or {"CONTROL", "DEPENDENCE"} <= reasons)
                        else "control" if "CONTROL" in reasons else "economic interdependence" if "DEPENDENCE" in reasons else "")
        entities.append(e)
    ranked = sorted((e for e in entities if e.figures.net > 0), key=lambda e: (-e.figures.net, e.entity_id))
    for i, e in enumerate(ranked, 1):
        e.rank, e.in_largest = i, i <= n
    entities.sort(key=lambda e: (-max(e.figures.net, e.figures.exempt_total), e.entity_id))
    return Run(capital, n, entities, figs, links, measured, cps, rules)
