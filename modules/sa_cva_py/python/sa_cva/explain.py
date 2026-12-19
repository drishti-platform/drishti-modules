# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Explain: the numbers behind each step of the SA-CVA, from the weighted sensitivities of one bucket to its K_b and S_b, the class capital across the
buckets and the total, in words, from the same objects and the same sums the maths used (``maths.bucket_parts``, ``maths.class_parts``): nothing is
recomputed differently. Each step names the OSFI CAR 2027 Chapter 8 paragraph it follows."""
from __future__ import annotations

from math import fsum, sqrt

from . import maths
from .maths import Bucket, ClassCapital, SaCvaResult
from .params import Rules

#: the paragraphs of the steps (the parameters cite their own in sacva-parameters.yaml)
PARA_BUCKET = "Ch.8 para 54(1)"
PARA_CAP = "Ch.8 para 54(3)"
PARA_TOTAL = "Ch.8 para 43-44, 46"


def label(f) -> str:
    """A factor as people name it: the reference name, the factor and the quality that are given (``BANKA/5Y/IG``, ``1Y``)."""
    return "/".join(x for x in (f.name, f.factor, f.quality) if x)


def n2(x: float) -> str:
    return f"{x:,.2f}"


def pm(x: float) -> str:
    """A term after another in a formula: ``+ 1,234.50`` or ``− 1,234.50``."""
    return f"+ {x:,.2f}" if x >= 0 else f"− {-x:,.2f}"


def weight_entry(rules: Rules, risk_class: str, sens_type: str, bucket: str) -> str:
    """The id of the parameter that weights the factors of one bucket (``ir_delta_major``, ``fx_vega``, ``ccs_delta_risk_weight``)."""
    if risk_class == "IR":
        return "ir_vega" if sens_type == "VEGA" else "ir_delta_major" if bucket in rules.entries["ir_delta_major"]["currencies"] else "ir_delta_other"
    if risk_class == "FX":
        return "fx_vega" if sens_type == "VEGA" else "fx_delta"
    return "ccs_delta_risk_weight"


def gamma_entry(risk_class: str) -> str:
    return {"IR": "ir_gamma", "FX": "fx_gamma"}.get(risk_class, "ccs_delta_gamma")


def osfi(rules: Rules, pid: str) -> str:
    return str(rules.entries[pid]["osfi"])


def explain_bucket(b: Bucket, rules: Rules) -> dict:
    """The weighted sensitivities, the correlations used for every pair, the three terms under K_b's root, K_b with and without the hedge term, and S_b
    of one bucket, with the OSFI paragraph of each step."""
    pairs = []
    for i, a in enumerate(b.factors):
        for c in b.factors[i + 1:]:
            r = rules.rho(b.risk_class, b.sens_type, b.bucket, (a.factor, a.name, a.quality), (c.factor, c.name, c.quality))
            pairs.append({"a": label(a), "b": label(c), "rho": r, "term": 2 * r * a.ws * c.ws})
    own, cross, hedge = maths.bucket_parts(b.factors, rules)
    return {
        "bucket": f"{b.risk_class} {b.sens_type} {b.bucket}",
        "weighted": [{"factor": label(f), "s_cva": f.s_cva, "s_hedge": f.s_hdg, "rw": f.rw, "ws_cva": f.ws_cva, "ws_hedge": f.ws_hdg, "ws": f.ws}
                     for f in b.factors],
        "pairs": pairs,
        "hedging_disallowance": rules.hedging_disallowance,
        "own": own,
        "cross": cross,
        "r_term": hedge,
        "radicand": own + cross + hedge,
        "k_b": b.k_b,
        "k_b_without_r": sqrt(max(own + cross, 0.0)),
        "sum_ws": b.sum_ws,
        "s_b": b.s_b,
        "capped": abs(b.sum_ws) > b.k_b,
        "para_weights": osfi(rules, weight_entry(rules, b.risk_class, b.sens_type, b.bucket)),
    }


def explain_class(c: ClassCapital, rules: Rules) -> dict:
    """One class and sensitivity type across its buckets: the sum of K_b squared, the cross-bucket term, the root of each, m_CVA and the capital."""
    own, cross = maths.class_parts(c.buckets, rules)
    root_own, root_all = sqrt(own), sqrt(max(own + cross, 0.0))
    scalar = c.risk_class in ("IR", "FX")
    return {
        "class": f"{c.risk_class} {c.sens_type}",
        "buckets": [{"bucket": b.bucket, "k_b": b.k_b, "s_b": b.s_b, "sum_ws": b.sum_ws, "capped": abs(b.sum_ws) > b.k_b} for b in c.buckets],
        "own": own,
        "cross": cross,
        "root_own": root_own,
        "root_all": root_all,
        "gamma": rules.gamma(c.risk_class, c.sens_type, c.buckets[0].bucket, c.buckets[0].bucket) if scalar else None,
        "gamma_adds": root_all - root_own,
        "m_cva": rules.m_cva,
        "m_adds": c.capital - root_all,
        "capital": c.capital,
        "capped": sum(1 for b in c.buckets if abs(b.sum_ws) > b.k_b),
        "para_gamma": osfi(rules, gamma_entry(c.risk_class)),
        "para_m": osfi(rules, "m_cva"),
    }


def explain_total(result: SaCvaResult, unhedged: SaCvaResult | None = None) -> dict:
    """The total: the plain sum of the class capitals (no diversification between classes, nor between delta and vega), and the same book without
    its hedge rows when given."""
    out = {"classes": [{"class": f"{c.risk_class} {c.sens_type}", "capital": c.capital, "buckets": len(c.buckets),
                        "capped": sum(1 for b in c.buckets if abs(b.sum_ws) > b.k_b)} for c in result.classes],
           "capital": result.capital, "para": PARA_TOTAL}
    if unhedged is not None:
        saves = unhedged.capital - result.capital
        out.update(unhedged=unhedged.capital, hedges_save=saves, share=saves / unhedged.capital if unhedged.capital else 0.0)
    return out


def bucket_steps(b: Bucket, rules: Rules) -> list[dict]:
    """The three steps of one bucket (weight, K_b, the cap), each a title, the formula with the numbers, the value, the paragraphs and a note."""
    e = explain_bucket(b, rules)
    r = rules.hedging_disallowance
    hedge_note = (f"the R term adds {n2(e['r_term'])} to the radicand: the hedge is not free (K_b without it {n2(e['k_b_without_r'])})" if e["r_term"]
                  else "no hedge in this bucket: the R term is 0")
    if e["capped"]:
        cap_note = "cap active: Σ WS exceeds K_b, so S_b is held to K_b" if b.sum_ws > 0 else "cap active: Σ WS is below −K_b, so S_b is held to −K_b"
    else:
        cap_note = "free: Σ WS lies within ±K_b, so S_b is Σ WS"
    hh = fsum(f.ws_hdg * f.ws_hdg for f in b.factors)
    return [
        {"step": 1, "title": "Weight each factor", "formula": f"WS_k = RW_k × (s_k CVA − s_k hedge);  Σ WS = {n2(b.sum_ws)}", "value": b.sum_ws,
         "para": e["para_weights"], "note": f"{len(b.factors)} factor{'s' if len(b.factors) != 1 else ''} in the bucket"},
        {"step": 2, "title": "Bucket capital K_b",
         "formula": (f"K_b = √( Σ WS² + Σ_k≠l ρ_kl WS_k WS_l + R Σ(RW × hedge)² ) = √( {n2(e['own'])} {pm(e['cross'])} + {r:g} × {n2(hh)} )"
                     f" = √( {n2(e['radicand'])} ) = {n2(b.k_b)}"),
         "value": b.k_b, "para": f"{PARA_BUCKET}; {e['para_weights']}", "note": hedge_note},
        {"step": 3, "title": "Cap the bucket sum S_b",
         "formula": f"S_b = max( −K_b, min( K_b, Σ WS ) ) = max( {n2(-b.k_b)}, min( {n2(b.k_b)}, {n2(b.sum_ws)} ) ) = {n2(b.s_b)}",
         "value": b.s_b, "para": PARA_CAP, "note": cap_note},
    ]


def class_step(c: ClassCapital, rules: Rules) -> dict:
    """The fourth step: the class capital across its buckets."""
    e = explain_class(c, rules)
    lead = f"γ = {e['gamma']:g} between any two buckets" if e["gamma"] is not None else "γ of each pair of buckets from Table 6"
    note = lead + ("; the S_b of a capped bucket is its K_b, so the cap lowers the cross term" if e["capped"] else "")
    return {"step": 4, "title": "Class capital, across buckets",
            "formula": f"K = m_CVA × √( Σ K_b² + Σ_b≠c γ_bc S_b S_c ) = {e['m_cva']:g} × √( {n2(e['own'])} {pm(e['cross'])} ) = {n2(c.capital)}",
            "value": c.capital, "para": f"{e['para_gamma']}; {e['para_m']}", "note": note}


def total_step(result: SaCvaResult, unhedged: SaCvaResult | None = None) -> dict:
    """The fifth step: the sum of the class capitals."""
    e = explain_total(result, unhedged)
    parts = " + ".join(n2(c["capital"]) for c in e["classes"]) or "0.00"
    note = "no diversification between classes or between delta and vega"
    if unhedged is not None:
        note += f"; without the hedge rows the capital is {n2(e['unhedged'])}: the hedges save {n2(e['hedges_save'])} ({e['share']:.1%})"
    return {"step": 5, "title": "Total", "formula": f"SA-CVA = Σ class capitals = {parts} = {n2(result.capital)}", "value": result.capital,
            "para": PARA_TOTAL, "note": note}


def explain_text(b: Bucket, rules: Rules) -> str:
    """One bucket as a few lines of text."""
    e = explain_bucket(b, rules)
    lines = [f"Bucket {e['bucket']} (OSFI CAR Ch.8 para 52-54)"]
    for w in e["weighted"]:
        lines.append(f"  WS {w['factor']}: RW {w['rw']:.4%} x (CVA {w['s_cva']:,.2f} - hedge {w['s_hedge']:,.2f}) = {w['ws']:,.4f}")
    for p in e["pairs"]:
        lines.append(f"  rho({p['a']}, {p['b']}) = {p['rho']:.4f}: cross term {p['term']:,.4f}")
    lines.append(f"  K_b = {e['k_b']:,.4f} (hedging disallowance R = {e['hedging_disallowance']})")
    lines.append(f"  S_b = max(-K_b, min(K_b, {e['sum_ws']:,.4f})) = {e['s_b']:,.4f}" + (" (capped)" if e["capped"] else ""))
    return "\n".join(lines)
