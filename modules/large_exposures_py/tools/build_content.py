# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The large_exposures_py module's specification and its content generator (tools/modgen.py of this repository). Field tables come from
docs/DATA_GUIDE.md; the rest is below. Run ``python modules/large_exposures_py/tools/build_content.py`` after changing either; hand-written files
(the Python package, the docs, the console page, the engines folder) are not touched; cli/ is modgen's generic group."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
import modgen  # noqa: E402

SRC = "Supplied by the bank's credit, collateral and capital systems (inputs) or computed by the large_exposures_py engine under OSFI Guideline B-2 (large-exposures)"


def kind(label, desc, grain, idp, ex_id, ex_text, strip, form, badge, see, mnemonic, id_field, key, promote, enums=None, ranges=None, links=None,
         due="quarterly, after the quarter's exposures, mitigation and Tier 1 are loaded", name_field=None, examples=None, review=None):
    return {"label": label, "description": desc, "grain": grain, "id_pattern": [idp], "example_id": ex_id, "example_text": ex_text, "strip": strip, "form": form,
            "badge": badge, "see_also": see, "enums": enums or {}, "ranges": ranges or {}, "links": links or {}, "due": due, "name_field": name_field,
            "examples": examples or {}, "review": review or [], "source": SRC, "dated_by": "business_date", "frequency": "quarterly", "retention": 400,
            "mnemonic": mnemonic, "id_field": id_field, "key": key, "promote": promote, "patterns": {id_field: idp},
            "mode": "snapshot"}                   # one row a key a business day (a day replaced whole): the lake reads it as columns, which the engine needs


TYPES = ["ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVE", "TRADING", "STRUCTURE", "CCP_CLEARING"]
CRM = ["NONE", "FINANCIAL_COLLATERAL", "GUARANTEE", "CREDIT_DERIVATIVE", "NETTING"]
EXEMPT = [f"14{c}" for c in "ABCDEFGHIJK"]
CP_COLUMNS = ["NAME", "LEI", "PARENT_ID", "VOTING_SHARE", "CONTROL_INDICATOR", "REVENUE_SHARE", "DEPENDENCE_INDICATOR", "CONNECTION_NOTE", "SIB_STATUS",
              "EXEMPT_CODE", "COUNTRY", "INDUSTRY_SYSTEM", "INDUSTRY_CODE"]
X_COLUMNS = ["COUNTERPARTY_ID", "EXPOSURE_TYPE", "BOOK", "AMOUNT", "CCF_CATEGORY", "NETTING_SET_ID", "EAD_SUPPLIED", "CRM_TYPE", "CRM_AMOUNT",
             "CRM_PROVIDER_ID", "CRM_ELIGIBLE", "CRM_ORIGINAL_YEARS", "CRM_RESIDUAL_YEARS", "RESIDUAL_YEARS", "EXEMPT_CODE"]
OUT_COLUMNS = ["LEVEL", "ENTITY_ID", "ENTITY_TYPE", "ENTITY_NAME", "COUNTERPARTY_ID", "NAME", "LEI", "MEMBERS", "LINK_REASON", "LINK_TEST", "CONNECTION_TYPE",
               "COMMON_RISK_NAME", "SIB_INDICATOR", "ON_BALANCE", "OFF_BALANCE", "SFT", "DERIVATIVES", "TRADING", "STRUCTURES", "CCP_CLEARING", "GROSS",
               "CRM_PROVIDER", "CRM_SFT", "CRM_OTHER", "NET", "EXEMPT_NET", "EXEMPT_PROVIDER", "EXEMPT_TOTAL", "EXEMPT_CODE", "SHARE_OF_TIER1",
               "GROSS_SHARE_OF_TIER1", "EXEMPT_SHARE_OF_TIER1", "LIMIT", "LIMIT_PARA", "LARGE", "LARGE_BEFORE_CRM", "EXEMPT_LARGE", "BREACH", "OVER_AMOUNT",
               "OVER_SHARE", "RANK", "IN_LARGEST", "INVESTIGATE", "NOTE", "TIER1", "INSTITUTION_TYPE", "LARGEST_N", "ENTITIES", "LARGE_COUNT", "BREACHES",
               "INDUSTRY_SYSTEM", "INDUSTRY_CODE"]
K = {
    "le-counterparties": kind(
        "Large exposure counterparties", "Each counterparty with the facts B-2 connects counterparties by: its parent, the voting rights the parent holds, "
        "the share of its receipts from the parent, other control and dependence indicators, its systemic status and any exemption.",
        "One row per counterparty and business date.", "^CP-", "CP-001", "Maple Group Holdings, the top of a group of 12",
        [("Name", "NAME", None), ("Parent", "PARENT_ID", None), ("Voting share", "VOTING_SHARE", "pct0"), ("Receipts share", "REVENUE_SHARE", "pct0"),
         ("SIB", "SIB_STATUS", None), ("Exempt", "EXEMPT_CODE", None)],
        [("COUNTERPARTY_ID", "Counterparty", "id", "Identity"), ("NAME", "Name", "text", "Identity"), ("PARENT_ID", "Parent", "id", "Connection"),
         ("SIB_STATUS", "Systemic status", "enum", "Limits"), ("EXEMPT_CODE", "Exemption", "enum", "Limits")],
        "$.NAME", ["le-exposures", "large-exposures"], "LECP", "COUNTERPARTY_ID", ["COUNTERPARTY_ID"], CP_COLUMNS,
        enums={"SIB_STATUS": ["NONE", "DSIB", "GSIB"], "EXEMPT_CODE": EXEMPT, "CONTROL_INDICATOR": ["66B", "66C", "66D", "66E", "66F"],
               "DEPENDENCE_INDICATOR": ["69B", "69C", "69D", "69E", "69F", "69G"]},
        ranges={"VOTING_SHARE": (0, 1), "REVENUE_SHARE": (0, 1)}, links={"PARENT_ID": "le-counterparties"}, name_field="NAME",
        examples={"COUNTERPARTY_ID": "CP-001", "SIB_STATUS": "NONE"}, review=["supplied: the connections are the bank's facts; the module applies B-2's tests to them"]),
    "le-exposures": kind(
        "Large exposure exposures", "Each exposure to a counterparty as B-2 measures it: its type (on-balance, off-balance, securities financing, "
        "derivative, trading, structure, central counterparty), its amount, CCF category or netting set, and its credit risk mitigation with the provider.",
        "One row per exposure and business date.", "^LEE-", "LEE-20260930-00001", "An exposure to a Maple group counterparty",
        [("Counterparty", "COUNTERPARTY_ID", None), ("Type", "EXPOSURE_TYPE", None), ("Amount", "AMOUNT", "amount0"), ("Mitigation", "CRM_TYPE", None),
         ("Mitigation amount", "CRM_AMOUNT", "amount0"), ("Provider", "CRM_PROVIDER_ID", None)],
        [("EXPOSURE_ID", "Exposure", "id", "Identity"), ("COUNTERPARTY_ID", "Counterparty", "id", "Identity"), ("EXPOSURE_TYPE", "Type", "enum", "Exposure"),
         ("AMOUNT", "Amount", "number", "Amount"), ("CRM_AMOUNT", "Mitigation", "number", "Amount")],
        "$.EXPOSURE_TYPE + ' ' + fmt($.AMOUNT, 'amount0') + ' ' + $.COUNTERPARTY_ID", ["le-counterparties", "large-exposures"], "LEEX", "EXPOSURE_ID",
        ["EXPOSURE_ID"], X_COLUMNS,
        enums={"EXPOSURE_TYPE": TYPES, "BOOK": ["BANKING", "TRADING"], "CRM_TYPE": CRM, "EXEMPT_CODE": EXEMPT,
               "CCF_CATEGORY": ["COMMITMENT_UCC", "COMMITMENT", "TRADE_LC", "NIF_RUF", "TRANSACTION_CONTINGENT", "DIRECT_CREDIT_SUBSTITUTE",
                                "SECURITIES_LENDING", "FORWARD_PURCHASE"]},
        ranges={"AMOUNT": (0, None), "CRM_AMOUNT": (0, None), "EAD_SUPPLIED": (0, None)},
        links={"COUNTERPARTY_ID": "le-counterparties", "CRM_PROVIDER_ID": "le-counterparties"}, name_field="COUNTERPARTY_ID",
        examples={"EXPOSURE_ID": "LEE-20260930-00001", "EXPOSURE_TYPE": "ON_BALANCE", "CRM_TYPE": "NONE"},
        review=["supplied, never valued here: amounts, collateral after haircuts, look-through and offsetting are the bank's"]),
    "le-capital": kind(
        "Tier 1 capital for large exposures", "The reporting bank's Tier 1 capital at each date (CAR Chapter 2) and whether it is a D-SIB or a G-SIB: the "
        "base every large exposure is measured against.", "One row per business date.", "^T1-", "T1-BANK", "Tier 1 capital at the quarter end",
        [("Tier 1", "TIER1", "amount0"), ("Bank", "INSTITUTION_TYPE", None), ("Name", "ENTITY_NAME", None)],
        [("CAPITAL_ID", "Capital", "id", "Identity"), ("TIER1", "Tier 1", "number", "Amount"), ("INSTITUTION_TYPE", "Bank", "enum", "Identity")],
        "fmt($.TIER1, 'amount0') + ' Tier 1'", ["large-exposures"], "LET1", "CAPITAL_ID", ["CAPITAL_ID"], ["TIER1", "INSTITUTION_TYPE", "ENTITY_NAME"],
        enums={"INSTITUTION_TYPE": ["DSIB", "GSIB"]}, ranges={"TIER1": (0, None)}, name_field="CAPITAL_ID", examples={"CAPITAL_ID": "T1-BANK"},
        due="quarterly, from the capital return", review=["supplied: Tier 1 is the bank's capital figure"]),
    "large-exposures": kind(
        "Large exposures", "Each counterparty and group of connected counterparties after credit risk mitigation against Tier 1 under OSFI Guideline B-2: "
        "the OSFI930 columns, the share of Tier 1, the 10 % threshold, the limit, a breach and the amount over, the rank; each member with why it is in its group.",
        "One row per total, entity (a group or a counterparty alone) and member.", "^LEX-", "LEX-20260930-TOTAL", "The large exposures of the quarter end",
        [("Level", "LEVEL", None), ("Entity", "ENTITY_NAME", None), ("After mitigation", "NET", "amount0"), ("% of Tier 1", "SHARE_OF_TIER1", "pct2"),
         ("Limit", "LIMIT", "pct0"), ("Breach", "BREACH", None)],
        [("ROW_ID", "Row id", "id", "Identity"), ("LEVEL", "Level", "enum", "Identity"), ("NET", "After mitigation", "number", "Amount"),
         ("SHARE_OF_TIER1", "% of Tier 1", "number", "Amount"), ("BREACH", "Breach", "enum", "Limits")],
        "$.LEVEL + ' ' + fmt($.SHARE_OF_TIER1, 'pct2') + ' of Tier 1'", ["le-counterparties", "le-exposures", "le-capital"], "LEX", "ROW_ID", ["ROW_ID"],
        OUT_COLUMNS, enums={"LEVEL": ["TOTAL", "ENTITY", "MEMBER"], "ENTITY_TYPE": ["GROUP", "COUNTERPARTY"],
                            "LINK_REASON": ["PARENT", "CONTROL", "DEPENDENCE", "BOTH"]},
        links={"COUNTERPARTY_ID": "le-counterparties"}, name_field="ENTITY_NAME", examples={"ROW_ID": "LEX-20260930-TOTAL", "LEVEL": "TOTAL"},
        review=["the parameters are OSFI Guideline B-2 (le-parameters.yaml); look-through, trading book offsetting and haircuts are the bank's"]),
}

S = {
    "id": "large_exposures_py", "domain": "large_exposures_py", "version": "0.1.3", "kernel": ">=1.2 <2.0", "code": "LEXP", "category": "Risk",
    "pack_fields": ["PARENT_ID", "COUNTERPARTY_ID", "CRM_PROVIDER_ID"],   # names other domains use too: this pack's own links
    "title": "Large exposures", "menu": "large_exposures_py", "icon": "shield",
    "about": "Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation against Tier 1, the 10 % threshold, the 25 % limit (tighter between systemically important banks), exemptions, the largest 20 and an OSFI930-shaped export",
    "home_about": "The bank's exposure to each counterparty and group against Tier 1 at the quarter end: large exposures, breaches, exemptions and the largest 20",
    "lens_title": "Drishti Large exposures", "lens_about": "Concentration under OSFI Guideline B-2: each group's exposure after mitigation against Tier 1, with each step, its parameter and its paragraph",
    "placeholder": "LEX <id>, LECP <id>, LEEX <id>, LET1 <id>  then <GO>", "stale_days": 100,
    "requires": {}, "optional": {"sa_ccr_py": ">=0.1 <1"}, "optional_kinds": {"sa_ccr_py": ["saccr-ead"]},
    "refresh_scripts": ["generate_data.py"],
    "sources": [("Bank credit, collateral and capital systems", "Supplied by the site; the module never values or files", False, "the three input kinds"),
                ("Synthetic sample (tools/generate_data.py, seed 13)", "Proprietary (part of Drishti); invented names and numbers", False, "every committed test file"),
                ("OSFI Guideline B-2, Large Exposure Limits", "Public regulatory guideline; its values are cited by paragraph in python/large_exposures/le-parameters.yaml", False, "the thresholds, limits, tests and exemptions"),
                ("OSFI930 Large Exposures Return instructions", "Public reporting instructions; the export follows their two worksheets and columns", False, "the OSFI930-shaped export")],
    "licences": "The committed test data is synthetic. The parameters are those of OSFI Guideline B-2, Large Exposure Limits, each cited by paragraph.",
    "presets": [{"id": "large-exposures-by-entity", "title": "Large exposures by group and counterparty", "word": "LEXB", "source": "bi.large_exposures",
                 "detail": "the exposure after mitigation and its share of Tier 1 of every group and counterparty", "rows": ["ENTITY_NAME", "NAME"], "values": ["NET"]}],
    "knowledge": [
        ("How a large exposure is measured", [
            "Under OSFI Guideline B-2, Large Exposure Limits; every value is in `python/large_exposures/le-parameters.yaml` with its paragraph.",
            "",
            "1. Counterparties are grouped when one controls the other (more than 50 % of the voting rights, or another control indicator, B-2 ¶66) or "
            "depends on it economically (50 % or more of its receipts, or another dependence indicator, ¶69); never through an exempt sovereign (¶71).",
            "2. Each exposure is measured (¶17): on-balance at its value net of specific allowances; off-balance × its CCF (at least 10 %); derivatives "
            "at their SA-CCR EAD; securities financing before collateral; trading, structures and central counterparties as supplied.",
            "3. Eligible collateral, guarantees, credit derivatives and netting lower the exposure (¶18-24); a guarantor's or collateral issuer's "
            "exposure grows by the same amount (¶25). Protection shorter than the exposure counts only as ¶22 allows.",
            "4. Exempt exposures (¶14: the Government of Canada, provinces, 0 % sovereigns, intraday interbank, qualifying CCP clearing ...) are kept "
            "and labelled, outside the limit.",
            "5. The exposure after mitigation of each counterparty or group / Tier 1: at or above 10 % is a large exposure (¶3); above the limit is a "
            "breach (¶5): 25 %, or 20 % (15 % between G-SIBs) when the group includes a systemically important bank (¶7).",
            "6. Reported (¶4): every large exposure, before and after mitigation, exempt ones that meet the definition, and the 20 largest.",
        ]),
        ("Where the figures are", [
            "- `LEX` (kind `large-exposures`): the total, each group or counterparty alone (ENTITY) and each member with why it is in its group.",
            "- The page `LEXP`: Overview (largest 20, at or above 10 %, the OSFI930 file), a group step by step, the Playground, the files.",
            "- `python -m large_exposures osfi930 --xlsx <file>` writes the two OSFI930 worksheets for the bank's review; nothing is filed.",
            "- Derivatives: the SA-CCR module's EAD by netting set when it is installed; otherwise the EAD the bank supplies, and the step says which.",
        ]),
    ],
    "glossary": [("Large exposure", "An exposure to one counterparty or group of connected counterparties at or above 10 % of Tier 1 capital, after credit risk mitigation (OSFI B-2 ¶3).", ["large exposures"], "LEX"),
                 ("Large exposure limit", "The most a bank may have to one counterparty or group: 25 % of Tier 1; 20 % for a D-SIB's exposure to another D-SIB or a G-SIB, 15 % between G-SIBs (OSFI B-2 ¶7).", ["LE limit"], "LEX"),
                 ("Group of connected counterparties", "Counterparties joined by control (more than 50 % of the voting rights, or another control indicator) or by economic interdependence, whose exposures count as one (OSFI B-2 ¶63-74).", ["connected counterparties", "common risk"], "LEX"),
                 ("Economic interdependence", "One counterparty's failure would likely bring down the other: 50 % or more of its receipts from it, a large guarantee, a shared funding or repayment source (OSFI B-2 ¶69).", ["economic dependence"], "LECP"),
                 ("Credit risk mitigation", "Eligible collateral, guarantees, credit derivatives and netting that lower an exposure; the provider takes on the same exposure (substitution, OSFI B-2 ¶18-25).", ["CRM"], "LEEX"),
                 ("Exempt exposure", "An exposure B-2 ¶14 keeps outside the limit (the Government of Canada, provinces, 0 % risk-weight sovereigns, intraday interbank, clearing with a qualifying CCP); still reported.", ["exemption"], "LEX"),
                 ("Tier 1 capital", "Common Equity Tier 1 plus Additional Tier 1 capital under CAR Chapter 2: the base of every large exposure share.", ["T1"], "LET1"),
                 ("OSFI930", "The Large Exposures Return D-SIBs file each quarter: connected counterparties and individual counterparties, before and after mitigation, in thousands.", ["Large Exposures Return"], "LEXP"),
                 ("Credit conversion factor", "The share of an off-balance sheet amount that counts as exposure: 10 % to 100 % by category, at least 10 % for large exposures.", ["CCF"], "LEEX")],
    "kinds": K,
    "pages": [{"id": "concentration", "path": "/concentration", "page": "large_exposures_py_le.html", "word": "LEXP", "title": "Large exposures", "icon": "shield",
               "desc": "Large exposures at the quarter end: the largest 20 and those at or above 10 % of Tier 1 with the 10 % and 25 % lines; one group "
                       "step by step from gross exposure to mitigation, with why each member is in it; a playground of exposures, mitigation and Tier 1 "
                       "recomputed on the server; the OSFI930-shaped file."}],
    "api": {"prefix": "engines", "proxy": ["POST /large-exposures/output", "GET /large-exposures/outputs/{output}"]},
    "acceptance": [{"name": "Large exposures Playground demo book", "get": "/m/large_exposures_py/api/large-exposures/outputs/le-playground?book-from=demo",
                    "expect": [{"field": "tables.0.rows.0.22", "label": "Alder group % of Tier 1", "equals": 0.2703333333333333}]}],
    "bi": {"tables": [
        {"name": "large_exposures", "title": "Large exposures", "description": "Each group and counterparty against Tier 1 under OSFI B-2, with its members.", "kind": "large-exposures",
         "columns": [("ROW_ID", "string", None), ("ENTITY_ID", "string", None), ("COUNTERPARTY_ID", "string", None),
                     ("LEVEL", "string", None), ("ENTITY_NAME", "string", None), ("NAME", "string", None), ("LINK_REASON", "string", None),
                     ("GROSS", "decimal", "amount0"), ("NET", "decimal", "amount0"), ("EXEMPT_TOTAL", "decimal", "amount0"),
                     ("SHARE_OF_TIER1", "decimal", "pct2"), ("LIMIT", "decimal", "pct0"), ("BREACH", "boolean", None)]}],
        "models": [
            {"name": "large-exposures", "title": "Large exposures", "description": "Exposure after mitigation and its share of Tier 1 by group and counterparty.",
             "tables": [("e", "large_exposures", "fact")],
             "measures": [("After mitigation", "sum(e.NET)", "amount0", "The exposure after mitigation (sum the ENTITY rows, or the MEMBER rows of one group)."),
                          ("Gross", "sum(e.GROSS)", "amount0", "The exposure before mitigation."),
                          ("Exempt", "sum(e.EXEMPT_TOTAL)", "amount0", "Exempt exposures, outside the limit."),
                          ("Share of Tier 1", "max(e.SHARE_OF_TIER1)", "pct2", "The exposure after mitigation over Tier 1.")]}]},
}

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    ENGINES_NOTE = ("                                             # no Java: the engine is a class of python/large_exposures; its descriptor is "
                    "engines/descriptors/large-exposures.engine.yaml, its settings engines/large-exposures.yaml")
    mf = MODULE / "module.yaml"
    text = mf.read_text(encoding="utf-8")
    if "\npython:" not in text:
        text = text.replace("\ncli:", '\npython:\n  version: "3.11"\n  path: [python]\ncli:', 1)
    if "\nengines:" not in text:
        text = text.replace("\ncli:", f'\nengines:{ENGINES_NOTE}\n  python:\n    - {{id: large-exposures, entry: "large_exposures.engines:LargeExposures"}}\ncli:', 1)
    mf.write_text(text, encoding="utf-8")
    modgen.modlib.write_poms(S["id"], S["version"], base=MODULE)
    import functions_doc
    functions_doc.sync(S["id"], modgen.catalogue(S, MODULE))
    functions_doc.run([S["id"]], check=False)
    print("large_exposures_py: content written")
