<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# compliance_controls: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/compliance_controls/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `compliance`. **Lake tables:** `compliance.cc-obligation`, `compliance.cc-control`, `compliance.cc-test`, `compliance.cc-finding`, `compliance.cc-attestation`, `compliance.cc-evidence`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## cc-obligation (key OBLIGATION_ID; id `OBG-<...>`; dated snapshot)

A regulatory or policy obligation with its source, jurisdiction, owner and category. One row per obligation per business date, keyed by OBLIGATION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| OBLIGATION_ID | id | R | Obligation id: OBG- and a number |
| TITLE | text | R | What is required |
| SOURCE_REGULATION | text | R | The regulation or policy it comes from (invented in the sample) |
| JURISDICTION | code | R | US, CA, GB or EU (one of `US`, `CA`, `GB`, `EU`) |
| CATEGORY | code | R | CONDUCT, PRIVACY, FINANCIAL_CRIME, PRUDENTIAL or REPORTING (one of `CONDUCT`, `PRIVACY`, `FINANCIAL_CRIME`, `PRUDENTIAL`, `REPORTING`) |
| OWNER_ID | text | R | The accountable owner |
| EFFECTIVE_DATE | date | R | Date it takes or took effect |
| STATUS | code | R | IN_FORCE, PENDING or REPEALED (one of `IN_FORCE`, `PENDING`, `REPEALED`) |

## cc-control (key CONTROL_ID; id `CTL-<...>`; dated snapshot)

A control that meets an obligation, with its type, frequency, owner, automation and the risk level as assessed. One row per control per business date, keyed by CONTROL_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CONTROL_ID | id | R | Control id: CTL- and a number |
| TITLE | text | R | What the control does |
| OBLIGATION_ID | id | R | The obligation it meets (link to `cc-obligation`) |
| CONTROL_TYPE | code | R | PREVENTIVE, DETECTIVE or CORRECTIVE (one of `PREVENTIVE`, `DETECTIVE`, `CORRECTIVE`) |
| FREQUENCY | code | R | DAILY, WEEKLY, MONTHLY, QUARTERLY or ANNUAL (one of `DAILY`, `WEEKLY`, `MONTHLY`, `QUARTERLY`, `ANNUAL`) |
| OWNER_ID | text | R | The control owner |
| AUTOMATION | code | R | MANUAL, AUTOMATED or HYBRID (one of `MANUAL`, `AUTOMATED`, `HYBRID`) |
| RISK_LEVEL | code | R | LOW, MEDIUM or HIGH as the risk assessment supplied it; never assessed here (one of `LOW`, `MEDIUM`, `HIGH`) |
| STATUS | code | R | ACTIVE or RETIRED (one of `ACTIVE`, `RETIRED`) |

## cc-test (key TEST_ID; id `TST-<...>`; business_date)

A test of a control with its result, sample and exceptions; the reviewer is a different person from the tester. One row per control test per business date, keyed by TEST_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TEST_ID | id | R | Test id: TST- and a number |
| CONTROL_ID | id | R | The control tested (link to `cc-control`) |
| TEST_DATE | date | R | Date tested |
| TESTER_ID | text | R | Who tested |
| RESULT | code | R | PASS, PASS_WITH_EXCEPTIONS, FAIL or NOT_TESTED (one of `PASS`, `PASS_WITH_EXCEPTIONS`, `FAIL`, `NOT_TESTED`) |
| SAMPLE_SIZE | integer | R | Items sampled |
| EXCEPTIONS_FOUND | integer | R | Exceptions in the sample |
| REVIEWER_ID | text | O | The second person who reviewed the test (four eyes) |

Rules checked by `verify`: four eyes: the reviewer must differ from the tester.

## cc-finding (key FINDING_ID; id `FND-<...>`; business_date)

A weakness found in a control test, with severity, owner, due date and remediation status. One row per finding per business date, keyed by FINDING_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| FINDING_ID | id | R | Finding id: FND- and a number |
| CONTROL_ID | id | R | The control (link to `cc-control`) |
| TEST_ID | id | R | The test that found it (link to `cc-test`) |
| RAISED_ON | date | R | Date raised |
| SEVERITY | code | R | LOW, MEDIUM or HIGH as the tester assessed it (one of `LOW`, `MEDIUM`, `HIGH`) |
| STATUS | code | R | OPEN, REMEDIATING, CLOSED or RISK_ACCEPTED (one of `OPEN`, `REMEDIATING`, `CLOSED`, `RISK_ACCEPTED`) |
| OWNER_ID | text | R | Who remediates it |
| DUE_DATE | date | R | Date remediation is due |
| CLOSED_ON | date | O | Date closed |
| DESCRIPTION | text | R | What was found (invented in the sample) |

Rules checked by `verify`: a finding closes after it is raised.

## cc-attestation (key ATTESTATION_ID; id `ATT-<...>`; business_date)

An owner's statement that a control worked for a period, and whether it was accepted. One row per attestation per business date, keyed by ATTESTATION_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ATTESTATION_ID | id | R | Attestation id: ATT- and a number |
| CONTROL_ID | id | R | The control (link to `cc-control`) |
| ATTESTER_ID | text | R | The owner who attests |
| PERIOD | text | R | The period attested, for example 2026-Q4 |
| ATTESTED_ON | date | R | Date attested |
| STATEMENT | code | R | EFFECTIVE, EFFECTIVE_WITH_EXCEPTIONS or NOT_EFFECTIVE (one of `EFFECTIVE`, `EFFECTIVE_WITH_EXCEPTIONS`, `NOT_EFFECTIVE`) |
| STATUS | code | R | SUBMITTED, ACCEPTED or REJECTED (one of `SUBMITTED`, `ACCEPTED`, `REJECTED`) |
| ACCEPTED_BY | text | R | The second person who accepted or rejected it (four eyes) |

Rules checked by `verify`: four eyes: the acceptor must differ from the attester.

## cc-evidence (key EVIDENCE_ID; id `EVD-<...>`; business_date)

A reference to the evidence of a test: its type, storage reference and hash (the item itself is not in the lake). One row per control evidence per business date, keyed by EVIDENCE_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EVIDENCE_ID | id | R | Evidence id: EVD- and a number |
| CONTROL_ID | id | R | The control (link to `cc-control`) |
| TEST_ID | id | R | The test the evidence belongs to (link to `cc-test`) |
| EVIDENCE_TYPE | code | R | REPORT, SCREENSHOT, LOG_EXTRACT or SIGNED_FORM (one of `REPORT`, `SCREENSHOT`, `LOG_EXTRACT`, `SIGNED_FORM`) |
| STORAGE_REF | text | R | Where the item is kept (a reference, never the content) |
| SHA256 | text | R | SHA-256 of the item, so tampering shows |
| COLLECTED_ON | date | R | Date collected |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: RISK_LEVEL, RESULT, SEVERITY and STATEMENT are the assessors' own; the module never assesses a control, scores a risk or concludes on compliance.

## Joins to other modules

- A control can name an `aml` or `fcu` function in its title or a site-added column; the module holds no hard link to them.
- `OWNER_ID` and the other person ids are the site's user ids.

## Sources and refresh

No public source. A site loads its obligation register, control library, test results, attestations, findings and evidence register, one JSONL file per table and business date.

## Loading

The generator writes `<test-data folder>/compliance/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/compliance/<kind>/`. `python tools/drishti.py compliance_controls build --lake <folder>` loads the Delta tables `compliance.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `compliance_controls_store` serves them. Tested with the demo connector off. Example line (`cc-obligation`, from the shipped data):

```json
{"OBLIGATION_ID":"OBG-0001","TITLE":"Synthetic obligation 01: regulatory reporting","SOURCE_REGULATION":"Synthetic Act 2, section 49","JURISDICTION":"GB","CATEGORY":"PRIVACY","OWNER_ID":"CMP-OWN-06","EFFECTIVE_DATE":"2025-06-01","STATUS":"IN_FORCE","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| cc-obligation | 30 | 2 (2026-11-23 to 2026-12-06) |
| cc-control | 60 | 2 (2026-11-23 to 2026-12-06) |
| cc-test | 53 | 14 (2026-11-23 to 2026-12-06) |
| cc-finding | 14 | 10 (2026-11-26 to 2026-12-05) |
| cc-attestation | 22 | 11 (2026-11-24 to 2026-12-06) |
| cc-evidence | 38 | 14 (2026-11-23 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
