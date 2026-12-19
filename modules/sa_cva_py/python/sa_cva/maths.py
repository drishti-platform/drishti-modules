# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The SA-CVA and reduced BA-CVA capital of OSFI CAR 2027 Chapter 8, pure Python (``math.fsum``, no numpy).

SA-CVA (para 48-54), per risk class and sensitivity type (IR, FX, CCS; delta, vega):
    WS_k      = RW_k * s_k(CVA)  -  RW_k * s_k(hedges)                            (para 52-53)
    K_b       = sqrt( sum WS_k^2 + sum over k != l of rho_kl WS_k WS_l + R * sum (RW_k s_k(hedges))^2 )     (para 54(1), R = 0.01)
    S_b       = max( -K_b, min( K_b, sum_k WS_k ) )                              (para 54(3), always the capped form)
    K         = m_CVA * sqrt( sum K_b^2 + sum over b != c of gamma_bc S_b S_c )   (para 54(2), m_CVA = 1)
The capital is the plain sum of the class capitals (para 43-44, 46).

BA-CVA reduced (para 15-16):
    SCVA_c    = (1/alpha) * RW_c * sum over netting sets of M * EAD * DF,  DF = (1 - exp(-0.05 M)) / (0.05 M)
    K_reduced = sqrt( (rho sum SCVA_c)^2 + (1 - rho^2) sum SCVA_c^2 ),   capital = DS * K_reduced

Every sum is ``math.fsum`` over rows put in a fixed order, so the result does not depend on the order the rows arrive in."""
from __future__ import annotations

from math import exp, fsum, sqrt
from typing import NamedTuple

from .params import Rules


class MathsError(ValueError):
    """A refusal in words: the inputs or the parameters give a number the method cannot take the root of, or an input is unusable."""


class Sens(NamedTuple):
    """One supplied sensitivity: the change in CVA (``source`` CVA) or in the hedges' value (``HEDGE``) per unit shift of one risk factor."""
    risk_class: str
    sens_type: str
    bucket: str
    factor: str
    source: str
    amount: float
    name: str = ""
    quality: str = ""


class Factor(NamedTuple):
    risk_class: str
    sens_type: str
    bucket: str            # the canonical bucket
    raw_bucket: str
    factor: str
    name: str
    quality: str
    s_cva: float
    s_hdg: float
    rw: float
    ws_cva: float
    ws_hdg: float
    ws: float


class Bucket(NamedTuple):
    risk_class: str
    sens_type: str
    bucket: str
    factors: tuple
    sum_ws: float
    ws_cva: float
    ws_hdg: float
    k_b: float
    s_b: float


class ClassCapital(NamedTuple):
    risk_class: str
    sens_type: str
    buckets: tuple
    capital: float


class SaCvaResult(NamedTuple):
    classes: tuple
    capital: float


def aggregate(sens, rules: Rules) -> list[Factor]:
    """The factors: rows of one factor added (CVA and hedge apart), the weight applied. Sorted, so the order of the input rows is immaterial."""
    cva: dict = {}
    hdg: dict = {}
    for s in sens:
        if s.source not in ("CVA", "HEDGE"):
            raise MathsError(f"SOURCE {s.source!r} must be CVA or HEDGE")
        if s.risk_class not in ("IR", "FX", "CCS") or s.sens_type not in ("DELTA", "VEGA"):
            raise MathsError(f"{s.risk_class!r} {s.sens_type!r} is not a class this release computes (IR, FX, CCS; DELTA, VEGA)")
        key = (s.risk_class, s.sens_type, rules.bucket(s.risk_class, s.bucket), s.bucket, s.factor, s.name, s.quality)
        (cva if s.source == "CVA" else hdg).setdefault(key, []).append(float(s.amount))
        (hdg if s.source == "CVA" else cva).setdefault(key, [])
    out = []
    for key in sorted(cva):
        rc, st, cb, rb, fac, name, qual = key
        rw = rules.risk_weight(rc, st, rb, fac, qual)
        s_cva, s_hdg = fsum(cva[key]), fsum(hdg[key])
        ws_cva, ws_hdg = rw * s_cva, rw * s_hdg
        out.append(Factor(rc, st, cb, rb, fac, name, qual, s_cva, s_hdg, rw, ws_cva, ws_hdg, ws_cva - ws_hdg))
    return out


def _root(radicand: float, scale: float, what: str) -> float:
    if radicand < -1e-9 * max(1.0, scale):
        raise MathsError(f"{what} is {radicand!r}, below zero: the correlations given are not a valid matrix, so no capital is defined")
    return sqrt(max(radicand, 0.0))


def bucket_order(factors) -> list:
    """A bucket's factors in the one order every sum over them uses."""
    return sorted(factors, key=lambda f: (f.factor, f.name, f.quality, f.raw_bucket))


def bucket_parts(factors, rules: Rules) -> tuple[float, float, float]:
    """The three terms under K_b's root: the sum of WS squared, the correlated cross terms and R times the hedges' own weighted squares."""
    fs = bucket_order(factors)
    f0 = fs[0]
    own = fsum(f.ws * f.ws for f in fs)
    cross = fsum(rules.rho(f0.risk_class, f0.sens_type, f0.bucket, (a.factor, a.name, a.quality), (b.factor, b.name, b.quality)) * a.ws * b.ws
                 for i, a in enumerate(fs) for j, b in enumerate(fs) if i != j)
    hedge = rules.hedging_disallowance * fsum(f.ws_hdg * f.ws_hdg for f in fs)
    return own, cross, hedge


def bucket_capital(factors, rules: Rules) -> Bucket:
    """K_b and S_b of one bucket's factors."""
    fs = bucket_order(factors)
    f0 = fs[0]
    own, cross, hedge = bucket_parts(fs, rules)
    k_b = _root(own + cross + hedge, own, f"the bucket {f0.risk_class} {f0.sens_type} {f0.bucket} radicand")
    sum_ws = fsum(f.ws for f in fs)
    return Bucket(f0.risk_class, f0.sens_type, f0.bucket, tuple(fs), sum_ws, fsum(f.ws_cva for f in fs), fsum(f.ws_hdg for f in fs), k_b,
                  max(-k_b, min(k_b, sum_ws)))


def class_parts(buckets, rules: Rules) -> tuple[float, float]:
    """The two terms under the class root: the sum of K_b squared and the cross-bucket terms gamma S_b S_c."""
    bs = sorted(buckets, key=lambda b: b.bucket)
    b0 = bs[0]
    own = fsum(b.k_b * b.k_b for b in bs)
    cross = fsum(rules.gamma(b0.risk_class, b0.sens_type, b.bucket, c.bucket) * b.s_b * c.s_b for i, b in enumerate(bs) for j, c in enumerate(bs) if i != j)
    return own, cross


def class_capital(buckets, rules: Rules) -> ClassCapital:
    """The capital of one risk class and sensitivity type from its buckets."""
    bs = sorted(buckets, key=lambda b: b.bucket)
    b0 = bs[0]
    own, cross = class_parts(bs, rules)
    k = rules.m_cva * _root(own + cross, own, f"the {b0.risk_class} {b0.sens_type} across-bucket radicand")
    return ClassCapital(b0.risk_class, b0.sens_type, tuple(bs), k)


def sa_cva(sens, rules: Rules) -> SaCvaResult:
    """The SA-CVA capital of the supplied sensitivities: the sum of the class capitals."""
    groups: dict = {}
    for f in aggregate(sens, rules):
        groups.setdefault((f.risk_class, f.sens_type), {}).setdefault(f.bucket, []).append(f)
    classes = tuple(class_capital([bucket_capital(fs, rules) for fs in groups[key].values()], rules) for key in sorted(groups))
    return SaCvaResult(classes, fsum(c.capital for c in classes))


# --- BA-CVA, reduced version ---

class Exposure(NamedTuple):
    """One netting set: its counterparty (with sector and quality), its EAD from the CCR calculation and its effective maturity in years."""
    netting_set: str
    counterparty: str
    sector: str
    quality: str
    ead: float
    maturity: float


class Counterparty(NamedTuple):
    counterparty: str
    rw: float
    scva: float


class BaCvaResult(NamedTuple):
    counterparties: tuple
    sum_scva: float
    k_reduced: float
    capital: float


def discount_factor(maturity: float, rules: Rules) -> float:
    """DF = (1 - exp(-0.05 M)) / (0.05 M)."""
    r = rules.ba("ba_cva_discount_rate")
    return (1.0 - exp(-r * maturity)) / (r * maturity)


def ba_cva(exposures, rules: Rules) -> BaCvaResult:
    """The reduced BA-CVA capital (the full version with hedges is not in this release)."""
    per: dict = {}
    for e in exposures:
        if not e.maturity > 0 or e.ead < 0:
            raise MathsError(f"netting set {e.netting_set}: EAD must be at least 0 and the effective maturity above 0 (found EAD {e.ead!r}, M {e.maturity!r})")
        rw = rules.ba_weight(e.sector, e.quality)
        prev = per.get(e.counterparty)
        if prev is not None and prev[0] != rw:
            raise MathsError(f"counterparty {e.counterparty} has netting sets with different sector or quality: one counterparty, one weight (CAR Ch.8 para 16)")
        per.setdefault(e.counterparty, (rw, []))[1].append(e.maturity * e.ead * discount_factor(e.maturity, rules))
    alpha, rho, ds = rules.ba("ba_cva_alpha"), rules.ba("ba_cva_rho"), rules.ba("ba_cva_discount_scalar")
    cps = tuple(Counterparty(c, rw, rw / alpha * fsum(terms)) for c, (rw, terms) in sorted(per.items()))
    total = fsum(c.scva for c in cps)
    k = sqrt((rho * total) ** 2 + (1.0 - rho * rho) * fsum(c.scva * c.scva for c in cps))
    return BaCvaResult(cps, total, k, ds * k)
