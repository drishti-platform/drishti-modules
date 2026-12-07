<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fcu: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/fcu/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `fcu`. **Lake tables:** `fcu.fcu-investigation`, `fcu.fcu-subject`, `fcu.fcu-entity-link`, `fcu.fcu-evidence`, `fcu.fcu-task`, `fcu.fcu-decision`, `fcu.fcu-regulator-report`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## fcu-investigation (key INVESTIGATION_ID; id `FIV-<...>`; dated snapshot; every view audited)

A financial-crime investigation with its type, lead, priority and outcome; it may start from an AML case or a fraud alert. One row per investigation per business date, keyed by INVESTIGATION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| INVESTIGATION_ID | id | R | Investigation id: FIV- and a number |
| TITLE | text | R | Short title of the matter |
| INVESTIGATION_TYPE | code | R | FRAUD, MONEY_LAUNDERING, SANCTIONS_EVASION, BRIBERY, INSIDER or CYBER_ENABLED (one of `FRAUD`, `MONEY_LAUNDERING`, `SANCTIONS_EVASION`, `BRIBERY`, `INSIDER`, `CYBER_ENABLED`) |
| STATUS | code | R | INTAKE, ACTIVE, ON_HOLD or CLOSED (one of `INTAKE`, `ACTIVE`, `ON_HOLD`, `CLOSED`) |
| PRIORITY | code | R | LOW, MEDIUM, HIGH or URGENT (one of `LOW`, `MEDIUM`, `HIGH`, `URGENT`) |
| REGION | code | R | Region of the matter (the row-rule field) (one of `NA`, `EMEA`, `APAC`, `LATAM`) |
| OPENED_ON | date | R | Date opened |
| LEAD_ID | text | R | The lead investigator |
| SOURCE_REF | text | O | The AML case or fraud alert the matter came from (a supplied id) |
| ESTIMATED_LOSS_USD | amount(USD) | O | Estimated loss in US dollars as the investigator supplied it; never modelled here |
| CLOSED_ON | date | O | Date closed |
| OUTCOME | code | O | NO_FURTHER_ACTION, REFERRED_TO_AUTHORITY, CUSTOMER_EXITED or CONTROL_IMPROVED (one of `NO_FURTHER_ACTION`, `REFERRED_TO_AUTHORITY`, `CUSTOMER_EXITED`, `CONTROL_IMPROVED`) |

Rules checked by `verify`: a matter closes after it opens.

## fcu-subject (key SUBJECT_ID; id `FSB-<...>`; business_date; every view audited)

A person, entity, account or device involved in an investigation, with its role. One row per subject per business date, keyed by SUBJECT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SUBJECT_ID | id | R | Subject id: FSB- and a number |
| INVESTIGATION_ID | id | R | The investigation (link to `fcu-investigation`) |
| SUBJECT_TYPE | code | R | PERSON, ENTITY, ACCOUNT or DEVICE (one of `PERSON`, `ENTITY`, `ACCOUNT`, `DEVICE`) |
| DISPLAY_NAME | text | R | Name or label (invented in the sample) (personal, masked by default (redact)) |
| ROLE | code | R | SUBJECT, WITNESS, VICTIM or ASSOCIATE (one of `SUBJECT`, `WITNESS`, `VICTIM`, `ASSOCIATE`) |
| IDENTIFIER_TYPE | code | R | NATIONAL_ID, LEI, ACCOUNT or DEVICE_ID (one of `NATIONAL_ID`, `LEI`, `ACCOUNT`, `DEVICE_ID`) |
| IDENTIFIER_VALUE | text | R | The identifier (hashed in the sample; masked for readers) (personal, masked by default (hash)) |
| PARTY_REF | id | O | Link to the reference_data party (optional module) |

## fcu-entity-link (key LINK_ID; id `FLK-<...>`; business_date; every view audited)

A supplied link between two subjects (owns, pays, shares a device ...), the edge of the link graph. One row per entity link per business date, keyed by LINK_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LINK_ID | id | R | Link id: FLK- and a number |
| INVESTIGATION_ID | id | R | The investigation the link was drawn in (link to `fcu-investigation`) |
| FROM_SUBJECT_ID | id | R | The subject the link starts at (link to `fcu-subject`) |
| TO_SUBJECT_ID | id | R | The subject the link ends at (link to `fcu-subject`) |
| LINK_TYPE | code | R | OWNS, DIRECTOR_OF, PAID, SHARES_DEVICE, SHARES_ADDRESS or RELATED_TO (one of `OWNS`, `DIRECTOR_OF`, `PAID`, `SHARES_DEVICE`, `SHARES_ADDRESS`, `RELATED_TO`) |
| STRENGTH | amount | R | Strength 0 to 1 as the analyst or the source supplied it; never computed here |
| BASIS | text | R | Where the link comes from |

Rules checked by `verify`: a link joins two different subjects.

## fcu-evidence (key EVIDENCE_ID; id `FEX-<...>`; business_date; every view audited)

An item of evidence with its hash, custodian and storage reference (the item itself is not in the lake). One row per evidence item per business date, keyed by EVIDENCE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EVIDENCE_ID | id | R | Evidence id: FEX- and a number |
| INVESTIGATION_ID | id | R | The investigation (link to `fcu-investigation`) |
| EVIDENCE_TYPE | code | R | DOCUMENT, STATEMENT, TRANSACTION_EXTRACT, SCREENSHOT or DEVICE_IMAGE (one of `DOCUMENT`, `STATEMENT`, `TRANSACTION_EXTRACT`, `SCREENSHOT`, `DEVICE_IMAGE`) |
| DESCRIPTION | text | R | What the item is (invented in the sample) (personal, masked by default (redact)) |
| COLLECTED_AT | timestamp | R | When it was collected (UTC) |
| COLLECTED_BY | text | R | Who collected it |
| CUSTODIAN | text | R | Who holds it now |
| SHA256 | text | R | SHA-256 of the item, so tampering shows |
| STORAGE_REF | text | R | Where the item is kept (a reference, never the content) |
| STATUS | code | R | COLLECTED, SEALED or RELEASED (one of `COLLECTED`, `SEALED`, `RELEASED`) |

## fcu-task (key TASK_ID; id `FTK-<...>`; business_date)

A work item of an investigation with its assignee and due date. One row per investigation task per business date, keyed by TASK_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TASK_ID | id | R | Task id: FTK- and a number |
| INVESTIGATION_ID | id | R | The investigation (link to `fcu-investigation`) |
| TITLE | text | R | What is to be done |
| ASSIGNEE_ID | text | R | Who does it |
| DUE_DATE | date | R | Due date |
| STATUS | code | R | TODO, DOING or DONE (one of `TODO`, `DOING`, `DONE`) |

## fcu-decision (key DECISION_ID; id `FDC-<...>`; business_date; every view audited)

A decision on an investigation made by one person and checked by another (four eyes). One row per investigation decision per business date, keyed by DECISION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| DECISION_ID | id | R | Decision id: FDC- and a number |
| INVESTIGATION_ID | id | R | The investigation (link to `fcu-investigation`) |
| DECISION_TYPE | code | R | ESCALATE, FILE_REGULATOR_REPORT or CLOSE (one of `ESCALATE`, `FILE_REGULATOR_REPORT`, `CLOSE`) |
| MAKER_ID | text | R | Who made the decision |
| MADE_AT | timestamp | R | When (UTC) |
| CHECKER_ID | text | O | The second person who checked it |
| CHECKED_AT | timestamp | O | When it was checked (UTC) |
| DECISION_STATUS | code | R | PENDING_CHECK, APPROVED or REJECTED (one of `PENDING_CHECK`, `APPROVED`, `REJECTED`) |
| RATIONALE | text | O | Free-text reason (invented in the sample) (personal, masked by default (redact)) |

Rules checked by `verify`: four eyes: the checker must differ from the maker; a decision is checked after it is made; an approved or rejected decision names its checker.

## fcu-regulator-report (key REPORT_ID; id `FRG-<...>`; business_date; every view audited)

A report to a regulator or authority with its due date, filing state and the reference returned. One row per regulator report per business date, keyed by REPORT_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| REPORT_ID | id | R | Report id: FRG- and a number |
| INVESTIGATION_ID | id | R | The investigation (link to `fcu-investigation`) |
| REGULATOR | text | R | The receiving unit |
| REPORT_TYPE | code | R | SAR, STR, FRAUD_NOTICE or SANCTIONS_BREACH (one of `SAR`, `STR`, `FRAUD_NOTICE`, `SANCTIONS_BREACH`) |
| JURISDICTION | code | R | Country whose authority receives it |
| DUE_DATE | date | R | Date the filing is due |
| FILED_ON | date | O | Date filed |
| STATUS | code | R | DRAFT, PENDING_APPROVAL, FILED or ACKNOWLEDGED (one of `DRAFT`, `PENDING_APPROVAL`, `FILED`, `ACKNOWLEDGED`) |
| PREPARER_ID | text | R | Who prepared it |
| APPROVER_ID | text | O | Who approved it (a different person) |
| REGULATOR_REF | text | O | The reference the regulator returned |

Rules checked by `verify`: four eyes: the approver must differ from the preparer.

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: STRENGTH of a link and ESTIMATED_LOSS_USD are supplied by the analysts; the module never infers links, scores a subject or estimates a loss.

## Joins to other modules

- `fcu-investigation.SOURCE_REF` holds the id of the originating `aml-case` or `fraud-alert` (supplied; the join works when those modules are installed).
- `fcu-subject.PARTY_REF` joins to the `party` kind of `reference_data`; a subject's `IDENTIFIER_VALUE` joins to a `watchlists` identifier by exact key.
- Links form the graph: `FROM_SUBJECT_ID` and `TO_SUBJECT_ID` are ids of `fcu-subject`, shown by the framework's entity-link view.

## Sources and refresh

No public source. A site loads its case-management export (investigations, subjects, links, tasks, decisions, reports) and its evidence register, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/fcu/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/fcu/<kind>/`. `python tools/drishti.py fcu build --lake <folder>` loads the Delta tables `fcu.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `fcu_store` serves them. Tested with the demo connector off. Example line (`fcu-investigation`, from the shipped data):

```json
{"INVESTIGATION_ID":"FIV-00016","TITLE":"Synthetic matter 016","INVESTIGATION_TYPE":"INSIDER","STATUS":"ACTIVE","PRIORITY":"MEDIUM","REGION":"NA","OPENED_ON":"2026-11-23","LEAD_ID":"FCU-INV-06","SOURCE_REF":"ACS-000022","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| fcu-investigation | 18 | 12 (2026-11-23 to 2026-12-06) |
| fcu-subject | 62 | 12 (2026-11-23 to 2026-12-06) |
| fcu-entity-link | 57 | 12 (2026-11-23 to 2026-12-06) |
| fcu-evidence | 47 | 13 (2026-11-23 to 2026-12-06) |
| fcu-task | 38 | 13 (2026-11-24 to 2026-12-06) |
| fcu-decision | 42 | 13 (2026-11-24 to 2026-12-06) |
| fcu-regulator-report | 15 | 10 (2026-11-25 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
