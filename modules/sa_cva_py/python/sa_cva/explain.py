# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Explain: the numbers behind one bucket's K_b and S_b, in words, from the same objects the maths returned (nothing is recomputed differently)."""
from __future__ import annotations

from .maths import Bucket
from .params import Rules


def explain_bucket(b: Bucket, rules: Rules) -> dict:
    """The weighted sensitivities, the correlations used for every pair, K_b and S_b of one bucket, with the OSFI paragraph of each step."""
    pairs = []
    for i, a in enumerate(b.factors):
        for c in b.factors[i + 1:]:
            r = rules.rho(b.risk_class, b.sens_type, b.bucket, (a.factor, a.name, a.quality), (c.factor, c.name, c.quality))
            pairs.append({"a": _label(a), "b": _label(c), "rho": r, "term": 2 * r * a.ws * c.ws})
    return {
        "bucket": f"{b.risk_class} {b.sens_type} {b.bucket}",
        "weighted": [{"factor": _label(f), "s_cva": f.s_cva, "s_hedge": f.s_hdg, "rw": f.rw, "ws_cva": f.ws_cva, "ws_hedge": f.ws_hdg, "ws": f.ws}
                     for f in b.factors],
        "pairs": pairs,
        "hedging_disallowance": rules.hedging_disallowance,
        "k_b": b.k_b,
        "sum_ws": b.sum_ws,
        "s_b": b.s_b,
        "capped": abs(b.sum_ws) > b.k_b,
    }


def explain_text(b: Bucket, rules: Rules) -> str:
    """The same as a few lines of text."""
    e = explain_bucket(b, rules)
    lines = [f"Bucket {e['bucket']} (OSFI CAR Ch.8 para 52-54)"]
    for w in e["weighted"]:
        lines.append(f"  WS {w['factor']}: RW {w['rw']:.4%} x (CVA {w['s_cva']:,.2f} - hedge {w['s_hedge']:,.2f}) = {w['ws']:,.4f}")
    for p in e["pairs"]:
        lines.append(f"  rho({p['a']}, {p['b']}) = {p['rho']:.4f}: cross term {p['term']:,.4f}")
    lines.append(f"  K_b = {e['k_b']:,.4f} (hedging disallowance R = {e['hedging_disallowance']})")
    lines.append(f"  S_b = max(-K_b, min(K_b, {e['sum_ws']:,.4f})) = {e['s_b']:,.4f}" + (" (capped)" if e["capped"] else ""))
    return "\n".join(lines)


def _label(f) -> str:
    return "/".join(x for x in (f.name, f.factor, f.quality) if x)
