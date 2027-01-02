# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The fcu module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/fcu/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

REG = gen.REGION
K_ = {
    "fcu-investigation": K("FCUIN", "Investigation", "A financial-crime investigation with its type, lead, priority and outcome; it may start from an AML case or a fraud alert.", "INVESTIGATION_ID", "FIV", """
INVESTIGATION_ID id R Investigation id: FIV- and a number
TITLE text R Short title of the matter
INVESTIGATION_TYPE code R FRAUD, MONEY_LAUNDERING, SANCTIONS_EVASION, BRIBERY, INSIDER or CYBER_ENABLED
STATUS code R INTAKE, ACTIVE, ON_HOLD or CLOSED
PRIORITY code R LOW, MEDIUM, HIGH or URGENT
REGION code R Region of the matter (the row-rule field)
OPENED_ON date R Date opened
LEAD_ID text R The lead investigator
SOURCE_REF text O The AML case or fraud alert the matter came from (a supplied id)
ESTIMATED_LOSS_USD amount(USD) O Estimated loss in US dollars as the investigator supplied it; never modelled here
CLOSED_ON date O Date closed
OUTCOME code O NO_FURTHER_ACTION, REFERRED_TO_AUTHORITY, CUSTOMER_EXITED or CONTROL_IMPROVED
""", dated="dated snapshot", audit=True, enums={"INVESTIGATION_TYPE": gen.TYPES, "STATUS": ["INTAKE", "ACTIVE", "ON_HOLD", "CLOSED"], "PRIORITY": ["LOW", "MEDIUM", "HIGH", "URGENT"], "REGION": REG,
                                                "OUTCOME": ["NO_FURTHER_ACTION", "REFERRED_TO_AUTHORITY", "CUSTOMER_EXITED", "CONTROL_IMPROVED"]}, ranges={"ESTIMATED_LOSS_USD": (0, None)},
                      name="TITLE", rules=[{"type": "order", "a": "OPENED_ON", "b": "CLOSED_ON", "text": "a matter closes after it opens"}],
                      see=["fcu-subject", "fcu-evidence", "fcu-decision"], bi=["INVESTIGATION_TYPE", "STATUS", "PRIORITY", "REGION", "LEAD_ID", "OUTCOME", "ESTIMATED_LOSS_USD"]),
    "fcu-subject": K("FCUSB", "Subject", "A person, entity, account or device involved in an investigation, with its role.", "SUBJECT_ID", "FSB", """
SUBJECT_ID id R Subject id: FSB- and a number
INVESTIGATION_ID id R The investigation
SUBJECT_TYPE code R PERSON, ENTITY, ACCOUNT or DEVICE
DISPLAY_NAME text R:redact Name or label (invented in the sample)
ROLE code R SUBJECT, WITNESS, VICTIM or ASSOCIATE
IDENTIFIER_TYPE code R NATIONAL_ID, LEI, ACCOUNT or DEVICE_ID
IDENTIFIER_VALUE text R:hash The identifier (hashed in the sample; masked for readers)
PARTY_REF id O Link to the reference_data party (optional module)
""", audit=True, links={"INVESTIGATION_ID": "fcu-investigation"}, enums={"SUBJECT_TYPE": ["PERSON", "ENTITY", "ACCOUNT", "DEVICE"], "ROLE": ["SUBJECT", "WITNESS", "VICTIM", "ASSOCIATE"],
                                                                         "IDENTIFIER_TYPE": ["NATIONAL_ID", "LEI", "ACCOUNT", "DEVICE_ID"]}, name="DISPLAY_NAME", see=["fcu-investigation", "fcu-entity-link"],
                 bi=["SUBJECT_TYPE", "ROLE"]),
    "fcu-entity-link": K("FCULK", "Entity link", "A supplied link between two subjects (owns, pays, shares a device ...), the edge of the link graph.", "LINK_ID", "FLK", """
LINK_ID id R Link id: FLK- and a number
INVESTIGATION_ID id R The investigation the link was drawn in
FROM_SUBJECT_ID id R The subject the link starts at
TO_SUBJECT_ID id R The subject the link ends at
LINK_TYPE code R OWNS, DIRECTOR_OF, PAID, SHARES_DEVICE, SHARES_ADDRESS or RELATED_TO
STRENGTH amount R Strength 0 to 1 as the analyst or the source supplied it; never computed here
BASIS text R Where the link comes from
""", audit=True, links={"INVESTIGATION_ID": "fcu-investigation", "FROM_SUBJECT_ID": "fcu-subject", "TO_SUBJECT_ID": "fcu-subject"},
                         enums={"LINK_TYPE": ["OWNS", "DIRECTOR_OF", "PAID", "SHARES_DEVICE", "SHARES_ADDRESS", "RELATED_TO"]}, ranges={"STRENGTH": (0, 1)}, name="LINK_TYPE",
                         rules=[{"type": "differ", "a": "FROM_SUBJECT_ID", "b": "TO_SUBJECT_ID", "text": "a link joins two different subjects"}],
                         see=["fcu-subject"], bi=["LINK_TYPE", "STRENGTH"]),
    "fcu-evidence": K("FCUEV", "Evidence item", "An item of evidence with its hash, custodian and storage reference (the item itself is not in the lake).", "EVIDENCE_ID", "FEX", """
EVIDENCE_ID id R Evidence id: FEX- and a number
INVESTIGATION_ID id R The investigation
EVIDENCE_TYPE code R DOCUMENT, STATEMENT, TRANSACTION_EXTRACT, SCREENSHOT or DEVICE_IMAGE
DESCRIPTION text R:redact What the item is (invented in the sample)
COLLECTED_AT timestamp R When it was collected (UTC)
COLLECTED_BY text R Who collected it
CUSTODIAN text R Who holds it now
SHA256 text R SHA-256 of the item, so tampering shows
STORAGE_REF text R Where the item is kept (a reference, never the content)
STATUS code R COLLECTED, SEALED or RELEASED
""", audit=True, links={"INVESTIGATION_ID": "fcu-investigation"}, enums={"EVIDENCE_TYPE": ["DOCUMENT", "STATEMENT", "TRANSACTION_EXTRACT", "SCREENSHOT", "DEVICE_IMAGE"], "STATUS": ["COLLECTED", "SEALED", "RELEASED"]},
                      patterns={"SHA256": "^[0-9a-f]{64}$"}, name="EVIDENCE_TYPE", see=["fcu-investigation"], bi=["EVIDENCE_TYPE", "STATUS", "CUSTODIAN"]),
    "fcu-task": K("FCUTK", "Investigation task", "A work item of an investigation with its assignee and due date.", "TASK_ID", "FTK", """
TASK_ID id R Task id: FTK- and a number
INVESTIGATION_ID id R The investigation
TITLE text R What is to be done
ASSIGNEE_ID text R Who does it
DUE_DATE date R Due date
STATUS code R TODO, DOING or DONE
""", links={"INVESTIGATION_ID": "fcu-investigation"}, enums={"STATUS": ["TODO", "DOING", "DONE"]}, see=["fcu-investigation"], bi=["STATUS", "ASSIGNEE_ID"]),
    "fcu-decision": K("FCUDC", "Investigation decision", "A decision on an investigation made by one person and checked by another (four eyes).", "DECISION_ID", "FDC", """
DECISION_ID id R Decision id: FDC- and a number
INVESTIGATION_ID id R The investigation
DECISION_TYPE code R ESCALATE, FILE_REGULATOR_REPORT or CLOSE
MAKER_ID text R Who made the decision
MADE_AT timestamp R When (UTC)
CHECKER_ID text O The second person who checked it
CHECKED_AT timestamp O When it was checked (UTC)
DECISION_STATUS code R PENDING_CHECK, APPROVED or REJECTED
RATIONALE text O:redact Free-text reason (invented in the sample)
""", audit=True, links={"INVESTIGATION_ID": "fcu-investigation"}, enums={"DECISION_TYPE": ["ESCALATE", "FILE_REGULATOR_REPORT", "CLOSE"], "DECISION_STATUS": ["PENDING_CHECK", "APPROVED", "REJECTED"]},
                      name="DECISION_TYPE", rules=[{"type": "differ", "a": "MAKER_ID", "b": "CHECKER_ID", "text": "four eyes: the checker must differ from the maker"},
                                                   {"type": "order", "a": "MADE_AT", "b": "CHECKED_AT", "text": "a decision is checked after it is made"},
                                                   {"type": "present", "a": "CHECKER_ID", "when": ["DECISION_STATUS", ["APPROVED", "REJECTED"]], "text": "an approved or rejected decision names its checker"}],
                      see=["fcu-investigation", "fcu-regulator-report"], bi=["DECISION_TYPE", "DECISION_STATUS"]),
    "fcu-regulator-report": K("FCURG", "Regulator report", "A report to a regulator or authority with its due date, filing state and the reference returned.", "REPORT_ID", "FRG", """
REPORT_ID id R Report id: FRG- and a number
INVESTIGATION_ID id R The investigation
REGULATOR text R The receiving unit
REPORT_TYPE code R SAR, STR, FRAUD_NOTICE or SANCTIONS_BREACH
JURISDICTION code R Country whose authority receives it
DUE_DATE date R Date the filing is due
FILED_ON date O Date filed
STATUS code R DRAFT, PENDING_APPROVAL, FILED or ACKNOWLEDGED
PREPARER_ID text R Who prepared it
APPROVER_ID text O Who approved it (a different person)
REGULATOR_REF text O The reference the regulator returned
""", audit=True, links={"INVESTIGATION_ID": "fcu-investigation"}, enums={"REPORT_TYPE": ["SAR", "STR", "FRAUD_NOTICE", "SANCTIONS_BREACH"], "STATUS": ["DRAFT", "PENDING_APPROVAL", "FILED", "ACKNOWLEDGED"]},
                             name="REGULATOR", rules=[{"type": "differ", "a": "PREPARER_ID", "b": "APPROVER_ID", "text": "four eyes: the approver must differ from the preparer"}],
                             see=["fcu-investigation"], bi=["REPORT_TYPE", "STATUS", "JURISDICTION"]),
}
ALLK = list(K_)

S = {
    "version": "0.1.3", "changes": [("0.1.3", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`).'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "fcu", "domain": "fcu", "code": "FCU", "title": "Financial crime unit", "menu": "fcu", "icon": "briefcase", "fincrime": True, "personal": True,
    "about": "Investigations, subjects, evidence, link analysis, decisions and regulator reporting of a financial crime unit",
    "intro": "The case-management view of a financial crime unit: investigations that may start from an AML case or a fraud alert, their subjects, the supplied links between them (the link graph), "
             "evidence with hashes and custody, tasks, four-eyes decisions and regulator reports. **Drishti shows, explains and routes; it never scores or concludes.**",
    "what": "A set of investigation data kinds with a lens, a Home and BI models. Subjects and the links between them form a graph the framework's entity-link view draws: "
            "each link is a row an analyst or a source supplied, with its type and strength as supplied. Evidence rows hold a hash and a storage reference, never the item. "
            "Decisions and reports carry maker and checker. A matter can point at an `aml` case or a `fraud` alert by id; subjects can point at a reference_data party or a watch-list entry (all optional).",
    "lens_title": "Drishti FCU", "lens_about": "Investigations, subjects, links, evidence and reports as the unit records them. Nothing is scored or concluded here; personal data is masked and every view is audited",
    "home_about": "Open matters by type and priority, tasks past due, decisions waiting for a second pair of eyes, reports near their deadline: freshness by table and what needs you",
    "placeholder": "FCUIN <investigation id>, FCUSB <subject id>, FCURG <report id>  then <GO>",
    "optional": {"aml": ">=0.1 <1", "fraud": ">=0.1 <1", "reference_data": ">=1.0 <2", "watchlists": ">=0.1 <1"}, "optional_kinds": {"aml": ["aml-case"], "fraud": ["fraud-alert"], "reference_data": ["party"], "watchlists": ["watchlist-entry"]},
    "dep_optional": "`aml` (the case a matter came from), `fraud` (the alert), `reference_data` (a subject's party), `watchlists` (listed identifiers); without them those joins are off and say which data was not found.",
    "customer_source": "The unit's case-management and evidence systems, and the regulator-filing log (exports as JSONL)",
    "sources_text": "No public source. A site loads its case-management export (investigations, subjects, links, tasks, decisions, reports) and its evidence register, one JSONL file per table and business date.",
    "joins": "- `fcu-investigation.SOURCE_REF` holds the id of the originating `aml-case` or `fraud-alert` (supplied; the join works when those modules are installed).\n- `fcu-subject.PARTY_REF` joins to the `party` kind of `reference_data`; a subject's `IDENTIFIER_VALUE` joins to a `watchlists` identifier by exact key.\n- Links form the graph: `FROM_SUBJECT_ID` and `TO_SUBJECT_ID` are ids of `fcu-subject`, shown by the framework's entity-link view.",
    "as_supplied": "STRENGTH of a link and ESTIMATED_LOSS_USD are supplied by the analysts; the module never infers links, scores a subject or estimates a loss.",
    "load_note": "Names, identifiers, evidence descriptions and rationales are masked for every reader without the `raw` permission; the evidence item itself is never in the lake, only its hash and storage reference.",
    "safety": ["**Links, strengths and loss estimates are as supplied.** The module shows the graph; it does not infer, score or conclude.",
               "**Decisions use four eyes** and **reports have a preparer and a different approver** (checked by `verify`).",
               "**Personal data is masked by default** and row rules limit a reader to their region.", "**Every view is audited** (`audit: every-view` on every contract of the unit's matters).",
               "**Evidence is a reference**: hash, custodian and storage reference; never the item.", "**Synthetic data only** is committed."],
    "four_eyes": "A decision records its maker and a different checker, and a regulator report its preparer and a different approver; `verify` rejects the same person twice. Enforcing the second approval at the moment of decision through the framework's Approvals queue is **planned**.",
    "roles": [("fcu-investigator", ALLK, {"fcu-investigation": "REGION in $user.regions"}), ("fcu-head", ALLK, {})],
    "use_text": "**Following a matter.** `FCUIN <id>` shows the matter, lead, priority and source; `FCUSB` its subjects with their roles; `FCULK` the links between subjects (the framework's entity-link view draws them); `FCUEV` the evidence register with hashes and custody; "
                "`FCUDC` the decisions with maker and checker; `FCURG` the reports, their deadline and the regulator's reference. A matter's rows follow your region row rule.",
    "tutorial_goal": "walk a matter from its subjects and links to evidence, decisions and regulator report.",
    "scenarios": [
        ("Open a matter", "**UI:** `FCUIN` with an investigation id shows type, status, priority, lead, source reference and the estimated loss as supplied.", "python tools/drishti.py fcu tally fcu-investigation --by INVESTIGATION_TYPE --sum ESTIMATED_LOSS_USD"),
        ("Subjects and links", "`FCUSB <subject id>` shows a subject (name masked) and its role; `FCULK <link id>` shows an edge: from, to, type and the strength as supplied. Open the entity-link view from a subject to see its neighbours.", "python tools/drishti.py fcu tally fcu-entity-link --by LINK_TYPE"),
        ("Evidence", "`FCUEV <id>` shows the register line: type, who collected and holds it, the SHA-256 and the storage reference. The item stays in its vault.", "python tools/drishti.py fcu tally fcu-evidence --by STATUS"),
        ("Decision and report", "`FCUDC <id>` shows maker and checker; `FCURG <id>` the report with its deadline and filing state. `verify` fails if a checker equals a maker.", "python tools/drishti.py fcu verify --only fcu-decision\npython tools/drishti.py fcu tally fcu-regulator-report --by STATUS"),
    ],
    "next_text": "Install `aml` and `fraud` and open the originating case or alert from a matter's `SOURCE_REF`; bind your case-management export to `fcu-investigation`.",
    "tally": ("fcu-investigation", "INVESTIGATION_TYPE", "ESTIMATED_LOSS_USD"),
    "rachana_text": "its functions are the calc functions above; subjects join to reference_data parties: `join fcu-subject to reference_data.party on PARTY_REF`.",
    "genui": [("fcu_matter_view", "a matter with its subjects, tasks and decisions (masked)", ["fcu-investigation", "fcu-subject", "fcu-task", "fcu-decision"]),
              ("fcu_link_graph", "the supplied links around a subject", ["fcu-subject", "fcu-entity-link"]),
              ("fcu_report_status", "regulator reports and their deadlines", ["fcu-regulator-report"])],
    "presets": [{"id": "matters-by-type", "title": "Matters by type and status", "word": "FCUTYP", "source": "bi.fcu_fcu_investigation", "detail": "Matters by type and status", "rows": ["INVESTIGATION_TYPE"], "columns": ["STATUS"], "values": ["Matters"]},
                {"id": "links-by-type", "title": "Links by type", "word": "FCULNK", "source": "bi.fcu_fcu_entity_link", "detail": "Links by type", "rows": ["LINK_TYPE"], "values": ["Links"]},
                {"id": "reports-by-status", "title": "Reports by type and status", "word": "FCUREP", "source": "bi.fcu_fcu_regulator_report", "detail": "Regulator reports by type and status", "rows": ["REPORT_TYPE"], "columns": ["STATUS"], "values": ["Reports"]}],
    "models": [
        {"name": "matter-board", "title": "Matter board", "description": "Matters by type, status, priority, region and lead.", "tables": [("matters", "fcu_fcu_investigation", "fact")],
         "measures": [("Matters", "count(matters)", None, "How many matters."), ("Estimated loss (USD)", "sum(matters.ESTIMATED_LOSS_USD)", "amount0", "Sum of the losses as supplied.")]},
        {"name": "subject-and-link", "title": "Subjects and links", "description": "Subjects by type and role; links by type.", "tables": [("subjects", "fcu_fcu_subject", "fact"), ("links", "fcu_fcu_entity_link", "fact")],
         "measures": [("Subjects", "count(subjects)", None, "How many subjects."), ("Links", "count(links)", None, "How many links."), ("Average link strength", "avg(links.STRENGTH)", None, "Simple average of the strengths as supplied.")]},
        {"name": "workflow", "title": "Workflow", "description": "Tasks, evidence, decisions and reports.", "tables": [("tasks", "fcu_fcu_task", "fact"), ("evidence", "fcu_fcu_evidence", "fact"), ("decisions", "fcu_fcu_decision", "fact"), ("reports", "fcu_fcu_regulator_report", "fact")],
         "measures": [("Tasks", "count(tasks)", None, "How many tasks."), ("Evidence items", "count(evidence)", None, "How many evidence items."), ("Decisions", "count(decisions)", None, "How many decisions."), ("Reports", "count(reports)", None, "How many reports.")]}],
    "glossary": [("Matter", "An investigation of the unit.", ["investigation"], "FCUIN"), ("Subject", "A person, entity, account or device in a matter.", [], "FCUSB"),
                 ("Link", "A supplied edge between two subjects, with a type and a strength.", ["edge"], "FCULK"), ("Evidence", "An item with a hash and a custodian; the register holds a reference, not the item.", [], "FCUEV"),
                 ("Four eyes", "A decision made by one person and checked by a different one.", ["maker-checker"], "FCUDC"), ("Regulator report", "A report filed with a regulator or authority.", ["SAR", "STR"], "FCURG"),
                 ("Chain of custody", "The record of who held an evidence item and when.", [], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `fcu`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add fcu-<version>.dmod --reason "add fcu"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: fcu
landing: "home:fcu"
requires:
  optional:
    aml: ">=0.1 <1"
    fraud: ">=0.1 <1"
    reference_data: ">=1.0 <2"
    watchlists: ">=0.1 <1"
provides:
  kinds:
    fcu:
      - fcu-investigation
      - fcu-subject
      - fcu-entity-link
      - fcu-evidence
      - fcu-task
      - fcu-decision
      - fcu-regulator-report
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `fcu` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
python tools/drishti.py fcu verify
python tools/drishti.py fcu build --lake <lake folder>
```

Printed:

```
fcu-investigation: 18 rows checked
fcu-subject: 62 rows checked
fcu-entity-link: 57 rows checked
fcu-evidence: 47 rows checked
fcu-task: 38 rows checked
fcu-decision: 42 rows checked
fcu-regulator-report: 15 rows checked
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.fcu]
root = <lake folder>
```

`verify` prints the rows per kind (18 fcu-investigation, 62 fcu-subject, 57 fcu-entity-link, 47 fcu-evidence, 38 fcu-task, 42 fcu-decision, 15 fcu-regulator-report). `build` writes Delta tables `fcu.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Open a matter',
     "parts": [
         ('ui', """`FCUIN` with an investigation id shows type, status, priority, lead, source reference and the estimated loss as supplied.

The `fcu-investigation` record page (example `FCUIN FIV-00016`) shows: Title, Investigation type, Status, Priority, Region."""),
         ('cli', """```
python tools/drishti.py fcu tally fcu-investigation --by INVESTIGATION_TYPE --sum ESTIMATED_LOSS_USD
```

Printed:

```
INSIDER                            4       2,746,484.68
MONEY_LAUNDERING                   4          82,320.78
SANCTIONS_EVASION                  4         134,817.50
FRAUD                              4       5,177,453.90
BRIBERY                            2       1,778,983.73
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-investigation
mnemonic: FCUIN
key: [INVESTIGATION_ID]
id-pattern: [^FIV-]
dated-by: business_date
audit: every-view
fields:
  - {name: INVESTIGATION_ID, type: id, presence: required}
  - {name: TITLE, type: text, presence: required}
  - {name: INVESTIGATION_TYPE, type: text, presence: required, enum: [FRAUD, MONEY_LAUNDERING, SANCTIONS_EVASION, BRIBERY, INSIDER, CYBER_ENABLED]}
  - {name: STATUS, type: text, presence: required, enum: [INTAKE, ACTIVE, ON_HOLD, CLOSED]}
```"""),
     ]},
    {"title": 'Subjects and links',
     "parts": [
         ('ui', """`FCUSB <subject id>` shows a subject (name masked) and its role; `FCULK <link id>` shows an edge: from, to, type and the strength as supplied. Open the entity-link view from a subject to see its neighbours.

The `fcu-subject` record page (example `FCUSB FSB-000050`) shows: Subject type, Display name, Role, Identifier type, Identifier value. The `fcu-entity-link` record page (example `FCULK FLK-000047`) shows: Link type, Strength, Basis."""),
         ('cli', """```
python tools/drishti.py fcu tally fcu-entity-link --by LINK_TYPE
```

Printed:

```
PAID                              14
SHARES_ADDRESS                    12
SHARES_DEVICE                      9
OWNS                               8
RELATED_TO                         7
DIRECTOR_OF                        7
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-subject
mnemonic: FCUSB
key: [SUBJECT_ID]
id-pattern: [^FSB-]
dated-by: business_date
audit: every-view
fields:
  - {name: SUBJECT_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: SUBJECT_TYPE, type: text, presence: required, enum: [PERSON, ENTITY, ACCOUNT, DEVICE]}
  - {name: DISPLAY_NAME, type: text, presence: required, mask: redact}
  - {name: IDENTIFIER_VALUE, type: text, presence: required, mask: hash}
---
kind: fcu-entity-link
mnemonic: FCULK
key: [LINK_ID]
id-pattern: [^FLK-]
dated-by: business_date
audit: every-view
fields:
  - {name: LINK_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: FROM_SUBJECT_ID, type: id, presence: required, link: fcu-subject}
  - {name: TO_SUBJECT_ID, type: id, presence: required, link: fcu-subject}
```"""),
     ]},
    {"title": 'Evidence',
     "parts": [
         ('ui', """`FCUEV <id>` shows the register line: type, who collected and holds it, the SHA-256 and the storage reference. The item stays in its vault.

The `fcu-evidence` record page (example `FCUEV FEX-000040`) shows: Evidence type, Description, Collected by, Custodian, Sha256."""),
         ('cli', """```
python tools/drishti.py fcu tally fcu-evidence --by STATUS
```

Printed:

```
SEALED                            26
COLLECTED                         13
RELEASED                           8
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-evidence
mnemonic: FCUEV
key: [EVIDENCE_ID]
id-pattern: [^FEX-]
dated-by: business_date
audit: every-view
fields:
  - {name: EVIDENCE_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: EVIDENCE_TYPE, type: text, presence: required, enum: [DOCUMENT, STATEMENT, TRANSACTION_EXTRACT, SCREENSHOT, DEVICE_IMAGE]}
  - {name: DESCRIPTION, type: text, presence: required, mask: redact}
```"""),
     ]},
    {"title": 'Decision and report',
     "parts": [
         ('ui', """`FCUDC <id>` shows maker and checker; `FCURG <id>` the report with its deadline and filing state. `verify` fails if a checker equals a maker.

The `fcu-decision` record page (example `FCUDC FDC-000036`) shows: Decision type, Maker id, Checker id, Decision status, Rationale. The `fcu-regulator-report` record page (example `FCURG FRG-000013`) shows: Regulator, Report type, Jurisdiction, Due date, Filed on."""),
         ('cli', """```
python tools/drishti.py fcu verify --only fcu-decision
python tools/drishti.py fcu tally fcu-regulator-report --by STATUS
```

Printed:

```
$ python tools/drishti.py fcu verify --only fcu-decision
fcu-decision: 42 rows checked

$ python tools/drishti.py fcu tally fcu-regulator-report --by STATUS
FILED                              6
DRAFT                              5
ACKNOWLEDGED                       4
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: fcu-decision
mnemonic: FCUDC
key: [DECISION_ID]
id-pattern: [^FDC-]
dated-by: business_date
audit: every-view
fields:
  - {name: DECISION_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: DECISION_TYPE, type: text, presence: required, enum: [ESCALATE, FILE_REGULATOR_REPORT, CLOSE]}
  - {name: MAKER_ID, type: text, presence: required}
  - {name: RATIONALE, type: text, presence: optional, mask: redact}
---
kind: fcu-regulator-report
mnemonic: FCURG
key: [REPORT_ID]
id-pattern: [^FRG-]
dated-by: business_date
audit: every-view
fields:
  - {name: REPORT_ID, type: id, presence: required}
  - {name: INVESTIGATION_ID, type: id, presence: required, link: fcu-investigation}
  - {name: REGULATOR, type: text, presence: required}
  - {name: REPORT_TYPE, type: text, presence: required, enum: [SAR, STR, FRAUD_NOTICE, SANCTIONS_BREACH]}
```"""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `FCUTYP` (matters by type and status); `FCULNK` (links by type); `FCUREP` (regulator reports by type and status). The BI models are "Matter board", "Subjects and links", "Workflow" (`tables/fcu/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py fcu tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  matters-by-type:
    title: Matters by type and status
    word: FCUTYP
    source: bi.fcu_fcu_investigation
    views:
    - id: matters-by-type-default
      rows: [INVESTIGATION_TYPE]
      columns: [STATUS]
      values:
      - {measure: Matters, as: Matters}
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/fcu/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Install `aml` and `fraud` and open the originating case or alert from a matter's `SOURCE_REF`; bind your case-management export to `fcu-investigation`."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
