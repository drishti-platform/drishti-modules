# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The compliance-controls module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/compliance-controls/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_compliance_controls_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

K_ = {
    "cc-obligation": K("CMPOB", "Obligation", "A regulatory or policy obligation with its source, jurisdiction, owner and category.", "OBLIGATION_ID", "OBG", """
OBLIGATION_ID id R Obligation id: OBG- and a number
TITLE text R What is required
SOURCE_REGULATION text R The regulation or policy it comes from (invented in the sample)
JURISDICTION code R US, CA, GB or EU
CATEGORY code R CONDUCT, PRIVACY, FINANCIAL_CRIME, PRUDENTIAL or REPORTING
OWNER_ID text R The accountable owner
EFFECTIVE_DATE date R Date it takes or took effect
STATUS code R IN_FORCE, PENDING or REPEALED
""", dated="dated snapshot", enums={"JURISDICTION": ["US", "CA", "GB", "EU"], "CATEGORY": gen.CATS, "STATUS": ["IN_FORCE", "PENDING", "REPEALED"]}, see=["cc-control"], bi=["CATEGORY", "JURISDICTION", "STATUS", "OWNER_ID"], retention=40),
    "cc-control": K("CMPCT", "Control", "A control that meets an obligation, with its type, frequency, owner, automation and the risk level as assessed.", "CONTROL_ID", "CTL", """
CONTROL_ID id R Control id: CTL- and a number
TITLE text R What the control does
OBLIGATION_ID id R The obligation it meets
CONTROL_TYPE code R PREVENTIVE, DETECTIVE or CORRECTIVE
FREQUENCY code R DAILY, WEEKLY, MONTHLY, QUARTERLY or ANNUAL
OWNER_ID text R The control owner
AUTOMATION code R MANUAL, AUTOMATED or HYBRID
RISK_LEVEL code R LOW, MEDIUM or HIGH as the risk assessment supplied it; never assessed here
STATUS code R ACTIVE or RETIRED
""", dated="dated snapshot", links={"OBLIGATION_ID": "cc-obligation"}, enums={"CONTROL_TYPE": ["PREVENTIVE", "DETECTIVE", "CORRECTIVE"], "FREQUENCY": ["DAILY", "WEEKLY", "MONTHLY", "QUARTERLY", "ANNUAL"],
                                                                                "AUTOMATION": ["MANUAL", "AUTOMATED", "HYBRID"], "RISK_LEVEL": ["LOW", "MEDIUM", "HIGH"], "STATUS": ["ACTIVE", "RETIRED"]},
                     see=["cc-test", "cc-finding", "cc-attestation"], bi=["CONTROL_TYPE", "FREQUENCY", "AUTOMATION", "RISK_LEVEL", "STATUS", "OWNER_ID"], retention=40),
    "cc-test": K("CMPTS", "Control test", "A test of a control with its result, sample and exceptions; the reviewer is a different person from the tester.", "TEST_ID", "TST", """
TEST_ID id R Test id: TST- and a number
CONTROL_ID id R The control tested
TEST_DATE date R Date tested
TESTER_ID text R Who tested
RESULT code R PASS, PASS_WITH_EXCEPTIONS, FAIL or NOT_TESTED
SAMPLE_SIZE integer R Items sampled
EXCEPTIONS_FOUND integer R Exceptions in the sample
REVIEWER_ID text O The second person who reviewed the test (four eyes)
""", links={"CONTROL_ID": "cc-control"}, enums={"RESULT": ["PASS", "PASS_WITH_EXCEPTIONS", "FAIL", "NOT_TESTED"]}, ranges={"SAMPLE_SIZE": (0, None), "EXCEPTIONS_FOUND": (0, None)}, name="RESULT",
                  rules=[{"type": "differ", "a": "TESTER_ID", "b": "REVIEWER_ID", "text": "four eyes: the reviewer must differ from the tester"}], see=["cc-control", "cc-finding", "cc-evidence"],
                  bi=["RESULT", "TESTER_ID", "SAMPLE_SIZE", "EXCEPTIONS_FOUND"]),
    "cc-finding": K("CMPFN", "Finding", "A weakness found in a control test, with severity, owner, due date and remediation status.", "FINDING_ID", "FND", """
FINDING_ID id R Finding id: FND- and a number
CONTROL_ID id R The control
TEST_ID id R The test that found it
RAISED_ON date R Date raised
SEVERITY code R LOW, MEDIUM or HIGH as the tester assessed it
STATUS code R OPEN, REMEDIATING, CLOSED or RISK_ACCEPTED
OWNER_ID text R Who remediates it
DUE_DATE date R Date remediation is due
CLOSED_ON date O Date closed
DESCRIPTION text R What was found (invented in the sample)
""", links={"CONTROL_ID": "cc-control", "TEST_ID": "cc-test"}, enums={"SEVERITY": ["LOW", "MEDIUM", "HIGH"], "STATUS": ["OPEN", "REMEDIATING", "CLOSED", "RISK_ACCEPTED"]}, name="SEVERITY",
                    rules=[{"type": "order", "a": "RAISED_ON", "b": "CLOSED_ON", "text": "a finding closes after it is raised"}], see=["cc-test", "cc-control"], bi=["SEVERITY", "STATUS", "OWNER_ID"]),
    "cc-attestation": K("CMPAT", "Attestation", "An owner's statement that a control worked for a period, and whether it was accepted.", "ATTESTATION_ID", "ATT", """
ATTESTATION_ID id R Attestation id: ATT- and a number
CONTROL_ID id R The control
ATTESTER_ID text R The owner who attests
PERIOD text R The period attested, for example 2026-Q4
ATTESTED_ON date R Date attested
STATEMENT code R EFFECTIVE, EFFECTIVE_WITH_EXCEPTIONS or NOT_EFFECTIVE
STATUS code R SUBMITTED, ACCEPTED or REJECTED
ACCEPTED_BY text R The second person who accepted or rejected it (four eyes)
""", links={"CONTROL_ID": "cc-control"}, enums={"STATEMENT": ["EFFECTIVE", "EFFECTIVE_WITH_EXCEPTIONS", "NOT_EFFECTIVE"], "STATUS": ["SUBMITTED", "ACCEPTED", "REJECTED"]}, name="STATEMENT",
                         rules=[{"type": "differ", "a": "ATTESTER_ID", "b": "ACCEPTED_BY", "text": "four eyes: the acceptor must differ from the attester"}], see=["cc-control"], bi=["STATEMENT", "STATUS", "PERIOD"]),
    "cc-evidence": K("CMPEV", "Control evidence", "A reference to the evidence of a test: its type, storage reference and hash (the item itself is not in the lake).", "EVIDENCE_ID", "EVD", """
EVIDENCE_ID id R Evidence id: EVD- and a number
CONTROL_ID id R The control
TEST_ID id R The test the evidence belongs to
EVIDENCE_TYPE code R REPORT, SCREENSHOT, LOG_EXTRACT or SIGNED_FORM
STORAGE_REF text R Where the item is kept (a reference, never the content)
SHA256 text R SHA-256 of the item, so tampering shows
COLLECTED_ON date R Date collected
""", links={"CONTROL_ID": "cc-control", "TEST_ID": "cc-test"}, enums={"EVIDENCE_TYPE": ["REPORT", "SCREENSHOT", "LOG_EXTRACT", "SIGNED_FORM"]}, patterns={"SHA256": "^[0-9a-f]{64}$"}, name="EVIDENCE_TYPE",
                       see=["cc-test"], bi=["EVIDENCE_TYPE"]),
}

S = {
    "id": "compliance-controls", "domain": "compliance", "code": "CMP", "title": "Compliance controls", "menu": "compliance", "icon": "clipboard-check", "home": "compliance",
    "about": "Obligations, controls, control tests, attestations, findings and evidence references",
    "intro": "Obligations and the controls that meet them, the tests of those controls, the owners' attestations, the findings that come out and the evidence they rest on. "
             "**The module does not assess compliance.** Test results, risk levels and attestation statements are as the testers and owners supplied them; the module shows, explains and routes.",
    "what": "A set of six kinds with a lens, a Home and BI models. A reader moves from an obligation to the controls that meet it, from a control to its tests, attestations and findings, and from a test to its evidence reference. "
            "Tests and attestations have a second person (reviewer, acceptor). Findings are the rows the framework's issue lifecycle (assign, due date, close) will manage; until that capability lands the module shows their status as supplied. "
            "The module works for the financial-crime modules too: an `aml` or `fcu` control can be an obligation's control here.",
    "lens_title": "Drishti Compliance", "lens_about": "Obligations, controls, tests, attestations, findings and evidence as the compliance function records them. Nothing is assessed here",
    "home_about": "Controls not tested or failing, findings open and overdue, attestations waiting: freshness by table and what needs you",
    "placeholder": "CMPCT <control id>, CMPTS <test id>, CMPFN <finding id>  then <GO>",
    "optional": {"aml": ">=0.1 <1", "fcu": ">=0.1 <1"}, "optional_kinds": {},
    "dep_optional": "`aml`, `fcu` (their controls can be listed here as controls of obligations); without them nothing is lost.",
    "customer_source": "The GRC (governance, risk and compliance) tool, the testing workbooks and the evidence vault (exports as JSONL)",
    "sources_text": "No public source. A site loads its obligation register, control library, test results, attestations, findings and evidence register, one JSONL file per table and business date.",
    "joins": "- A control can name an `aml` or `fcu` function in its title or a site-added column; the module holds no hard link to them.\n- `OWNER_ID` and the other person ids are the site's user ids.",
    "as_supplied": "RISK_LEVEL, RESULT, SEVERITY and STATEMENT are the assessors' own; the module never assesses a control, scores a risk or concludes on compliance.",
    "safety": ["**Results and statements are as supplied.** The module does not assess or conclude.", "**A test is reviewed, and an attestation accepted, by a second person** (checked by `verify`).", "**Evidence is a reference:** type, storage reference and hash; never the item.", "**Synthetic data only** is committed."],
    "four_eyes": "A test records its tester and a different reviewer, and an attestation its attester and a different acceptor; `verify` rejects the same person twice. Enforcing it at the moment of the action through the framework's Approvals queue is **planned**.",
    "roles": [("compliance-reader", list(K_), {}), ("compliance-owner", list(K_), {"cc-control": "OWNER_ID = $user.name", "cc-finding": "OWNER_ID = $user.name"})],
    "use_text": "**From obligation to evidence.** `CMPOB <id>` shows an obligation and its owner; `CMPCT <id>` a control with its type, frequency, automation and risk level as assessed; `CMPTS <id>` a test with result, sample and reviewer; "
                "`CMPFN <id>` a finding with severity, owner, due date and status; `CMPAT <id>` an attestation; `CMPEV <id>` an evidence reference with its hash.",
    "tutorial_goal": "follow an obligation to its controls, tests, findings and evidence.",
    "scenarios": [
        ("Obligations and controls", "`CMPOB OBG-0001` shows an obligation; `CMPCT CTL-0001` a control that meets it.", "python tools/drishti.py compliance-controls tally cc-control --by CONTROL_TYPE\npython tools/drishti.py compliance-controls tally cc-obligation --by CATEGORY"),
        ("Tests", "`CMPTS <id>` shows the result, the sample and the exceptions found, with the tester and a different reviewer.", "python tools/drishti.py compliance-controls tally cc-test --by RESULT\npython tools/drishti.py compliance-controls verify --only cc-test"),
        ("Findings", "`CMPFN <id>` shows a finding from a failed test with its owner and due date. Open findings past their due date are what the Home counts.", "python tools/drishti.py compliance-controls tally cc-finding --by STATUS"),
        ("Attestations and evidence", "`CMPAT <id>` shows an owner's statement and who accepted it; `CMPEV <id>` an evidence reference with its SHA-256.", "python tools/drishti.py compliance-controls tally cc-attestation --by STATEMENT"),
    ],
    "next_text": "Bind your GRC tool's exports; once the issue lifecycle of the framework lands, findings become issues that are assigned and closed.",
    "tally": ("cc-test", "RESULT"),
    "rachana_text": "no function of its own; controls join to obligations: `join cc-control to cc-obligation on OBLIGATION_ID`.",
    "genui": [("compliance_control_view", "a control with its tests, findings and attestations", ["cc-control", "cc-test", "cc-finding", "cc-attestation"]), ("compliance_obligations", "obligations and the controls that meet them", ["cc-obligation", "cc-control"]),
              ("compliance_evidence", "evidence references of a test", ["cc-evidence"])],
    "calc": [("cc_exception_rate", "cc_exception_rate(exceptions, sample)", "exceptions over sample, as a fraction", "cc_exception_rate(EXCEPTIONS_FOUND, SAMPLE_SIZE)"), ("cc_days_overdue", "cc_days_overdue(due_date, as_of_date)", "whole days past a due date (0 when not due)", "cc_days_overdue(DUE_DATE, TODAY)"),
             ("cc_hash_matches", "cc_hash_matches(stored_sha256, supplied_sha256)", "true when two hashes are equal", "cc_hash_matches(SHA256, CHECK_SHA256)")],
    "presets": [{"id": "tests-by-result", "title": "Tests by result", "word": "CMPTSP", "source": "bi.compliance_cc_test", "detail": "Tests by result and tester", "rows": ["RESULT"], "columns": ["TESTER_ID"], "values": ["Tests"]},
                {"id": "findings-by-status", "title": "Findings by severity and status", "word": "CMPFNP", "source": "bi.compliance_cc_finding", "detail": "Findings by severity and status", "rows": ["SEVERITY"], "columns": ["STATUS"], "values": ["Findings"]},
                {"id": "controls-by-type", "title": "Controls by type and risk level", "word": "CMPCTP", "source": "bi.compliance_cc_control", "detail": "Controls by type and risk", "rows": ["CONTROL_TYPE"], "columns": ["RISK_LEVEL"], "values": ["Controls"]}],
    "models": [
        {"name": "control-library", "title": "Control library", "description": "Obligations and controls by category, type, frequency and risk level.", "tables": [("obl", "compliance_cc_obligation", "fact"), ("ctl", "compliance_cc_control", "fact")],
         "measures": [("Obligations", "count(obl)", None, "How many obligations."), ("Controls", "count(ctl)", None, "How many controls.")]},
        {"name": "testing-review", "title": "Testing review", "description": "Tests by result and the exceptions found.", "tables": [("tests", "compliance_cc_test", "fact")],
         "measures": [("Tests", "count(tests)", None, "How many tests."), ("Exceptions found", "sum(tests.EXCEPTIONS_FOUND)", None, "Exceptions in the samples."), ("Sample size", "sum(tests.SAMPLE_SIZE)", None, "Items sampled.")]},
        {"name": "findings-and-attestations", "title": "Findings and attestations", "description": "Findings by severity and status; attestations by statement.", "tables": [("fnd", "compliance_cc_finding", "fact"), ("att", "compliance_cc_attestation", "fact")],
         "measures": [("Findings", "count(fnd)", None, "How many findings."), ("Attestations", "count(att)", None, "How many attestations.")]}],
    "glossary": [("Obligation", "A requirement from a regulation or policy.", [], "CMPOB"), ("Control", "An activity that meets an obligation or reduces a risk.", [], "CMPCT"), ("Preventive control", "A control that stops a failure; a detective one finds it, a corrective one repairs it.", ["detective control"], None),
                 ("Control test", "A check that a control works, on a sample.", [], "CMPTS"), ("Finding", "A weakness a test found.", ["issue"], "CMPFN"), ("Attestation", "An owner's signed statement that a control worked in a period.", [], "CMPAT"), ("Evidence", "What a test result rests on.", [], "CMPEV")],
    "kinds": K_,
}

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
