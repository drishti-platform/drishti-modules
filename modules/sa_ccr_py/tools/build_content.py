# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The sa_ccr_py module's specification and its content generator (tools/modgen.py of this repository). Field tables come from docs/DATA_GUIDE.md;
the rest is below. Run ``python modules/sa_ccr_py/tools/build_content.py`` after changing either; hand-written files (the Python package, the docs,
the console page, the engines folder) are not touched; cli/ is modgen's generic group."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
import modgen  # noqa: E402

SRC = "Supplied by the bank's trade and collateral systems (inputs) or computed by the sa_ccr_py engine under OSFI CAR Chapter 7 (EAD)"


def kind(label, desc, grain, idp, ex_id, ex_text, strip, form, badge, see, mnemonic, id_field, key, promote, enums=None, ranges=None, links=None,
         due="daily, after the trades and margin terms of the business day are loaded", name_field=None, examples=None, review=None):
    return {"label": label, "description": desc, "grain": grain, "id_pattern": [idp], "example_id": ex_id, "example_text": ex_text, "strip": strip, "form": form,
            "badge": badge, "see_also": see, "enums": enums or {}, "ranges": ranges or {}, "links": links or {}, "due": due, "name_field": name_field,
            "examples": examples or {}, "review": review or [], "source": SRC, "dated_by": "business_date", "frequency": "daily", "retention": 400,
            "mnemonic": mnemonic, "id_field": id_field, "key": key, "promote": promote, "patterns": {id_field: idp},
            "mode": "snapshot"}                   # one row a key a business day (a day replaced whole): the lake reads it as columns, which the engine needs


CLASSES = ["IR", "FX", "CREDIT", "EQUITY", "COMMODITY"]
TRADE_COLUMNS = ["NETTING_SET_ID", "COUNTERPARTY_ID", "ASSET_CLASS", "HEDGING_SET", "SUBCLASS", "REFERENCE", "IS_INDEX", "TRANSACTION_TYPE", "DIRECTION",
                 "NOTIONAL", "START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS", "OPTION_TYPE", "BOUGHT_SOLD", "STRIKE", "UNDERLYING_PRICE",
                 "SHIFT", "ATTACHMENT", "DETACHMENT", "MTM"]
SET_COLUMNS = ["COUNTERPARTY_ID", "MARGINED", "CLEARED", "THRESHOLD", "MTA", "NICA", "VM_HELD", "MPOR_DAYS", "MARGIN_FREQUENCY_DAYS", "DISPUTES",
               "ILLIQUID_COLLATERAL"]
K = {
    "saccr-netting-sets": kind(
        "SA-CCR netting sets", "The margin terms of each netting set as SA-CCR reads them: margined or not, threshold, MTA, NICA, variation margin held, MPOR and margin frequency.",
        "One row per netting set and business date.", "^NS-", "NS-0001", "Netting set NS-0001 with its margin terms",
        [("Counterparty", "COUNTERPARTY_ID", None), ("Margined", "MARGINED", None), ("Threshold", "THRESHOLD", "amount0"), ("MTA", "MTA", "amount0"),
         ("NICA", "NICA", "amount0"), ("VM held", "VM_HELD", "amount0")],
        [("NETTING_SET_ID", "Netting set", "id", "Identity"), ("COUNTERPARTY_ID", "Counterparty", "id", "Identity"), ("MARGINED", "Margined", "enum", "Margin"),
         ("THRESHOLD", "Threshold", "number", "Margin"), ("MTA", "MTA", "number", "Margin"), ("NICA", "NICA", "number", "Margin")],
        "$.COUNTERPARTY_ID + (if $.MARGINED then ', margined' else ', unmargined')", ["saccr-trades", "saccr-ead"], "CCRNS", "NETTING_SET_ID",
        ["NETTING_SET_ID"], SET_COLUMNS, ranges={"MARGIN_FREQUENCY_DAYS": (0, None), "MPOR_DAYS": (0, None), "DISPUTES": (0, None)},
        name_field="COUNTERPARTY_ID", examples={"NETTING_SET_ID": "NS-0001"}, due="daily, supplied by the collateral system",
        review=["supplied: collateral after haircuts is the bank's"]),
    "saccr-trades": kind(
        "SA-CCR trades", "The derivative trades of each netting set with the attributes SA-CCR reads: asset class, hedging set, notional, the times S, E, M and T, the option inputs and the mark-to-market.",
        "One row per trade and business date.", "^TRD-", "TRD-00001", "An interest rate swap of netting set NS-0001",
        [("Netting set", "NETTING_SET_ID", None), ("Class", "ASSET_CLASS", None), ("Hedging set", "HEDGING_SET", None), ("Type", "TRANSACTION_TYPE", None),
         ("Notional", "NOTIONAL", "amount0"), ("Maturity", "MATURITY_YEARS", "amount2"), ("MTM", "MTM", "amount0")],
        [("TRADE_ID", "Trade", "id", "Identity"), ("NETTING_SET_ID", "Netting set", "id", "Identity"), ("ASSET_CLASS", "Asset class", "enum", "Trade"),
         ("NOTIONAL", "Notional", "number", "Amount"), ("MTM", "MTM", "number", "Amount")],
        "$.ASSET_CLASS + ' ' + fmt($.NOTIONAL, 'amount0') + ' ' + $.NETTING_SET_ID", ["saccr-netting-sets", "saccr-ead"], "CCRTR", "TRADE_ID",
        ["TRADE_ID"], TRADE_COLUMNS,
        enums={"ASSET_CLASS": CLASSES, "TRANSACTION_TYPE": ["LINEAR", "OPTION", "CDO_TRANCHE", "BASIS", "VOLATILITY"], "DIRECTION": ["LONG", "SHORT"],
               "OPTION_TYPE": ["CALL", "PUT"], "BOUGHT_SOLD": ["BOUGHT", "SOLD"]},
        ranges={"MATURITY_YEARS": (0, None), "ATTACHMENT": (0, 1), "DETACHMENT": (0, 1)}, links={"NETTING_SET_ID": "saccr-netting-sets"},
        name_field="NETTING_SET_ID", examples={"TRADE_ID": "TRD-00001", "ASSET_CLASS": "IR", "TRANSACTION_TYPE": "LINEAR", "DIRECTION": "LONG"},
        due="daily, supplied by the trade and valuation systems", review=["supplied, never priced here: the MTM and the option inputs are the bank's"]),
    "saccr-ead": kind(
        "SA-CCR exposure at default", "The SA-CCR exposure at default of one business date under OSFI CAR Chapter 7: the total, each counterparty, each netting set (RC, add-on, multiplier, PFE, EAD) and each asset class and hedging set's add-on.",
        "One row per total, counterparty, netting set, asset class and hedging set.", "^SACCR-", "SACCR-20261218-TOTAL", "The SA-CCR EAD of 18 December",
        [("Level", "LEVEL", None), ("Counterparty", "COUNTERPARTY_ID", None), ("Netting set", "NETTING_SET_ID", None), ("RC", "RC", "amount0"),
         ("PFE", "PFE", "amount0"), ("EAD", "EAD", "amount0")],
        [("ROW_ID", "Row id", "id", "Identity"), ("LEVEL", "Level", "enum", "Identity"), ("RC", "Replacement cost", "number", "Amount"),
         ("ADDON", "Add-on", "number", "Amount"), ("EAD", "EAD", "number", "Amount")],
        "fmt($.EAD, 'amount0') + ' EAD ' + $.LEVEL", ["saccr-netting-sets", "saccr-trades"], "SACCR", "ROW_ID", ["ROW_ID"],
        ["LEVEL", "COUNTERPARTY_ID", "NETTING_SET_ID", "MARGINED", "ASSET_CLASS", "HEDGING_SET", "THRESHOLD", "MTA", "NICA", "V", "C", "RC", "EFFECTIVE_NOTIONAL", "ADDON",
         "MULTIPLIER", "PFE", "EAD", "EAD_UNMARGINED", "CAPPED", "MPOR", "NETTING_SETS", "TRADES"],
        enums={"LEVEL": ["TOTAL", "COUNTERPARTY", "NETTING_SET", "ASSET_CLASS", "HEDGING_SET"], "ASSET_CLASS": CLASSES},
        links={"NETTING_SET_ID": "saccr-netting-sets"}, name_field="LEVEL", examples={"ROW_ID": "SACCR-20261218-TOTAL", "LEVEL": "TOTAL"},
        review=["the parameters are OSFI CAR Chapter 7 (saccr-parameters.yaml); securities financing and the CCP default fund are not in this module"]),
}

S = {
    "id": "sa_ccr_py", "domain": "sa_ccr_py", "version": "0.1.0", "kernel": ">=1.1 <2.0", "code": "SACR", "category": "Risk",
    "title": "SA-CCR", "menu": "sa_ccr_py", "icon": "shield",
    "about": "SA-CCR exposure at default per netting set under OSFI CAR Chapter 7 (replacement cost, PFE multiplier, add-ons by asset class, collateral and margin) from supplied trades; also the supervisory factor of the exposure what-if and pre-deal proxy",
    "home_about": "The SA-CCR exposure at default of every netting set from the trades and margin terms loaded, with freshness and what needs you",
    "lens_title": "Drishti SA-CCR", "lens_about": "Counterparty credit exposure at default under SA-CCR: each figure with its formula, its parameters and the OSFI paragraph",
    "placeholder": "SACCR <id>, CCRNS <id>, CCRTR <id>  then <GO>", "stale_days": 2,
    "requires": {},
    "refresh_scripts": ["generate_data.py"],
    "sources": [("Bank trade, valuation and collateral systems", "Supplied by the site; the module never prices", False, "the two input kinds"),
                ("Synthetic sample (tools/generate_data.py, seed 13)", "Proprietary (part of Drishti); invented numbers", False, "every committed test file"),
                ("OSFI CAR Chapter 7, section 7.1.7 (SA-CCR)", "Public regulatory guideline; its parameters are cited by paragraph in python/sa_ccr/saccr-parameters.yaml", False, "the EAD parameters"),
                ("Basel Framework CRE52 and BCBS 279 Annex 4", "Public; the reference text and the worked examples the module's tests reproduce", False, "the reference and the tests")],
    "licences": "The committed test data is synthetic. The parameters are the published ones of OSFI Capital Adequacy Requirements Guideline, Chapter 7, each cited by paragraph.",
    "presets": [{"id": "saccr-by-counterparty", "title": "SA-CCR EAD by counterparty and netting set", "word": "SACCRB", "source": "bi.saccr_ead",
                 "detail": "RC, PFE and EAD of every netting set", "rows": ["COUNTERPARTY_ID", "NETTING_SET_ID"], "values": ["EAD"]}],
    "knowledge": [
        ("How the EAD is computed", [
            "Per netting set, under OSFI CAR Chapter 7 (Basel CRE52 as reference); every parameter is in `python/sa_ccr/saccr-parameters.yaml` with its paragraph.",
            "",
            "1. V = the sum of the trades' MTM; C = variation margin held + NICA, after haircut (para 98, 105).",
            "2. RC = max(V − C, 0) unmargined (para 105); RC = max(V − C, TH + MTA − NICA, 0) margined (para 112-114).",
            "3. Each trade: D = δ × d × MF; d = notional × SD for interest rate and credit, SD = (e^(−0.05 S) − e^(−0.05 E)) / 0.05; MF = √(min(M, 1)) "
            "unmargined, 1.5 × √(MPOR / 250) margined (para 124-143).",
            "4. Add-ons: interest rate by currency over three maturity buckets with correlations 1.4, 1.4, 0.6 and SF 0.5% (para 147); FX by pair, SF 4% "
            "(para 148-149); credit, equity and commodity by entity or type with ρ and SF of Table 2 (para 150-161, 162).",
            "5. PFE = multiplier × the sum of the add-ons; multiplier = min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) (para 117-119).",
            "6. EAD = 1.4 × (RC + PFE) (para 93); a margined set's EAD is at most its unmargined EAD (CRE52.2).",
        ]),
        ("Where the figures are", [
            "- `SACCR` (kind `saccr-ead`): the day's total, each asset class, counterparty and netting set, and each set's hedging sets.",
            "- The page `CCRPLAY`: Capital, Playground (1 to 50 trades), Explain (one netting set step by step), Files.",
            "- Banking's exposure what-if (method addon) and pre-deal check without a template take each candidate's scale SF × d × |δ| from this "
            "module (output `saccr-proxy`); without the module they say so in words.",
            "- Outside the module: securities financing transactions, the CCP default fund, supervisory haircuts on collateral, risk weights.",
        ]),
    ],
    "glossary": [("SA-CCR", "The standardised approach for counterparty credit risk: the exposure at default of a netting set is alpha (1.4) times the replacement cost plus the potential future exposure.", ["standardized approach for counterparty credit risk"], "SACCR"),
                 ("EAD", "Exposure at default: 1.4 × (RC + PFE) for a netting set; for a margined set at most its unmargined EAD.", ["exposure at default"], "SACCR"),
                 ("Replacement cost", "RC: what replacing the trades would cost if the counterparty defaulted today, after collateral; for a margined set at least the threshold plus the MTA minus the NICA.", ["RC"], "SACCR"),
                 ("PFE", "Potential future exposure: the PFE multiplier times the aggregate add-on.", ["potential future exposure"], "SACCR"),
                 ("Add-on", "The supervisory measure of how far a hedging set's value may move: the supervisory factor times its effective notional, combined across entities with prescribed correlations.", ["AddOn"], "SACCR"),
                 ("PFE multiplier", "Recognises over-collateralisation and negative value: min(1, 5% + 95% × exp((V − C) / (2 × 95% × AddOn))).", ["multiplier"], "SACCR"),
                 ("Hedging set", "Trades whose risks may offset: one currency for interest rate, one pair for FX, all credit, all equity, and four commodity groups.", [], "SACCR"),
                 ("Supervisory duration", "SD = (exp(−0.05 S) − exp(−0.05 E)) / 0.05: turns an interest rate or credit notional into its adjusted notional.", ["SD"], None),
                 ("Maturity factor", "MF: √(min(M, 1 year) / 1 year) for an unmargined set, 1.5 × √(MPOR / 250) for a margined set.", ["MF"], None),
                 ("NICA", "Net independent collateral amount: the collateral held that does not move with the value of the trades, minus that posted.", [], "CCRNS"),
                 ("MPOR", "Margin period of risk: the business days between the last margin exchange and the close-out; floors of 10, 5 or 20 days.", ["margin period of risk"], "CCRNS")],
    "kinds": K,
    # the SA-CCR page: tabs Capital, Playground, Explain, Files; its numbers are the engine's outputs (saccr-ead from the lake, saccr-playground,
    # saccr-explain); the console reaches the engine through the module's API proxy (prefix engines)
    "pages": [{"id": "capital", "path": "/capital", "page": "sa_ccr_py_saccr.html", "word": "CCRPLAY", "title": "SA-CCR", "icon": "shield",
               "desc": "The SA-CCR exposure at default: the total with RC and PFE, the add-ons by asset class, the largest netting sets; one netting set step "
                       "by step with each formula and its OSFI paragraph; a playground of 1 to 50 trades recomputed on the server; and the files."}],
    "api": {"prefix": "engines", "proxy": ["POST /sa-ccr/output", "GET /sa-ccr/outputs/{output}"]},
    # asked through the console, signed in: the engine host answers a table's rows as lists in the order of its columns
    # (python/sa_ccr/playground.py PLAY_COLUMNS; tests/test_sa_ccr_py_playground.py holds these together)
    "acceptance": [{"name": "SA-CCR Playground demo book", "get": "/m/sa_ccr_py/api/sa-ccr/outputs/saccr-playground?book-from=demo",
                    "expect": [{"field": "tables.0.rows.33.33", "label": "EAD", "equals": 2347926.78}]}],
    "bi": {"tables": [
        {"name": "saccr_ead", "title": "SA-CCR EAD", "description": "SA-CCR exposure at default by level, counterparty, netting set, asset class and hedging set.", "kind": "saccr-ead",
         "columns": [("LEVEL", "string", None), ("COUNTERPARTY_ID", "string", None), ("NETTING_SET_ID", "string", None), ("ASSET_CLASS", "string", None),
                     ("HEDGING_SET", "string", None), ("RC", "decimal", "amount0"), ("ADDON", "decimal", "amount0"), ("PFE", "decimal", "amount0"),
                     ("EAD", "decimal", "amount0")]}],
        "models": [
            {"name": "saccr-exposure", "title": "SA-CCR exposure", "description": "EAD, RC, PFE and add-ons by counterparty and netting set.",
             "tables": [("e", "saccr_ead", "fact")],
             "measures": [("EAD", "sum(e.EAD)", "amount0", "Exposure at default (sum the NETTING_SET rows, or read the TOTAL)."),
                          ("RC", "sum(e.RC)", "amount0", "Replacement cost."),
                          ("PFE", "sum(e.PFE)", "amount0", "Potential future exposure."),
                          ("Add-on", "sum(e.ADDON)", "amount0", "The add-on of the row's level.")]}]},
}

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    ENGINES_NOTE = "                                             # no Java: the engine is a class of python/sa_ccr; its descriptor is engines/descriptors/sa-ccr.engine.yaml, its settings engines/sa-ccr.yaml"
    mf = MODULE / "module.yaml"
    text = mf.read_text(encoding="utf-8")
    if "\npython:" not in text:
        text = text.replace("\ncli:", '\npython:\n  version: "3.11"\n  path: [python]\ncli:', 1)
    if "\nengines:" not in text:
        text = text.replace("\ncli:", f'\nengines:{ENGINES_NOTE}\n  python:\n    - {{id: sa-ccr, entry: "sa_ccr.engines:SaCcr"}}\ncli:', 1)
    mf.write_text(text, encoding="utf-8")
    modgen.modlib.write_poms(S["id"], S["version"], base=MODULE)
    import functions_doc
    functions_doc.sync(S["id"], modgen.catalogue(S, MODULE))
    functions_doc.run([S["id"]], check=False)
    print("sa_ccr_py: content written")
