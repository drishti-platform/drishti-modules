# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The parameter file (python/large_exposures/le-parameters.yaml): every value cites its paragraph of OSFI Guideline B-2 (or CAR, or the OSFI930
instructions) or is marked ours; the values are the guideline's; a what-if changes only what it may, inside its limits; a damaged file is refused."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from large_exposures.params import ParamsError, Rules  # noqa: E402

RULES = Rules.load()
PARAMETERS = MODULE / "python" / "large_exposures" / "le-parameters.yaml"


def test_every_entry_cites_its_paragraph_or_is_marked_ours():
    for e in yaml.safe_load(PARAMETERS.read_text(encoding="utf-8"))["parameters"]:
        assert str(e.get("b2", "")).startswith(("B-2 ¶", "OSFI930")) or str(e.get("car", "")).startswith("CAR ") or e.get("ours") is True, e["id"]


def test_the_values_are_the_guidelines():
    """B-2 ¶3 (10 %), ¶5-7 (25 %; 20 % and 15 % between systemically important banks), ¶4(d) (20 largest), ¶17.2 (10 % CCF floor), ¶66(a)
    (more than 50 % of votes), ¶68 (5 % investigation), ¶69(a) (50 % of receipts)."""
    assert (RULES.threshold, RULES.limit, RULES.largest, RULES.ccf_floor) == (0.10, 0.25, 20, 0.10)
    assert (RULES.control_share, RULES.dependence_share, RULES.investigate) == (0.50, 0.50, 0.05)
    assert RULES.limit_for("GSIB", 2) == (0.15, "B-2 ¶7.1.1") and RULES.limit_for("DSIB", 1) == (0.20, "B-2 ¶7.2.1")
    assert RULES.ccf("COMMITMENT") == 0.40 and RULES.ccf("DIRECT_CREDIT_SUBSTITUTE") == 1.0
    assert RULES.exemption_codes() == [f"14{c}" for c in "ABCDEFGHIJK"]
    assert RULES.sib_indicator("GSIB") == 2 and RULES.sib_indicator("DSIB") == 1 and RULES.sib_indicator("NONE") == 0


def test_a_what_if_changes_only_what_it_may_inside_its_limits():
    r = RULES.with_values({"limit_general": 0.3, "reporting_threshold": 0.08})
    assert (r.limit, r.threshold, RULES.limit) == (0.3, 0.08, 0.25) and r.changed == {"limit_general": 0.25, "reporting_threshold": 0.10}
    with pytest.raises(ParamsError, match="cannot be changed"):
        RULES.with_values({"largest_n": 50})
    with pytest.raises(ParamsError, match="between"):
        RULES.with_values({"limit_general": 0})
    with pytest.raises(ParamsError, match="a number"):
        RULES.with_values({"limit_general": "high"})


@pytest.mark.parametrize("damage, words", [
    (lambda t: t["parameters"].pop(0), "lacks reporting_threshold"),
    (lambda t: t["parameters"].append({"id": "surprise", "value": 1, "ours": True}), "unknown entry"),
    (lambda t: t["parameters"][0].pop("b2"), "cites neither"),
    (lambda t: next(e for e in t["parameters"] if e["id"] == "sib_limits").pop("GSIB"), "sib_limits")])
def test_a_damaged_file_is_refused_in_words(damage, words, tmp_path):
    t = yaml.safe_load(PARAMETERS.read_text(encoding="utf-8"))
    damage(t)
    with pytest.raises(ParamsError, match=words):
        Rules(t)


@pytest.mark.parametrize("call, code", [(lambda: RULES.limit_for("BANK", 0), "LEX-D17"), (lambda: RULES.ccf("LOAN"), "LEX-D02"),
                                        (lambda: RULES.exemption("14Z"), "LEX-D09"), (lambda: RULES.sib_indicator("BIG"), "LEX-D10")])
def test_an_unknown_code_is_refused_with_its_code(call, code):
    with pytest.raises(ParamsError, match=code):
        call()
