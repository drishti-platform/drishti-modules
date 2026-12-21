# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. The sa_cva_py module's specification and its content generator (tools/modgen.py of this repository). Field tables come from docs/DATA_GUIDE.md;
the rest is below. Run ``python modules/sa_cva_py/tools/build_content.py`` after changing either; hand-written files (the Python package, the
docs, the engines folder) are not touched; cli/ is modgen's generic group."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
REPO = MODULE.parent.parent
sys.path.insert(0, str(REPO / "tools"))
import modgen  # noqa: E402

SRC = "SAMPLE: supplied by the bank's CVA model (inputs) or computed by the sa_cva_py engines under OSFI CAR 2027 Chapter 8 (capital); synthetic data"


def kind(label, desc, grain, idp, ex_id, ex_text, strip, form, badge, see, mnemonic, id_field, key, promote, enums=None, ranges=None, links=None,
         due="daily, after the sensitivities and exposures of the business day are loaded", name_field=None, examples=None, review=None):
    return {"label": label, "description": desc, "grain": grain, "id_pattern": [idp], "example_id": ex_id, "example_text": ex_text, "strip": strip, "form": form,
            "badge": badge, "see_also": see, "enums": enums or {}, "ranges": ranges or {}, "links": links or {}, "due": due, "name_field": name_field,
            "examples": examples or {}, "review": review or [], "source": SRC, "dated_by": "business_date", "frequency": "daily", "retention": 400,
            "mnemonic": mnemonic, "id_field": id_field, "key": key, "promote": promote, "patterns": {id_field: idp},
            "mode": "snapshot"}                   # one row a key a business day (a day replaced whole): the lake reads it as columns, which the engines that read it need


QUALITY = ["IG", "HY_NR"]
K = {
    "cva-sensitivities": kind(
        "CVA sensitivities", "The supplied sensitivities of the CVA and of its eligible hedges to the SA-CVA risk factors, one row per factor, netting set and source.",
        "One row per risk factor, netting set and source (CVA or hedge).", "^SNS-", "SNS-20261204-00001", "A 1Y euro rate sensitivity of netting set NS-001",
        [("Counterparty", "COUNTERPARTY_ID", None), ("Class", "RISK_CLASS", None), ("Type", "SENS_TYPE", None), ("Bucket", "BUCKET", None), ("Factor", "RISK_FACTOR", None),
         ("Source", "SENS_SOURCE", None), ("Sensitivity", "SENSITIVITY", "amount2")],
        [("SENS_ID", "Sensitivity id", "id", "Identity"), ("NETTING_SET_ID", "Netting set", "id", "Identity"), ("RISK_CLASS", "Risk class", "enum", "Factor"),
         ("RISK_FACTOR", "Factor", "text", "Factor"), ("SENSITIVITY", "Sensitivity", "number", "Amount")],
        "fmt($.SENSITIVITY, 'amount2') + ' ' + $.RISK_CLASS + ' ' + $.RISK_FACTOR", ["cva-exposures", "sacva-capital"], "CVASN", "SENS_ID",
        ["SENS_ID"], ["COUNTERPARTY_ID", "NETTING_SET_ID", "RISK_CLASS", "SENS_TYPE", "BUCKET", "RISK_FACTOR", "SENS_SOURCE", "SENSITIVITY",
         "REFERENCE_NAME", "CREDIT_QUALITY"],                                  # every column the engines read is promoted: the host hands the engines columns
        enums={"RISK_CLASS": ["IR", "FX", "CCS"], "SENS_TYPE": ["DELTA", "VEGA"], "SENS_SOURCE": ["CVA", "HEDGE"], "CREDIT_QUALITY": QUALITY},
        name_field="COUNTERPARTY_ID", examples={"SENS_ID": "SNS-20261204-00001", "RISK_CLASS": "IR", "SENS_TYPE": "DELTA", "SENS_SOURCE": "CVA"},
        due="daily, supplied by the CVA model", review=["supplied, never priced here: a sensitivity is the CVA model's answer"]),
    "cva-exposures": kind(
        "CVA exposures", "The exposure at default, effective maturity, sector and credit quality of each netting set, as the BA-CVA reads them.",
        "One row per netting set and business date.", "^EXP-", "EXP-20261204-NS-001", "Netting set NS-001 with its EAD and maturity on 4 December",
        [("Counterparty", "COUNTERPARTY_ID", None), ("Sector", "SECTOR", None), ("Quality", "CREDIT_QUALITY", None), ("EAD", "EAD", "amount0"), ("Maturity", "EFFECTIVE_MATURITY", "amount2")],
        [("EXPOSURE_ID", "Exposure id", "id", "Identity"), ("NETTING_SET_ID", "Netting set", "id", "Identity"), ("SECTOR", "Sector", "enum", "Credit"),
         ("EAD", "EAD", "number", "Amount")],
        "fmt($.EAD, 'amount0') + ' EAD, ' + $.CREDIT_QUALITY", ["cva-sensitivities", "bacva-capital"], "CVAEX", "EXPOSURE_ID", ["EXPOSURE_ID"],
        ["NETTING_SET_ID", "COUNTERPARTY_ID", "SECTOR", "CREDIT_QUALITY", "EAD", "EFFECTIVE_MATURITY"],
        enums={"SECTOR": ["SOV", "LOCAL", "FIN", "BASIC", "CONSUMER", "TECH", "HEALTH", "OTHER"], "CREDIT_QUALITY": QUALITY}, ranges={"EAD": (0, None), "EFFECTIVE_MATURITY": (0, None)},
        name_field="COUNTERPARTY_ID", examples={"EXPOSURE_ID": "EXP-20261204-NS-001", "SECTOR": "FIN", "CREDIT_QUALITY": "IG"}, due="daily, supplied by the counterparty-credit-risk calculation"),
    "sacva-capital": kind(
        "SA-CVA capital", "The SA-CVA capital of one business date under OSFI CAR 2027 Chapter 8: the total, each risk class, each bucket (K_b, S_b) and each factor (weighted sensitivities).",
        "One row per total, risk class and sensitivity type, bucket and factor.", "^SACVA-", "SACVA-20261204-TOTAL", "The SA-CVA capital of 4 December",
        [("Level", "LEVEL", None), ("Class", "RISK_CLASS", None), ("Type", "SENS_TYPE", None), ("Bucket", "BUCKET", None), ("Capital", "CAPITAL", "amount2")],
        [("ROW_ID", "Row id", "id", "Identity"), ("LEVEL", "Level", "enum", "Identity"), ("CAPITAL", "Capital", "number", "Amount"), ("K_B", "K_b", "number", "Bucket"),
         ("S_B", "S_b", "number", "Bucket")],
        "fmt($.CAPITAL, 'amount2') + ' ' + $.LEVEL", ["bacva-capital", "cva-sensitivities"], "SACVA", "ROW_ID", ["ROW_ID"],
        ["LEVEL", "RISK_CLASS", "SENS_TYPE", "BUCKET", "K_B", "S_B", "CAPITAL"], enums={"LEVEL": ["TOTAL", "RISK_CLASS", "BUCKET", "FACTOR"]},
        name_field="LEVEL", examples={"ROW_ID": "SACVA-20261204-TOTAL", "LEVEL": "TOTAL"}, due="daily, after the sensitivities of the business day are loaded",
        review=["the parameters are OSFI CAR 2027 Chapter 8 (sacva-parameters.yaml); the risk classes equity, commodity and reference credit spread are not in this sample"]),
    "bacva-capital": kind(
        "BA-CVA capital", "The reduced BA-CVA capital of one business date under OSFI CAR 2027 Chapter 8: each counterparty's stand-alone CVA and the total.",
        "The total and one row per counterparty.", "^BACVA-", "BACVA-20261204-TOTAL", "The reduced BA-CVA capital of 4 December",
        [("Level", "LEVEL", None), ("Counterparty", "COUNTERPARTY_ID", None), ("SCVA", "SCVA", "amount2"), ("Capital", "CAPITAL", "amount2")],
        [("ROW_ID", "Row id", "id", "Identity"), ("LEVEL", "Level", "enum", "Identity"), ("SCVA", "Stand-alone CVA", "number", "Amount"), ("CAPITAL", "Capital", "number", "Amount")],
        "fmt($.CAPITAL, 'amount2') + ' ' + $.LEVEL", ["sacva-capital", "cva-exposures"], "BACVA", "ROW_ID", ["ROW_ID"], ["LEVEL", "COUNTERPARTY_ID", "SCVA", "K_REDUCED", "CAPITAL"],
        enums={"LEVEL": ["TOTAL", "COUNTERPARTY"]}, name_field="LEVEL", examples={"ROW_ID": "BACVA-20261204-TOTAL", "LEVEL": "TOTAL"}, links={"COUNTERPARTY_ID": "cva-exposures"},
        due="daily, after the exposures of the business day are loaded", review=["the full version with hedges is not in this sample"]),
}

S = {
    "id": "sa_cva_py", "domain": "sa_cva_py", "version": "0.2.0", "kernel": ">=1.1 <2.0", "code": "SACV", "category": "Risk",
    "title": "SA-CVA sample", "menu": "sa_cva_py", "icon": "calculator",
    "about": "SAMPLE: SA-CVA and reduced BA-CVA capital under OSFI CAR 2027 Chapter 8, a module written entirely in Python and the template for new ones",
    "home_about": "SAMPLE module: the CVA sensitivities and exposures loaded, and the capital computed from them, with freshness and what needs you",
    "lens_title": "Drishti SA-CVA sample", "lens_about": "SAMPLE: CVA capital from supplied sensitivities and exposures, each figure with its bucket, weights and parameters version. Synthetic data",
    "placeholder": "SACVA <id>, BACVA <id>, CVASN <id>  then <GO>", "stale_days": 2,
    "requires": {},
    "refresh_scripts": ["generate_data.py"],
    "sources": [("Bank CVA model and exposure calculation", "Supplied by the site; the module never prices", False, "the two input kinds"),
                ("Synthetic sample (tools/generate_data.py, seed 12)", "Proprietary (part of Drishti); invented numbers", False, "every committed test file"),
                ("OSFI CAR 2027 Chapter 8 (CVA risk)", "Public regulatory guideline; its parameters are cited by paragraph in python/sa_cva/sacva-parameters.yaml", False, "the capital parameters")],
    "licences": "The committed test data is synthetic. The parameters are the published ones of OSFI Capital Adequacy Requirements Guideline, Chapter 8, 2027 edition, each cited by paragraph.",
    "presets": [{"id": "sacva-by-bucket", "title": "SA-CVA by risk class and bucket", "word": "SACVB", "source": "bi.sacva_capital", "detail": "K_b and S_b of every bucket",
                 "rows": ["RISK_CLASS", "BUCKET"], "values": ["K_b"]}],
    "glossary": [("SA-CVA", "The standardised approach to CVA risk: capital from the sensitivities of the CVA and of its hedges to prescribed risk factors, weighted, correlated and summed.", ["standardized approach for CVA"], "SACVA"),
                 ("BA-CVA", "The basic approach to CVA risk: capital from each counterparty's stand-alone CVA, its supervisory weight, exposure, maturity and a 50 percent correlation. Only the reduced version is here.", [], "BACVA"),
                 ("Weighted sensitivity", "A sensitivity times the risk weight of its factor; for the CVA minus the same for the hedges.", ["WS"], None),
                 ("Bucket capital K_b", "The square root of the weighted sensitivities squared and cross-multiplied by their correlations, plus one percent of the hedges' own squares.", ["K_b"], "SACVA"),
                 ("EAD", "Exposure at default of a netting set, as computed for counterparty credit risk capital.", [], "CVAEX")],
    "kinds": K,
    # the SA-CVA Playground: a composed page (console/pages) whose numbers the engines' Playground outputs compute; the console reaches the engines
    # through the module's API proxy (prefix engines: /m/sa_cva_py/api/<engine>/output is the engine host's /api/v1/engines/<engine>/output)
    "pages": [{"id": "play", "path": "/play", "page": "sa_cva_py_playground.html", "word": "CVAPLAY", "title": "SA-CVA Playground", "icon": "calculator",
               "desc": "Edit a small book of CVA sensitivities and hedges (1 to 50 rows) and see the SA-CVA capital recomputed on the server: bucket by bucket, "
                       "the cap, the hedge term, each class's waterfall, every parameter with its OSFI paragraph, and the explanation step by step."}],
    "api": {"prefix": "engines", "proxy": ["POST /sa-cva-sacva/output", "POST /sa-cva-bacva/output",
                                          "GET /sa-cva-sacva/outputs/{output}", "GET /sa-cva-bacva/outputs/{output}"]},
    # asked through the console, signed in (doctor --acceptance asks a check "via: server" without a token): the module's API proxy above
    # the engine host answers a table's rows as lists in the order of its columns: row 102 is the TOTAL, columns 28, 29 and 33 its CAPITAL,
    # CAPITAL_UNHEDGED and BUCKETS_CAPPED (python/sa_cva/playground.py SACVA_COLUMNS; tests/test_sa_cva_py_playground.py holds the two together)
    "acceptance": [{"name": "SA-CVA Playground demo book", "get": "/m/sa_cva_py/api/sa-cva-sacva/outputs/sacva-playground?book-from=demo",
                    "expect": [{"field": "tables.0.rows.102.28", "label": "SA-CVA capital", "equals": 59698.15},
                               {"field": "tables.0.rows.102.29", "label": "without the hedges", "equals": 93987.46},
                               {"field": "tables.0.rows.102.33", "label": "buckets capped", "equals": 4}]}],
    "bi": {"tables": [
        {"name": "sacva_capital", "title": "SA-CVA capital", "description": "SA-CVA capital by level, class and bucket.", "kind": "sacva-capital",
         "columns": [("LEVEL", "string", None), ("RISK_CLASS", "string", None), ("SENS_TYPE", "string", None), ("BUCKET", "string", None), ("K_B", "decimal", "amount2"),
                     ("S_B", "decimal", "amount2"), ("CAPITAL", "decimal", "amount2")]},
        {"name": "bacva_capital", "title": "BA-CVA capital", "description": "Reduced BA-CVA capital by counterparty.", "kind": "bacva-capital",
         "columns": [("LEVEL", "string", None), ("COUNTERPARTY_ID", "string", None), ("SCVA", "decimal", "amount2"), ("CAPITAL", "decimal", "amount2")]}],
        "models": [
            {"name": "cva-capital", "title": "CVA capital", "description": "SA-CVA by bucket and BA-CVA by counterparty.",
             "tables": [("sa", "sacva_capital", "fact"), ("ba", "bacva_capital", "fact")],
             "measures": [("K_b", "sum(sa.K_B)", "amount2", "The capital of each bucket before the cross-bucket aggregation."),
                          ("S_b", "sum(sa.S_B)", "amount2", "The bucket's net weighted sensitivity, capped to minus K_b and K_b."),
                          ("Stand-alone CVA", "sum(ba.SCVA)", "amount2", "The BA-CVA stand-alone CVA of the counterparty.")]}]},
}

if __name__ == "__main__":
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    modgen.generate(S, MODULE, MODULE / "docs" / "DATA_GUIDE.md", pin)
    ENGINES_NOTE = "                                             # no Java: each engine is a class of python/sa_cva; its descriptor is engines/descriptors/<id>.engine.yaml, its settings engines/<id>.yaml"
    mf = MODULE / "module.yaml"                                     # the engines run on the engine host: the manifest names the package path and each engine's class
    text = mf.read_text(encoding="utf-8")
    if "\npython:" not in text:
        text = text.replace("\ncli:", '\npython:\n  version: "3.11"\n  path: [python]\ncli:', 1)
    if "\nengines:" not in text:                                      # the engines, each a class of the package (engines.python)
        rows = "".join(f'    - {{id: {i}, entry: "sa_cva.engines:{c}"}}\n' for i, c in (("sa-cva-sacva", "SaCva"), ("sa-cva-bacva", "BaCva")))
        text = text.replace("\ncli:", f"\nengines:{ENGINES_NOTE}\n  python:\n{rows}cli:", 1)
    mf.write_text(text, encoding="utf-8")
    modgen.modlib.write_poms(S["id"], S["version"], base=MODULE)  # engines.python and no java/: no pom, not in the root pom
    acc = MODULE / "tests" / f"{S['id']}.acceptance.yaml"            # "is loaded" through the console (a page of the module, signed in), not the
    loaded = f"get: /api/v1/modules/{S['id']}, via: server"      # server's /api/v1/modules/<id> (no such route; and no token there)
    acc.write_text(acc.read_text(encoding="utf-8").replace(loaded, f"get: /m/{S['id']}/play"), encoding="utf-8")
    import functions_doc
    functions_doc.sync(S["id"], modgen.catalogue(S, MODULE))
    functions_doc.run([S["id"]], check=False)
    print("sa_cva_py: content written")
