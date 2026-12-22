# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The explanation of one netting set's EAD, step by step, each step with its formula, its value and its paragraph: the Playground's Explain
tab, the ``explain`` command and the engine's ``saccr-explain`` output read it. Nothing is computed here that the maths did not compute: the
steps are the maths' figures in words."""
from __future__ import annotations

from . import maths
from .params import Rules


def n0(x) -> str:
    return "" if x is None else f"{x:,.0f}".replace("-", "−")


def n2(x) -> str:
    return "" if x is None else f"{x:,.2f}".replace("-", "−")


def n6(x) -> str:
    return "" if x is None else f"{x:.6f}".replace("-", "−")


def trade_formula(f: maths.TradeFigures) -> str:
    t = f.trade
    d = (f"d = {n0(abs(t.notional))} × SD {n6(f.sd)} = {n0(f.d)}" if f.sd is not None else f"d = {n0(f.d)}")
    delta = (f"δ = {'+' if f.delta >= 0 else '−'}Φ({'' if (t.option_type, t.bought_sold) in (('CALL', 'BOUGHT'), ('CALL', 'SOLD')) else '−'}d1), d1 = {n6(f.d1)} → {n6(f.delta)}"
             if f.d1 is not None else f"δ = {n6(f.delta) if t.ttype == 'CDO_TRANCHE' else ('+1' if f.delta > 0 else '−1')}")
    return f"{d}; {delta}; MF = {n6(f.mf)}; D = δ × d × MF = {n0(f.eff)}"


def class_formula(a: maths.AssetClass) -> str:
    parts = []
    for h in a.hedging_sets:
        if a.asset_class == "IR":
            ds = ", ".join(f"{p.key} {n0(p.eff)}" for p in h.parts)
            parts.append(f"{h.key}: EN = √(D1² + D2² + D3² + 1.4 D1D2 + 1.4 D2D3 + 0.6 D1D3) over {ds} = {n0(h.effective_notional)}; "
                         f"AddOn = {h.parts[0].sf:.2%} × EN = {n0(h.addon)}")
        elif a.asset_class == "FX":
            parts.append(f"{h.key}: AddOn = {h.parts[0].sf:.2%} × |{n0(h.parts[0].eff)}| = {n0(h.addon)}")
        else:
            ks = ", ".join(f"{p.key} {p.sf:.2%} × {n0(p.eff)} = {n0(p.addon)} (ρ {p.rho:g})" for p in h.parts)
            parts.append(f"{h.key}: {ks}; AddOn = √((Σ ρ AddOn)² + Σ (1 − ρ²) AddOn²) = √({n0(h.systematic)}² + {n0(h.idiosyncratic)}) = {n0(h.addon)}")
    return "; ".join(parts) + f"; AddOn_{a.asset_class} = {n0(a.addon)}"


PARA = {"V": "Ch.7 para 98, 105", "RC_U": "Ch.7 para 105", "RC_M": "Ch.7 para 112-114", "TRADE": "Ch.7 para 124-143",
        "IR": "Ch.7 para 147", "FX": "Ch.7 para 148-149", "CREDIT": "Ch.7 para 150-154", "EQUITY": "Ch.7 para 156",
        "COMMODITY": "Ch.7 para 159-161", "AGG": "Ch.7 para 119", "MULT": "Ch.7 para 117-118", "EAD": "Ch.7 para 93", "CAP": "CRE52.2"}


def steps(r: maths.SetResult, rules: Rules) -> list[dict]:
    """The ladder of one netting set: V and C, RC, each trade, each asset class, the aggregate add-on, the multiplier, PFE, EAD (and the cap)."""
    ns = r.netting_set
    out = []

    def add(title, formula, value, para, note=""):
        out.append({"step": len(out) + 1, "title": title, "formula": formula, "value": value, "para": para, "note": note})

    add("Net value V and collateral C", f"V = Σ MTM = {n2(r.v)}; C = VM {n2(ns.vm)} + NICA {n2(ns.nica)} = {n2(r.c)}", r.v - r.c, PARA["V"],
        "V − C below zero lowers the multiplier" if r.v - r.c < 0 else "")
    if ns.margined:
        add("Replacement cost (margined)", f"RC = max(V − C, TH + MTA − NICA, 0) = max({n2(r.v - r.c)}, {n2(ns.threshold)} + {n2(ns.mta)} − {n2(ns.nica)}, 0) = {n2(r.rc)}",
            r.rc, PARA["RC_M"], f"MPOR {r.mpor:g} days, MF = {rules.margined_mf:g} × √(MPOR / {rules.year_days:g}) for every trade")
    else:
        add("Replacement cost", f"RC = max(V − C, 0) = max({n2(r.v - r.c)}, 0) = {n2(r.rc)}", r.rc, PARA["RC_U"])
    for f in r.trades:
        add(f"Trade {f.trade.trade_id} ({f.trade.asset_class}" + ("" if f.hedging_key == f.trade.asset_class else f" {f.hedging_key}") + ")", trade_formula(f), f.eff, PARA["TRADE"])
    for a in r.classes:
        add(f"Add-on {a.asset_class}", class_formula(a), a.addon, PARA[a.asset_class])
    add("Aggregate add-on", " + ".join(f"{a.asset_class} {n0(a.addon)}" for a in r.classes) + f" = {n0(r.addon)}" if r.classes else "no trades: 0",
        r.addon, PARA["AGG"])
    f = rules.floor
    add("Multiplier", (f"min(1, {f:g} + {1 - f:g} × exp((V − C) / (2 × {1 - f:g} × AddOn))) = min(1, {f:g} + {1 - f:g} × exp({n2(r.v - r.c)} / "
                       f"(2 × {1 - f:g} × {n0(r.addon)}))) = {n6(r.multiplier)}") if r.addon > 0 else "no add-on: 1", r.multiplier, PARA["MULT"],
        "1 while V − C is not negative" if r.multiplier == 1 else "")
    add("PFE", f"PFE = multiplier × AddOn = {n6(r.multiplier)} × {n0(r.addon)} = {n0(r.pfe)}", r.pfe, PARA["AGG"])
    a = rules.alpha
    if ns.margined:
        add("EAD", f"EAD margined = {a:g} × ({n0(r.rc)} + {n0(r.pfe)}) = {n0(r.ead_margined)}; unmargined = {a:g} × ({n0(r.rc_unmargined)} + "
                   f"{n6(r.multiplier_unmargined)} × {n0(r.addon_unmargined)}) = {n0(r.ead_unmargined)}; EAD = {n0(r.ead)}", r.ead,
            f"{PARA['EAD']}; {PARA['CAP']}", "capped at the unmargined EAD" if r.capped else "the margined EAD is the smaller")
    else:
        add("EAD", f"EAD = {a:g} × (RC + PFE) = {a:g} × ({n0(r.rc)} + {n0(r.pfe)}) = {n0(r.ead)}", r.ead, PARA["EAD"])
    return out


def explain_text(r: maths.SetResult, rules: Rules) -> str:
    """The steps as plain text, one line a step."""
    lines = [f"Netting set {r.netting_set.netting_set}" + (f" ({r.netting_set.counterparty})" if r.netting_set.counterparty else "")
             + (", margined" if r.netting_set.margined else ", unmargined") + f": EAD {n0(r.ead)}"]
    lines += [f"{s['step']}. {s['title']}: {s['formula']} [{s['para']}]" + (f" ({s['note']})" if s["note"] else "") for s in steps(r, rules)]
    return "\n".join(lines)
