<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# fcu: guide

> Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.fcu]
root = ${site.dir}/lakes/fcu
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `fcu`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add fcu-0.1.0.dmod --reason "add fcu"
python tools/drishti.py module list
```

`aml`, `fraud`, `reference_data`, `watchlists` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, fcu, Roles); each entitled user switches the module on. The Drishti FCU lens and Home then appear.

## 4. Load the data

The module ships synthetic data (fcu-investigation 18; fcu-subject 62; fcu-entity-link 57; fcu-evidence 47; fcu-task 38; fcu-decision 42; fcu-regulator-report 15). Load it into the lake as Delta:

```
python tools/drishti.py fcu verify
python tools/drishti.py fcu build --lake <lake folder>
python tools/drishti.py fcu build --lake fcu --only fcu-investigation --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/fcu/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

Names, identifiers, evidence descriptions and rationales are masked for every reader without the `raw` permission; the evidence item itself is never in the lake, only its hash and storage reference.

## 5. Use it

**In the UI.** Switch to the Drishti FCU lens or type `module fcu`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Matter board", "Subjects and links", "Workflow" (`tables/fcu/`); pivot presets `FCUTYP`, `FCULNK`, `FCUREP`.

**Following a matter.** `FCUIN <id>` shows the matter, lead, priority and source; `FCUSB` its subjects with their roles; `FCULK` the links between subjects (the framework's entity-link view draws them); `FCUEV` the evidence register with hashes and custody; `FCUDC` the decisions with maker and checker; `FCURG` the reports, their deadline and the regulator's reference. A matter's rows follow your region row rule.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `fcu-subject` | `DISPLAY_NAME` (redact), `IDENTIFIER_VALUE` (hash) |
| `fcu-evidence` | `DESCRIPTION` (redact) |
| `fcu-decision` | `RATIONALE` (redact) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [DESCRIPTION, DISPLAY_NAME, IDENTIFIER_VALUE, RATIONALE]
    roles:
      fcu-investigator:
        kinds: [fcu-investigation, fcu-subject, fcu-entity-link, fcu-evidence, fcu-task, fcu-decision, fcu-regulator-report]
        rows:
          fcu-investigation: "REGION in $user.regions"
      fcu-head:
        kinds: [fcu-investigation, fcu-subject, fcu-entity-link, fcu-evidence, fcu-task, fcu-decision, fcu-regulator-report]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Audit of views.** The contracts of `fcu-investigation`, `fcu-subject`, `fcu-entity-link`, `fcu-evidence`, `fcu-decision`, `fcu-regulator-report` carry `audit: every-view`: a record page, a search hit or a pivot cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. The lines are written in the background; when the audit store falls far behind, reads wait for it instead of skipping the line. Only a crash, or a shutdown that cannot write the last lines within 10 seconds, can lose lines still queued. The module adds no audit store of its own.

**Four eyes.** A decision records its maker and a different checker, and a regulator report its preparer and a different approver; `verify` rejects the same person twice. Enforcing the second approval at the moment of decision through the framework's Approvals queue is **planned**.

## 7. Screens it adds

| Screen | State |
|---|---|
| Financial crime unit Home (`home:fcu`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"fcu.fcu-investigation not found for date ...": the lake is not bound or has no snapshot on or before that date: run `fcu verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `FCUIN <id>` | investigation | `FCUIN FIV-00016` |
| `FCUSB <id>` | subject | `FCUSB FSB-000050` |
| `FCULK <id>` | entity link | `FCULK FLK-000047` |
| `FCUEV <id>` | evidence item | `FCUEV FEX-000040` |
| `FCUTK <id>` | investigation task | `FCUTK FTK-000034` |
| `FCUDC <id>` | investigation decision | `FCUDC FDC-000036` |
| `FCURG <id>` | regulator report | `FCURG FRG-000013` |
| `FCUTYP` | pivot preset: matters by type and status | `FCUTYP BY INVESTIGATION_TYPE` |
| `FCULNK` | pivot preset: links by type | `FCULNK BY LINK_TYPE` |
| `FCUREP` | pivot preset: reports by type and status | `FCUREP BY REPORT_TYPE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd FCUIN --filter "INVESTIGATION_ID=FIV-00016"`; `python tools/drishti.py cmd FCUSB --filter "SUBJECT_ID=FSB-000050"`; `python tools/drishti.py cmd FCULK --filter "LINK_ID=FLK-000047"`.

**CLI group `fcu`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py fcu kinds
python tools/drishti.py fcu lookup fcu-investigation FIV-00016 --json
python tools/drishti.py fcu build --lake <folder>
python tools/drishti.py fcu verify --only fcu-investigation
python tools/drishti.py fcu tally fcu-investigation --by INVESTIGATION_TYPE --sum ESTIMATED_LOSS_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/fcu/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `fcu_days_to_due` | `due_date, as_of_date` | whole days until a due date: due date minus as-of date (negative when past); null when either is missing or not a date | `fcu_days_to_due(DUE_DATE, TODAY)` | `fcu_days_to_due('2026-03-31', '2026-03-01') = 30` |
| `fcu_open_age_days` | `opened_on, as_of_date` | whole days a matter has been open: as-of date minus opening date; null when either is missing or not a date | `fcu_open_age_days(OPENED_ON, TODAY)` | `fcu_open_age_days('2026-01-01', '2026-02-01') = 31` |
| `fcu_hash_matches` | `stored_sha256, supplied_sha256` | true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank | `fcu_hash_matches(SHA256, CHECK_SHA256)` | `fcu_hash_matches('ABCDEF0123', 'abcdef0123') = true` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; subjects join to reference_data parties: `join fcu-subject to reference_data.party on PARTY_REF`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/fcu/api/fcu-investigation/{id}      ->  /api/v1/views/fcu-investigation/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `fcu_matter_view` | a matter with its subjects, tasks and decisions (masked) | `fcu-investigation`, `fcu-subject`, `fcu-task`, `fcu-decision` |
| `fcu_link_graph` | the supplied links around a subject | `fcu-subject`, `fcu-entity-link` |
| `fcu_report_status` | regulator reports and their deadlines | `fcu-regulator-report` |

## Landing page

`module.yaml` carries `landing: home:fcu`. UI: pick `fcu` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module fcu`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module fcu` says why. The framework reads `landing:` and checks it (conformance C17).
