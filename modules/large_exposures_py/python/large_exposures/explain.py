# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The explanation of one counterparty or group, step by step, each step with its formula, its value and its paragraph: the Group view, the
Playground, the ``explain`` command and the engine's ``le-explain`` output read it. Nothing is computed here that the maths did not compute: the
steps are the maths' figures in words."""
from __future__ import annotations

from . import maths
from .params import Rules

NAMES = {"ON_BALANCE": "on-balance", "OFF_BALANCE": "off-balance × CCF", "SFT": "securities financing", "DERIVATIVES": "derivatives (SA-CCR EAD)",
         "TRADING": "trading book", "STRUCTURES": "funds and structures", "CCP_CLEARING": "central counterparties"}
REASONS = {"PARENT": "parent", "CONTROL": "control", "DEPENDENCE": "dependence", "BOTH": "control and dependence"}


def m0(x) -> str:
    return "" if x is None else f"{x:,.0f}".replace("-", "−")


def pc(x) -> str:
    return "" if x is None else f"{x * 100:.2f} %".replace("-", "−")


def why_grouped(run: maths.Run, e: maths.Entity) -> str:
    """The reason the group is a group, in words: how many members each test brought in, with the paragraphs."""
    if e.kind != "GROUP":
        return "Not connected to another counterparty by a B-2 test: measured alone."
    links = [run.links[m] for m in e.members]
    top = next((m for m in e.members if run.links[m].reason == "PARENT"), e.members[0])
    n_c = sum(1 for k in links if k.reason in ("CONTROL", "BOTH"))
    n_d = sum(1 for k in links if k.reason in ("DEPENDENCE", "BOTH"))
    parts = []
    if n_c:
        parts.append(f"{n_c} member{'s are' if n_c != 1 else ' is'} controlled by {'their' if n_c != 1 else 'its'} parent (voting rights or "
                     "another control indicator, B-2 ¶66)")
    if n_d:
        parts.append(f"{n_d} member{'s depend' if n_d != 1 else ' depends'} on {'their' if n_d != 1 else 'its'} parent economically (receipts or "
                     "another dependence indicator, B-2 ¶69)")
    return (f"{run.counterparties[top].name} is the top of {len(e.members)} connected counterparties: " + "; ".join(parts)
            + ". Their exposures count as one (B-2 ¶63-65).")


def steps(run: maths.Run, e: maths.Entity, rules: Rules) -> list[dict]:
    """The ladder of one counterparty or group: Tier 1 and the limit, why grouped, gross, mitigation, as provider, exempt, after mitigation,
    the share of Tier 1, the reporting threshold, the limit, the rank."""
    f, t1, out = e.figures, run.capital.tier1, []

    def add(title, formula, value, para, note=""):
        out.append({"step": len(out) + 1, "title": title, "formula": formula, "value": value, "para": para, "note": note})

    add("Tier 1 capital", f"Tier 1 = {m0(t1)} ({run.capital.capital_id}); the bank is a {'G-SIB' if run.capital.institution == 'GSIB' else 'D-SIB'}",
        t1, "B-2 ¶2")
    add("Why grouped" if e.kind == "GROUP" else "Connected counterparties", why_grouped(run, e), float(len(e.members)), "B-2 ¶63-71",
        "; ".join(f"{run.counterparties[m].name}: {REASONS.get(run.links[m].reason, '')} — {run.links[m].test}" for m in e.members
                  if run.links[m].reason and run.links[m].reason != "PARENT")[:1500])
    used = [c for c in maths.COLUMNS if getattr(f, c)]
    add("Gross exposure", (" + ".join(f"{NAMES[c]} {m0(getattr(f, c))}" for c in used) + f" = {m0(f.gross)}") if used else "no exposure subject to the limits: 0",
        f.gross, "B-2 ¶16-17", derivative_note(run, e))
    crm = f.CRM_SFT + f.CRM_OTHER
    add("Credit risk mitigation", f"− (collateral on securities financing {m0(f.CRM_SFT)} + collateral, guarantees, credit derivatives and netting "
        f"{m0(f.CRM_OTHER)}) = − {m0(crm)}", -crm, "B-2 ¶18-24", mitigation_note(run, e))
    if f.CRM_PROVIDER:
        add("As a provider of mitigation", f"+ {m0(f.CRM_PROVIDER)}: what its guarantees, protection or collateral took off other exposures", f.CRM_PROVIDER,
            "B-2 ¶25")
    add("Exposure after mitigation", f"{m0(f.gross)} − {m0(crm)}" + (f" + {m0(f.CRM_PROVIDER)}" if f.CRM_PROVIDER else "") + f" = {m0(f.net)}", f.net,
        "B-2 ¶18", "the amount subject to the limit")
    if f.exempt_total:
        add("Exempt exposures", f"after mitigation {m0(f.EXEMPT_NET)} + as a provider {m0(f.EXEMPT_PROVIDER)} = {m0(f.exempt_total)} "
            f"({pc(e.exempt_share)} of Tier 1)", f.exempt_total, "B-2 ¶14-15",
            "; ".join(f"{c}: {rules.exemption(c)}" for c in sorted(exempt_codes(run, e))) + "; kept and reported, outside the limit")
    add("Share of Tier 1", f"{m0(f.net)} / {m0(t1)} = {pc(e.share)}", e.share, "B-2 ¶2, ¶5")
    thr = rules.threshold
    add("Reporting threshold", f"{pc(e.share)} {'≥' if e.large else '<'} {pc(thr)}: {'a large exposure' if e.large else 'not a large exposure'}"
        + (f"; before mitigation {pc(e.gross_share)} {'≥' if e.large_before_crm else '<'} {pc(thr)}" if f.gross != f.net else "")
        + (f"; exempt {pc(e.exempt_share)} ≥ {pc(thr)}: an exempt exposure that meets the definition" if e.exempt_large else ""),
        thr, "B-2 ¶3-4", ("reported before and after mitigation" if e.large or e.large_before_crm else "reported as exempt (B-2 ¶4(c))" if e.exempt_large else ""))
    sib = {0: "no systemically important bank in it", 1: "it includes a Canadian D-SIB", 2: "it includes a G-SIB"}[e.sib]
    add("Limit", f"{pc(e.limit)} of Tier 1 = {m0(e.limit * t1)} ({sib}); {m0(f.net)} " + (f"> {m0(e.limit * t1)}: over by {m0(e.over)} "
        f"({pc(e.share - e.limit)} of Tier 1)" if e.breach else f"≤ {m0(e.limit * t1)}: within the limit"), e.limit, f"{e.limit_para}; B-2 ¶5-8",
        "a breach: identify, act and tell OSFI at once (B-2 ¶8)" if e.breach else "")
    add("Rank", (f"{e.rank} of the exposures subject to the limits, largest first; " + (f"in the largest {run.largest}" if e.in_largest
        else f"outside the largest {run.largest}")) if e.rank else "no exposure subject to the limits: not ranked", float(e.rank or 0), "B-2 ¶4(d)",
        f"above {pc(rules.investigate)} of Tier 1 and alone: investigate its economic interdependence with others (B-2 ¶68)" if e.investigate else "")
    return out


def exempt_codes(run: maths.Run, e: maths.Entity) -> set[str]:
    mine = set(e.members)
    return {m.exempt for m in run.measured if m.exempt and m.exposure.cp_id in mine} | {run.counterparties[m.provider].exempt for m in run.measured
                                                                                           if m.provider in mine and run.counterparties[m.provider].exempt}


def derivative_note(run: maths.Run, e: maths.Entity) -> str:
    mine = set(e.members)
    mine_d = [m for m in run.measured if m.exposure.cp_id in mine and m.exposure.etype == "DERIVATIVE"]
    engine = [m for m in mine_d if m.source.startswith("sa-ccr")]
    given = [m for m in mine_d if not m.source.startswith("sa-ccr")]
    parts = ([f"{len(engine)} netting set{'s' if len(engine) != 1 else ''} at the sa-ccr engine's EAD ({engine[0].source.rsplit(' of ', 1)[-1]})"] if engine else []) \
        + ([f"{len(given)} at the EAD supplied" + (" (" + given[0].source.split("(", 1)[1] if "(" in given[0].source and len(given) == 1 else
            " (the SA-CCR module is not installed)" if "not installed" in given[0].source else " (no SA-CCR figure for them)")] if given else [])
    return ("derivatives: " + "; ".join(parts)) if parts else ""


def mitigation_note(run: maths.Run, e: maths.Entity) -> str:
    mine = set(e.members)
    notes = [f"{m.exposure.exposure_id}: {m.note}" for m in run.measured if m.exposure.cp_id in mine and m.note]
    moved = [f"{m0(m.reduction)} of {m.exposure.exposure_id} to {run.counterparties[m.provider].name}" for m in run.measured
             if m.exposure.cp_id in mine and m.provider and m.provider not in mine]
    return "; ".join((["substituted: " + ", ".join(moved[:5]) + (f" and {len(moved) - 5} more" if len(moved) > 5 else "")] if moved else []) + notes[:5])


def explain_text(run: maths.Run, e: maths.Entity, rules: Rules) -> str:
    lines = [f"{'Group' if e.kind == 'GROUP' else 'Counterparty'} {e.entity_id} ({e.name}): {pc(e.share)} of Tier 1"
             + (f", over its {pc(e.limit)} limit by {m0(e.over)}" if e.breach else "")
             + (f"; exempt {pc(e.exempt_share)} of Tier 1 ({e.exempt_code})" if e.figures.exempt_total else "")]
    lines += [f"{s['step']}. {s['title']}: {s['formula']} [{s['para']}]" + (f" ({s['note']})" if s["note"] else "") for s in steps(run, e, rules)]
    return "\n".join(lines)
