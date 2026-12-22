# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The maths against hand-worked cases. Each case names its source: "hand" is worked here from the paragraphs of OSFI Guideline B-2 cited in
le-parameters.yaml; "ours" is a choice of this module the guideline leaves open. Groups (control, dependence, the ¶71 rule), measurement (CCF and its
floor, SA-CCR or supplied EAD), mitigation (substitution, eligibility, maturity mismatch), exemptions, the 10 % threshold, the limits between
systemically important banks and the largest-N list."""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from large_exposures import maths, playground  # noqa: E402
from large_exposures.params import Rules  # noqa: E402
from large_exposures.records import capital_of, counterparty_of, exposure_of  # noqa: E402

RULES = Rules.load()
M = 1_000_000.0


def book(cps, xs, tier1=1000 * M, inst="DSIB", saccr=None, largest=None, rules=RULES):
    cap = capital_of({"CAPITAL_ID": "T1-X", "TIER1": tier1, "INSTITUTION_TYPE": inst})
    c = {r["COUNTERPARTY_ID"]: counterparty_of(r) for r in cps}
    return maths.run(cap, c, [exposure_of({"EXPOSURE_ID": f"E{i}", **x}) for i, x in enumerate(xs, 1)], rules, saccr, largest)


def cp(i, **v):
    return {"COUNTERPARTY_ID": i, "NAME": i, **v}


def on(i, amount, **v):
    return {"COUNTERPARTY_ID": i, "EXPOSURE_TYPE": "ON_BALANCE", "AMOUNT": amount, **v}


def test_the_demo_group_by_hand():
    """hand, B-2 ¶16-25, ¶66, ¶69, ¶7.2.2: Alder Holdings (A) controls Alder Rail (B, 80 % of votes) and Birch Supplies (C) depends on A (60 % of
    receipts). Gross = 150 + 100 x 40 % + 80 + 30 + 12 + 40 = 352. Mitigation = guarantee 50 + SFT collateral 25 + collateral 20 x (1.25 - 0.25) /
    (3.25 - 0.25) = 6.667, total 81.667. After = 270.333 = 27.03 % of 1,000: over 25 % by 20.333."""
    run = playground.compute(*playground.read_book(*playground.demo_book()), RULES)
    g = run.entity("GRP-CP-A")
    assert g.members == ["CP-A", "CP-B", "CP-C"] and g.kind == "GROUP"
    assert g.figures.gross == pytest.approx(352 * M) and g.figures.CRM_SFT == pytest.approx(25 * M)
    assert g.figures.CRM_OTHER == pytest.approx(50 * M + 20 * M / 3)
    assert g.figures.net == pytest.approx(270.333_333 * M, rel=1e-8) and g.share == pytest.approx(0.270_333_333, rel=1e-8)
    assert (g.limit, g.limit_para, g.breach, g.over) == (0.25, "B-2 ¶7.2.2", True, pytest.approx(20.333_333 * M, rel=1e-7))
    assert g.rank == 1 and g.in_largest
    reasons = {k: v.reason for k, v in run.links.items() if v.group == "GRP-CP-A"}
    assert reasons == {"CP-A": "PARENT", "CP-B": "CONTROL", "CP-C": "DEPENDENCE"}


def test_the_guarantor_takes_the_exposure_and_its_tighter_limit():
    """hand, B-2 ¶25, ¶7.2.1: Gamma Bank AG, a G-SIB, guarantees 50 of Alder Rail's loan: 120 + 50 = 170 = 17 % of Tier 1, against 20 % (a D-SIB's
    exposure to a G-SIB): under it."""
    run = playground.compute(*playground.read_book(*playground.demo_book()), RULES)
    g = run.entity("CP-G")
    assert g.figures.CRM_PROVIDER == pytest.approx(50 * M) and g.figures.net == pytest.approx(170 * M)
    assert (g.limit, g.limit_para, g.breach, g.sib) == (0.20, "B-2 ¶7.2.1", False, 2)


def test_an_exempt_province_is_labelled_not_hidden():
    """hand, B-2 ¶14(f), ¶4(c): the Province of Ontario's 180 is exempt: outside the limit, reported as an exempt large exposure (18 %)."""
    run = playground.compute(*playground.read_book(*playground.demo_book()), RULES)
    p = run.entity("CP-P")
    assert p.figures.net == 0 and p.figures.exempt_total == pytest.approx(180 * M) and p.exempt_share == pytest.approx(0.18)
    assert p.exempt_large and not p.large and not p.breach and p.exempt_code == "14F" and p.rank is None
    assert run.large_count == 3 and run.breaches == 1


@pytest.mark.parametrize("inst, sib, limit, para", [
    ("GSIB", "GSIB", 0.15, "B-2 ¶7.1.1"), ("GSIB", "DSIB", 0.20, "B-2 ¶7.1.2"), ("GSIB", "NONE", 0.25, "B-2 ¶7.1.3"),
    ("DSIB", "GSIB", 0.20, "B-2 ¶7.2.1"), ("DSIB", "DSIB", 0.20, "B-2 ¶7.2.1"), ("DSIB", "NONE", 0.25, "B-2 ¶7.2.2")])
def test_the_tighter_limit_between_systemically_important_banks(inst, sib, limit, para):
    """hand, B-2 ¶7: the limit by the reporting bank's kind and the counterparty's."""
    run = book([cp("CP-1", SIB_STATUS=sib)], [on("CP-1", 160 * M)], inst=inst)
    e = run.entity("CP-1")
    assert (e.limit, e.limit_para) == (limit, para)
    assert e.breach == (0.16 > limit)


def test_a_group_takes_the_limit_of_its_most_systemic_member():
    """hand, B-2 ¶7 read with ¶63: a group holding a G-SIB is an exposure to that G-SIB's group."""
    run = book([cp("CP-1"), cp("CP-2", PARENT_ID="CP-1", VOTING_SHARE=0.9, SIB_STATUS="GSIB")], [on("CP-1", 100 * M), on("CP-2", 100 * M)])
    g = run.entity("GRP-CP-1")
    assert (g.limit, g.sib, g.breach) == (0.20, 2, False) and g.share == pytest.approx(0.20)


def test_the_threshold_is_at_or_above_and_the_limit_strictly_above():
    """hand, B-2 ¶3 (equal to or above 10 %) and ¶5 (shall not exceed 25 %): exactly 10 % is large, exactly 25 % is not a breach."""
    run = book([cp("CP-1"), cp("CP-2"), cp("CP-3")], [on("CP-1", 100 * M), on("CP-2", 250 * M), on("CP-3", 99.99 * M)])
    assert run.entity("CP-1").large and not run.entity("CP-3").large
    assert run.entity("CP-2").large and not run.entity("CP-2").breach and run.entity("CP-2").over == 0


@pytest.mark.parametrize("link, grouped, reason", [
    ({"VOTING_SHARE": 0.51}, True, "CONTROL"), ({"VOTING_SHARE": 0.50}, False, None), ({"REVENUE_SHARE": 0.50}, True, "DEPENDENCE"),
    ({"REVENUE_SHARE": 0.49}, False, None), ({"CONTROL_INDICATOR": "66E"}, True, "CONTROL"), ({"DEPENDENCE_INDICATOR": "69C"}, True, "DEPENDENCE"),
    ({"VOTING_SHARE": 0.6, "REVENUE_SHARE": 0.7}, True, "BOTH"), ({}, False, None)])
def test_the_control_and_dependence_tests(link, grouped, reason):
    """hand, B-2 ¶66(a) (more than 50 % of the voting rights), ¶69(a) (50 % or more of gross receipts), ¶66(b)-(f), ¶69(b)-(g)."""
    run = book([cp("CP-1"), cp("CP-2", PARENT_ID="CP-1", **link)], [on("CP-1", 10 * M), on("CP-2", 10 * M)])
    if grouped:
        assert run.entity("GRP-CP-1").members == ["CP-1", "CP-2"] and run.links["CP-2"].reason == reason
    else:
        assert run.entity("GRP-CP-1") is None and run.entity("CP-2").kind == "COUNTERPARTY"


def test_groups_chain_through_parents():
    """hand, B-2 ¶63: A controls B, B controls C: one group of three, its top A."""
    run = book([cp("CP-A"), cp("CP-B", PARENT_ID="CP-A", VOTING_SHARE=0.6), cp("CP-C", PARENT_ID="CP-B", VOTING_SHARE=0.6)],
               [on("CP-C", 10 * M)])
    assert run.entity("GRP-CP-A").members == ["CP-A", "CP-B", "CP-C"]


def test_no_group_through_an_exempt_sovereign():
    """hand, B-2 ¶71: entities connected only through a sovereign exempt under ¶14 are not grouped (a province's two Crown corporations)."""
    run = book([cp("CP-P", EXEMPT_CODE="14F"), cp("CP-1", PARENT_ID="CP-P", VOTING_SHARE=1.0), cp("CP-2", PARENT_ID="CP-P", VOTING_SHARE=1.0)],
               [on("CP-1", 120 * M), on("CP-2", 120 * M), on("CP-P", 10 * M)])
    assert run.entity("CP-1").kind == "COUNTERPARTY" and run.entity("CP-2").kind == "COUNTERPARTY"
    assert not run.entity("CP-1").breach and run.entity("CP-P").figures.exempt_total == pytest.approx(10 * M)


def test_off_balance_takes_its_ccf_and_at_least_ten_percent():
    """hand, B-2 ¶17.2 and CAR §3.3: a commitment 100 x 40 % = 40; with the floor what-if at 50 %, 100 x 50 % = 50."""
    x = [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "OFF_BALANCE", "AMOUNT": 100 * M, "CCF_CATEGORY": "COMMITMENT"}]
    assert book([cp("CP-1")], x).entity("CP-1").figures.gross == pytest.approx(40 * M)
    table = copy.deepcopy(RULES.table)
    next(e for e in table["parameters"] if e["id"] == "ccf_floor")["value"] = 0.5
    assert book([cp("CP-1")], x, rules=Rules(table)).entity("CP-1").figures.gross == pytest.approx(50 * M)


def test_a_derivative_takes_the_sa_ccr_ead_else_the_supplied_one():
    """ours: the SA-CCR engine's EAD of the netting set when it has one (B-2 ¶17.3), else the EAD the bank supplies, and the step says which."""
    x = [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "DERIVATIVE", "NETTING_SET_ID": "NS-1", "EAD_SUPPLIED": 30 * M}]
    run = book([cp("CP-1")], x, saccr={"NS-1": (42 * M, "2026-12-18")})
    assert run.entity("CP-1").figures.DERIVATIVES == pytest.approx(42 * M) and run.measured[0].source.startswith("sa-ccr")
    run = book([cp("CP-1")], x, saccr={})
    assert run.entity("CP-1").figures.DERIVATIVES == pytest.approx(30 * M) and "no SA-CCR figure for netting set NS-1" in run.measured[0].source
    assert "not installed" in book([cp("CP-1")], x).measured[0].source


def test_mitigation_is_capped_ineligible_ignored_and_short_protection_cut():
    """hand, B-2 ¶24 (at most the exposure), ¶20 (ineligible: not recognised), ¶22 (residual under 3 months, or original under 1 year: none)."""
    cps = [cp("CP-1"), cp("CP-G")]
    over = book(cps, [on("CP-1", 10 * M, CRM_TYPE="GUARANTEE", CRM_AMOUNT=15 * M, CRM_PROVIDER_ID="CP-G")])
    assert over.entity("CP-1").figures.net == 0 and over.entity("CP-G").figures.CRM_PROVIDER == pytest.approx(10 * M)
    bad = book(cps, [on("CP-1", 10 * M, CRM_TYPE="FINANCIAL_COLLATERAL", CRM_AMOUNT=5 * M, CRM_ELIGIBLE=False)])
    assert bad.entity("CP-1").figures.net == pytest.approx(10 * M)
    short = book(cps, [on("CP-1", 10 * M, RESIDUAL_YEARS=3, CRM_TYPE="GUARANTEE", CRM_AMOUNT=5 * M, CRM_PROVIDER_ID="CP-G",
                          CRM_ORIGINAL_YEARS=0.9, CRM_RESIDUAL_YEARS=0.9)])
    assert short.entity("CP-1").figures.net == pytest.approx(10 * M) and short.entity("CP-G") is None


def test_netting_lowers_the_exposure_without_a_provider():
    """hand, B-2 ¶23: on-balance netting of 4 against 10: 6, and nobody takes it on."""
    run = book([cp("CP-1")], [on("CP-1", 10 * M, CRM_TYPE="NETTING", CRM_AMOUNT=4 * M)])
    assert run.entity("CP-1").figures.net == pytest.approx(6 * M) and len(run.entities) == 1


def test_an_exposure_exemption_and_an_exempt_provider():
    """hand, B-2 ¶14(k), ¶25: clearing with a qualifying CCP is exempt; a guarantee by the Government of Canada moves the exposure to an exempt
    provider (EXEMPT_PROVIDER), not to a limit."""
    run = book([cp("CP-1"), cp("CP-C", EXEMPT_CODE="14B")],
               [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "CCP_CLEARING", "AMOUNT": 50 * M, "EXEMPT_CODE": "14K"},
                on("CP-1", 100 * M, CRM_TYPE="GUARANTEE", CRM_AMOUNT=60 * M, CRM_PROVIDER_ID="CP-C")])
    e, c = run.entity("CP-1"), run.entity("CP-C")
    assert e.figures.net == pytest.approx(40 * M) and e.figures.EXEMPT_NET == pytest.approx(50 * M) and "14K" in e.exempt_code
    assert c.figures.net == 0 and c.figures.EXEMPT_PROVIDER == pytest.approx(60 * M)


def test_large_before_mitigation_only_is_reported():
    """hand, B-2 ¶4(b): 120 gross with 30 of collateral is 9 % after but 12 % before: listed among the reported."""
    run = book([cp("CP-1")], [on("CP-1", 120 * M, CRM_TYPE="FINANCIAL_COLLATERAL", CRM_AMOUNT=30 * M)])
    e = run.entity("CP-1")
    assert e.large_before_crm and not e.large


@pytest.mark.parametrize("n", [1, 3, 20, 100])
def test_the_largest_n_is_a_setting(n):
    """ours (B-2 ¶4(d) asks for 20): the list's length is a parameter; ranks are by the exposure subject to the limits, largest first."""
    run = book([cp(f"CP-{i:03d}") for i in range(1, 31)], [on(f"CP-{i:03d}", i * M) for i in range(1, 31)], largest=n)
    chosen = [e.entity_id for e in run.entities if e.in_largest]
    assert chosen == [f"CP-{i:03d}" for i in range(30, 30 - min(n, 30), -1)]
    assert [e.rank for e in run.entities][:3] == [1, 2, 3]


def test_a_counterparty_alone_above_five_percent_is_to_be_investigated():
    """hand, B-2 ¶68: interdependence to be investigated above 5 % of Tier 1, for a counterparty that is not in a group."""
    run = book([cp("CP-1"), cp("CP-2")], [on("CP-1", 60 * M), on("CP-2", 40 * M)])
    assert run.entity("CP-1").investigate and not run.entity("CP-2").investigate


@pytest.mark.parametrize("cps, xs, code", [
    ([cp("CP-1")], [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "LOAN", "AMOUNT": 1}], "LEX-D01"),
    ([cp("CP-1")], [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "OFF_BALANCE", "AMOUNT": 1}], "LEX-D02"),
    ([cp("CP-1")], [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "DERIVATIVE", "NETTING_SET_ID": "NS-1"}], "LEX-D03"),
    ([cp("CP-1")], [{"COUNTERPARTY_ID": "CP-1", "EXPOSURE_TYPE": "DERIVATIVE", "NETTING_SET_ID": "NS-1", "EAD_SUPPLIED": 1}] * 2, "LEX-D04"),
    ([cp("CP-1")], [on("CP-9", 1)], "LEX-D05"),
    ([cp("CP-1")], [on("CP-1", 1, CRM_TYPE="GUARANTEE", CRM_AMOUNT=1, CRM_PROVIDER_ID="CP-9")], "LEX-D06"),
    ([cp("CP-1")], [on("CP-1", 1, CRM_TYPE="PLEDGE", CRM_AMOUNT=1)], "LEX-D07"),
    ([cp("CP-1")], [on("CP-1", -1)], "LEX-D08"),
    ([cp("CP-1", EXEMPT_CODE="14Z")], [on("CP-1", 1)], "LEX-D09"),
    ([cp("CP-1", SIB_STATUS="BIG")], [on("CP-1", 1)], "LEX-D10"),
    ([cp("CP-1"), cp("CP-2", PARENT_ID="CP-1", VOTING_SHARE=1.5)], [on("CP-1", 1)], "LEX-D11"),
    ([cp("CP-1", PARENT_ID="CP-1", VOTING_SHARE=1)], [on("CP-1", 1)], "LEX-D12"),
    ([cp("CP-1"), cp("CP-2", PARENT_ID="CP-1", CONTROL_INDICATOR="66Z")], [on("CP-1", 1)], "LEX-D13")])
def test_a_bad_book_is_refused_in_words_with_its_code(cps, xs, code):
    with pytest.raises((maths.MathsError, ValueError), match=code):
        book(cps, xs)


def test_tier1_and_the_list_length_are_checked():
    with pytest.raises(maths.MathsError, match="LEX-D16"):
        book([cp("CP-1")], [on("CP-1", 1)], tier1=0)
    with pytest.raises(ValueError, match="LEX-D17"):
        book([cp("CP-1")], [on("CP-1", 1)], inst="BANK")
    with pytest.raises(maths.MathsError, match="LEX-D21"):
        book([cp("CP-1")], [on("CP-1", 1)], largest=501)
