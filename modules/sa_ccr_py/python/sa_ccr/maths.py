# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The SA-CCR maths (OSFI CAR Chapter 7, section 7.1.7; Basel CRE52), pure Python, standard library only. Every number of the method is a
parameter of ``Rules`` (saccr-parameters.yaml); the paragraph of each step is beside it.

Per trade (para 124-143):
    SD   = max( (exp(-r S) - exp(-r E)) / r, 10 business days )                 interest rate and credit (para 127); r = 0.05
    d    = notional x SD (IR, credit); the notional otherwise (FX: the foreign leg; equity, commodity: price x units) (para 127-129)
    delta: +1 long, -1 short; an option +-Phi(+-d1), d1 = (ln((P + lambda) / (K + lambda)) + sigma^2 T / 2) / (sigma sqrt T);
           a CDO tranche +-15 / ((1 + 14 A)(1 + 14 D)) (para 133-134)
    MF   = sqrt( min(max(M, 10 bd), 1 year) / 1 year ) unmargined (para 139); 1.5 sqrt(MPOR / 250) margined (para 143)
    D    = delta x d x MF, the trade's effective notional
Per hedging set and asset class (para 136-162):
    IR   per currency, buckets by E (< 1y, 1-5y, > 5y): EN = sqrt(D1^2 + D2^2 + D3^2 + 1.4 D1 D2 + 1.4 D2 D3 + 0.6 D1 D3); AddOn = SF EN
    FX   per currency pair: AddOn = SF |sum D|
    credit, equity: AddOn_k = SF_k sum_k D per reference entity; AddOn = sqrt((sum rho_k AddOn_k)^2 + sum (1 - rho_k^2) AddOn_k^2)
    commodity: per hedging set (energy, metals, agricultural, other) and commodity type: the same with rho = 0.4; sets added
    a basis transaction forms its own hedging set at SF x 0.5, a volatility transaction at SF x 5 (para 137-138, 164)
Per netting set (para 93-119):
    RC   = max(V - C, 0) unmargined (para 105); max(V - C, TH + MTA - NICA, 0) margined (para 113); C = VM held + NICA
    multiplier = min(1, f + (1 - f) exp((V - C) / (2 (1 - f) AddOn))), f = 5% (para 118); PFE = multiplier x AddOn (para 119)
    EAD  = alpha (RC + PFE), alpha = 1.4 (para 93); a margined set's EAD is capped at its unmargined EAD (CRE52.2)

Sums are ``math.fsum`` over rows in a fixed order (the trade id), so a figure does not depend on the order rows arrive in."""
from __future__ import annotations

from math import erfc, exp, fsum, log, sqrt
from typing import NamedTuple

from .params import ParamsError, Rules


class MathsError(ValueError):
    """A refusal in words: a trade or a netting set cannot be computed (it names the trade or the set)."""


class Trade(NamedTuple):
    """One derivative of a netting set, as supplied (the classification is the bank's: SA-CCR's asset class, hedging set and subclass).
    Times are in years from the business date (ACT/365); amounts in the reporting currency."""
    trade_id: str
    netting_set: str
    asset_class: str                 # IR, FX, CREDIT, EQUITY, COMMODITY
    hedging_set: str                 # IR: the currency; FX: the pair; COMMODITY: ENERGY, METALS, AGRICULTURAL, OTHER; credit, equity: blank
    subclass: str = ""               # CREDIT: the rating (single name) or IG/SG (index); COMMODITY: ELECTRICITY, OIL_GAS, METALS, AGRICULTURAL, OTHER
    reference: str = ""              # CREDIT, EQUITY: the entity or index; COMMODITY: the commodity type
    is_index: bool = False
    ttype: str = "LINEAR"            # LINEAR, OPTION, CDO_TRANCHE, BASIS, VOLATILITY
    direction: str = "LONG"          # LONG or SHORT in the primary risk factor (an option: BOUGHT_SOLD instead)
    notional: float = 0.0
    start: float = 0.0               # S (IR and credit)
    end: float = 0.0                 # E (IR and credit; also the IR maturity bucket)
    maturity: float = 0.0            # M
    exercise: float = 0.0            # T (options)
    option_type: str = ""            # CALL or PUT
    bought_sold: str = ""            # BOUGHT or SOLD
    strike: float = 0.0              # K
    price: float = 0.0               # P, the underlying's forward price or rate
    shift: float = 0.0               # lambda (para 134)
    attachment: float = 0.0          # A (CDO tranche)
    detachment: float = 0.0          # D (CDO tranche)
    mtm: float = 0.0


class NettingSet(NamedTuple):
    """A netting set's terms: margined with a variation-margin agreement or not, its collateral (after haircut) and margin terms."""
    netting_set: str
    counterparty: str = ""
    margined: bool = False
    cleared: bool = False
    threshold: float = 0.0           # TH
    mta: float = 0.0                 # MTA
    nica: float = 0.0                # NICA: independent collateral held minus posted unsegregated (para 112)
    vm: float = 0.0                  # variation margin held (+) or posted (-), after haircut
    mpor_days: float = 0.0           # the CSA's MPOR in business days (0: the floor)
    margin_frequency: float = 1.0    # F, business days between margin calls
    disputes: int = 0                # margin disputes in the last two quarters
    illiquid: bool = False           # illiquid collateral or a hard-to-replace derivative


class TradeFigures(NamedTuple):
    trade: Trade
    hedging_key: str                 # the hedging set the trade is aggregated in (basis and volatility sets prefixed)
    sd: float | None
    d: float
    delta: float
    mf: float
    mf_unmargined: float
    eff: float                       # D = delta d MF (the set's MF)
    eff_unmargined: float
    sf: float
    rho: float
    sigma: float | None
    bucket: int | None               # IR maturity bucket
    d1: float | None


class Part(NamedTuple):
    """One addend inside a hedging set: an IR maturity bucket, an FX pair's sum, a credit or equity entity, a commodity type."""
    key: str
    eff: float                       # the sum of D
    addon: float                     # SF x the sum (IR bucket: the bucket's D, its add-on is the set's)
    sf: float
    rho: float


class HedgingSet(NamedTuple):
    asset_class: str
    key: str
    parts: tuple
    effective_notional: float
    addon: float
    systematic: float | None         # credit, equity, commodity: sum rho AddOn_k
    idiosyncratic: float | None      # sum (1 - rho^2) AddOn_k^2


class AssetClass(NamedTuple):
    asset_class: str
    hedging_sets: tuple
    addon: float


class SetResult(NamedTuple):
    netting_set: NettingSet
    trades: tuple                    # TradeFigures, by trade id
    v: float
    c: float
    rc: float
    rc_unmargined: float
    classes: tuple                   # AssetClass, in the order IR, FX, CREDIT, EQUITY, COMMODITY
    addon: float
    multiplier: float
    pfe: float
    ead_margined: float | None       # margined sets only
    ead_unmargined: float
    ead: float
    capped: bool
    mpor: float | None
    classes_unmargined: tuple
    addon_unmargined: float
    multiplier_unmargined: float


ORDER = ("IR", "FX", "CREDIT", "EQUITY", "COMMODITY")


def phi(x: float) -> float:
    """The standard normal distribution function."""
    return 0.5 * erfc(-x / sqrt(2.0))


def supervisory_duration(start: float, end: float, rules: Rules) -> float:
    r = rules.sd_rate
    s = max(start, 0.0)
    return max((exp(-r * s) - exp(-r * end)) / r, rules.min_years)


def maturity_factor_unmargined(m: float, rules: Rules) -> float:
    return sqrt(min(max(m, rules.min_years), 1.0))


def mpor(ns: NettingSet, trades: int, rules: Rules) -> float:
    """MPOR in business days: max(floor, the CSA's) + F - 1 (para 141-142)."""
    floor = rules.mpor_floor(ns.cleared, trades, ns.illiquid, ns.disputes)
    return max(floor, float(ns.mpor_days or 0)) + max(float(ns.margin_frequency or 1), 1.0) - 1.0


def maturity_factor_margined(mpor_days: float, rules: Rules) -> float:
    return rules.margined_mf * sqrt(mpor_days / rules.year_days)


def _where(t: Trade) -> str:
    return f"trade {t.trade_id} of {t.netting_set}"


def delta_of(t: Trade, sigma: float | None, rules: Rules) -> tuple[float, float | None]:
    """The supervisory delta (para 133-134) and, for an option, its d1."""
    if t.ttype == "OPTION":
        if t.option_type not in ("CALL", "PUT") or t.bought_sold not in ("BOUGHT", "SOLD"):
            raise MathsError(f"{_where(t)}: an option names CALL or PUT and BOUGHT or SOLD (para 133) [SACCR-D01]")
        p, k = t.price + t.shift, t.strike + t.shift
        if p <= 0 or k <= 0:
            raise MathsError(f"{_where(t)}: the price and the strike plus the shift lambda must be positive (P + lambda = {p:g}, K + lambda = {k:g}; para 134) [SACCR-D02]")
        if t.exercise <= 0:
            raise MathsError(f"{_where(t)}: an option needs its latest exercise date T in years, above 0 (para 133) [SACCR-D03]")
        d1 = (log(p / k) + 0.5 * sigma * sigma * t.exercise) / (sigma * sqrt(t.exercise))
        bought = t.bought_sold == "BOUGHT"
        if t.option_type == "CALL":
            return (phi(d1) if bought else -phi(d1)), d1
        return (-phi(-d1) if bought else phi(-d1)), d1
    if t.direction not in ("LONG", "SHORT"):
        raise MathsError(f"{_where(t)}: the direction is LONG or SHORT in the primary risk factor (found {t.direction!r}; para 133) [SACCR-D04]")
    sign = 1.0 if t.direction == "LONG" else -1.0
    if t.ttype == "CDO_TRANCHE":
        if not 0 <= t.attachment < t.detachment <= 1:
            raise MathsError(f"{_where(t)}: a CDO tranche needs 0 <= attachment < detachment <= 1 (para 133) [SACCR-D05]")
        num, slope = rules.cdo()
        return sign * num / ((1 + slope * t.attachment) * (1 + slope * t.detachment)), None
    if t.ttype not in ("LINEAR", "BASIS", "VOLATILITY"):
        raise MathsError(f"{_where(t)}: the transaction type is LINEAR, OPTION, CDO_TRANCHE, BASIS or VOLATILITY (found {t.ttype!r}) [SACCR-D06]")
    return sign, None


def hedging_key(t: Trade) -> str:
    if t.asset_class in ("CREDIT", "EQUITY"):
        base = t.asset_class
    else:
        base = t.hedging_set
    if t.ttype == "BASIS":
        return f"BASIS:{t.hedging_set or base}"
    if t.ttype == "VOLATILITY":
        return f"VOLATILITY:{t.hedging_set or base}"
    return base


def trade_figures(t: Trade, mf_margined: float | None, rules: Rules) -> TradeFigures:
    """Every per-trade figure; ``mf_margined`` is the set's maturity factor when it is margined (None: unmargined)."""
    if t.asset_class not in ORDER:
        raise MathsError(f"{_where(t)}: the asset class is IR, FX, CREDIT, EQUITY or COMMODITY (found {t.asset_class!r}) [SACCR-D07]")
    if t.asset_class in ("IR", "FX") and not t.hedging_set:
        raise MathsError(f"{_where(t)}: an {t.asset_class} trade names its hedging set (the currency, or the currency pair; para 136) [SACCR-D08]")
    if t.asset_class == "COMMODITY" and t.hedging_set not in rules.commodity_hedging_sets():
        raise MathsError(f"{_where(t)}: a commodity's hedging set is one of {', '.join(rules.commodity_hedging_sets())} (found {t.hedging_set!r}; para 160) [SACCR-D09]")
    if t.asset_class in ("CREDIT", "EQUITY", "COMMODITY") and not t.reference:
        raise MathsError(f"{_where(t)}: name the reference entity, index or commodity type (para 151, 156, 160) [SACCR-D10]")
    if t.maturity <= 0:
        raise MathsError(f"{_where(t)}: the maturity M is the remaining life in years, above 0 [SACCR-D11]")
    try:
        sf, rho, sigma = rules.sf(t.asset_class, t.subclass, t.is_index), rules.rho(t.asset_class, t.subclass, t.is_index), rules.sigma(t.asset_class, t.subclass, t.is_index)
    except ParamsError as e:
        raise MathsError(f"{_where(t)}: {e} [SACCR-D12]") from None
    sf *= rules.factor_of(t.ttype)
    sd = None
    if t.asset_class in ("IR", "CREDIT"):
        if t.end <= 0 or t.start > t.end:
            raise MathsError(f"{_where(t)}: an interest rate or credit trade needs 0 <= S <= E and E above 0 (para 127) [SACCR-D13]")
        sd = supervisory_duration(t.start, t.end, rules)
        d = abs(t.notional) * sd
    else:
        d = abs(t.notional)
    delta, d1 = delta_of(t, sigma, rules)
    mfu = maturity_factor_unmargined(t.maturity, rules)
    mf = mfu if mf_margined is None else mf_margined
    bucket = rules.ir_bucket(t.end) if t.asset_class == "IR" else None
    return TradeFigures(t, hedging_key(t), sd, d, delta, mf, mfu, delta * d * mf, delta * d * mfu, sf, rho, sigma if t.ttype == "OPTION" else None, bucket, d1)


def _combined(parts: list) -> tuple[float, float, float]:
    """sqrt((sum rho_k AddOn_k)^2 + sum (1 - rho_k^2) AddOn_k^2): (the add-on, the systematic sum, the idiosyncratic sum)."""
    sys_ = fsum(p.rho * p.addon for p in parts)
    idio = fsum((1 - p.rho * p.rho) * p.addon * p.addon for p in parts)
    return sqrt(sys_ * sys_ + idio), sys_, idio


def hedging_set(asset_class: str, key: str, figs: list, unmargined: bool, rules: Rules) -> HedgingSet:
    eff = (lambda f: f.eff_unmargined) if unmargined else (lambda f: f.eff)
    sf = figs[0].sf
    if asset_class == "IR":
        b = {i: fsum(eff(f) for f in figs if f.bucket == i) for i in (1, 2, 3)}
        c12, c23, c13, offset = rules.ir_correlations()
        if offset:
            en2 = b[1] ** 2 + b[2] ** 2 + b[3] ** 2 + c12 * b[1] * b[2] + c23 * b[2] * b[3] + c13 * b[1] * b[3]
            en = sqrt(max(en2, 0.0))
        else:
            en = abs(b[1]) + abs(b[2]) + abs(b[3])
        parts = tuple(Part(f"bucket {i}", b[i], sf * b[i], sf, 0.0) for i in (1, 2, 3) if any(f.bucket == i for f in figs))
        return HedgingSet("IR", key, parts, en, sf * en, None, None)
    if asset_class == "FX":
        s = fsum(eff(f) for f in figs)
        return HedgingSet("FX", key, (Part(key, s, sf * abs(s), sf, 0.0),), abs(s), sf * abs(s), None, None)
    refs: dict = {}
    for f in figs:
        refs.setdefault(f.trade.reference, []).append(f)
    parts = []
    for ref in sorted(refs):
        fs = refs[ref]
        s = fsum(eff(f) for f in fs)
        parts.append(Part(ref, s, fs[0].sf * s, fs[0].sf, fs[0].rho))
    addon, sys_, idio = _combined(parts)
    return HedgingSet(asset_class, key, tuple(parts), fsum(p.eff for p in parts), addon, sys_, idio)


def addons(figs: list, unmargined: bool, rules: Rules) -> tuple:
    out = []
    for ac in ORDER:
        mine = [f for f in figs if f.trade.asset_class == ac]
        if not mine:
            continue
        keys: dict = {}
        for f in mine:
            keys.setdefault(f.hedging_key, []).append(f)
        hs = tuple(hedging_set(ac, k, keys[k], unmargined, rules) for k in sorted(keys))
        out.append(AssetClass(ac, hs, fsum(h.addon for h in hs)))
    return tuple(out)


def multiplier(v_minus_c: float, addon: float, rules: Rules) -> float:
    if addon <= 0:
        return 1.0
    f = rules.floor
    return min(1.0, f + (1 - f) * exp(v_minus_c / (2 * (1 - f) * addon)))


def netting_set_ead(ns: NettingSet, trades: list, rules: Rules) -> SetResult:
    """The EAD of one netting set from its trades (an empty set has EAD alpha x RC)."""
    trades = sorted(trades, key=lambda t: t.trade_id)
    for t in trades:
        if t.netting_set != ns.netting_set:
            raise MathsError(f"{_where(t)} is not of the netting set {ns.netting_set} [SACCR-D14]")
    m = mpor(ns, len(trades), rules) if ns.margined else None
    mf_m = maturity_factor_margined(m, rules) if ns.margined else None
    figs = [trade_figures(t, mf_m, rules) for t in trades]
    v = fsum(t.mtm for t in trades)
    c = ns.vm + ns.nica
    rc_u = max(v - c, 0.0)
    rc = max(v - c, ns.threshold + ns.mta - ns.nica, 0.0) if ns.margined else rc_u
    classes = addons(figs, False, rules)
    addon = fsum(a.addon for a in classes)
    mult = multiplier(v - c, addon, rules)
    pfe = mult * addon
    a = rules.alpha
    if ns.margined:
        classes_u = addons(figs, True, rules)
        addon_u = fsum(x.addon for x in classes_u)
        mult_u = multiplier(v - c, addon_u, rules)
        ead_m = a * (rc + pfe)
        ead_u = a * (rc_u + mult_u * addon_u)
        capped = rules.cap and ead_u < ead_m
        ead = ead_u if capped else ead_m
    else:
        classes_u, addon_u, mult_u = classes, addon, mult
        ead_m, ead_u = None, a * (rc + pfe)
        capped, ead = False, ead_u
    return SetResult(ns, tuple(figs), v, c, rc, rc_u, classes, addon, mult, pfe, ead_m, ead_u, ead, capped, m, classes_u, addon_u, mult_u)


def ead_all(sets: list, trades: list, rules: Rules) -> list:
    """Every netting set's result, in netting-set order; a trade of a set that is not given is refused (a set with no row is unmargined
    with no collateral only when it is named in ``sets``)."""
    by = {}
    for t in trades:
        by.setdefault(t.netting_set, []).append(t)
    known = {s.netting_set for s in sets}
    lost = sorted(set(by) - known)
    if lost:
        raise MathsError(f"trades name netting sets with no terms row: {', '.join(lost[:5])}{' …' if len(lost) > 5 else ''} [SACCR-D15]")
    return [netting_set_ead(s, by.get(s.netting_set, []), rules) for s in sorted(sets, key=lambda s: s.netting_set)]


# ---- the exposure what-if's proxy (Drishti's own; Banking asks it through the engine host) ---------------------------------------------
class ProxyScale(NamedTuple):
    candidate: str
    given_class: str
    asset_class: str
    subclass: str
    sf: float
    sd: float | None
    adjusted_notional: float
    delta: float
    scale: float


def proxy_scale(candidate: str, asset_class_words: str, notional: float, delta: float, life_years: float, rules: Rules) -> ProxyScale:
    """A candidate's SA-CCR scale SF x d x |delta| for the exposure what-if's proxy: its PFE at time t is max(MTM, 0) + z_q x scale x
    sqrt(min(t, M)) (Banking's exposure computes that profile). d is the notional times the supervisory duration from today, without its floor,
    for interest rate (S = 0, E = the candidate's life), else the notional (saccr-parameters.yaml, entry proxy)."""
    ac = rules.proxy_class(asset_class_words)
    sub = rules.proxy_subclass(ac)
    sf = rules.sf(ac, sub, False)
    n = abs(float(notional))
    if rules.proxy_duration(ac):
        r = rules.sd_rate
        sd = (1 - exp(-r * life_years)) / r
        d = n * (1 - exp(-r * life_years)) / r          # the same order of operations as the exposure what-if always took
    else:
        sd, d = None, n
    return ProxyScale(candidate, asset_class_words, ac, sub, sf, sd, d, float(delta), sf * d * abs(float(delta)))
