<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# compliance_controls: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.compliance]
root = ${site.dir}/lakes/compliance
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `compliance_controls`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add compliance_controls-0.1.0.dmod --reason "add compliance_controls"
python tools/drishti.py module list
```

`aml`, `fcu` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, compliance_controls, Roles); each entitled user switches the module on. The Drishti Compliance lens and Home then appear.

## 4. Load the data

The module ships synthetic data (cc-obligation 30; cc-control 60; cc-test 53; cc-finding 14; cc-attestation 22; cc-evidence 38). Load it into the lake as Delta:

```
python tools/drishti.py compliance_controls verify
python tools/drishti.py compliance_controls build --lake <lake folder>
python tools/drishti.py compliance_controls build --lake compliance --only cc-obligation --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/compliance_controls/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Compliance lens or type `module compliance_controls`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Control library", "Testing review", "Findings and attestations" (`bi/tables/compliance/`); pivot presets `CMPTSP`, `CMPFNP`, `CMPCTP`.

**From obligation to evidence.** `CMPOB <id>` shows an obligation and its owner; `CMPCT <id>` a control with its type, frequency, automation and risk level as assessed; `CMPTS <id>` a test with result, sample and reviewer; `CMPFN <id>` a finding with severity, owner, due date and status; `CMPAT <id>` an attestation; `CMPEV <id>` an evidence reference with its hash.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|

No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default.

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    # no redact entries: no personal field
    roles:
      compliance-reader:
        kinds: [cc-obligation, cc-control, cc-test, cc-finding, cc-attestation, cc-evidence]
      compliance-owner:
        kinds: [cc-obligation, cc-control, cc-test, cc-finding, cc-attestation, cc-evidence]
        rows:
          cc-control: "OWNER_ID = $user.name"
          cc-finding: "OWNER_ID = $user.name"
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Four eyes.** A test records its tester and a different reviewer, and an attestation its attester and a different acceptor; `verify` rejects the same person twice. Enforcing it at the moment of the action through the framework's Approvals queue is **planned**.

## 7. Screens it adds

| Screen | State |
|---|---|
| Compliance controls Home (`home:compliance_controls`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"compliance.cc-obligation not found for date ...": the lake is not bound or has no snapshot on or before that date: run `compliance_controls verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `CMPOB <id>` | obligation | `CMPOB OBG-0001` |
| `CMPCT <id>` | control | `CMPCT CTL-0001` |
| `CMPTS <id>` | control test | `CMPTS TST-00020` |
| `CMPFN <id>` | finding | `CMPFN FND-00005` |
| `CMPAT <id>` | attestation | `CMPAT ATT-00010` |
| `CMPEV <id>` | control evidence | `CMPEV EVD-00012` |
| `CMPTSP` | pivot preset: tests by result | `CMPTSP BY RESULT` |
| `CMPFNP` | pivot preset: findings by severity and status | `CMPFNP BY SEVERITY` |
| `CMPCTP` | pivot preset: controls by type and risk level | `CMPCTP BY CONTROL_TYPE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd CMPOB --filter "OBLIGATION_ID=OBG-0001"`; `python tools/drishti.py cmd CMPCT --filter "CONTROL_ID=CTL-0001"`; `python tools/drishti.py cmd CMPTS --filter "TEST_ID=TST-00020"`.

**CLI group `compliance_controls`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py compliance_controls kinds
python tools/drishti.py compliance_controls lookup cc-obligation OBG-0001 --json
python tools/drishti.py compliance_controls build --lake <folder>
python tools/drishti.py compliance_controls verify --only cc-obligation
python tools/drishti.py compliance_controls tally cc-test --by RESULT
```

**Calc functions** (the module's Java `FunctionProvider`, `java/compliance_controls/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `cc_exception_rate` | `exceptions, sample` | exceptions over sample, as a fraction; null when the sample is zero or either is missing | `cc_exception_rate(EXCEPTIONS_FOUND, SAMPLE_SIZE)` | `cc_exception_rate(3, 60) = 0.05` |
| `cc_days_overdue` | `due_date, as_of_date` | whole days past a due date: as-of date minus due date, 0 when not yet due; null when either is missing or not a date | `cc_days_overdue(DUE_DATE, TODAY)` | `cc_days_overdue('2026-03-01', '2026-03-11') = 10` |
| `cc_hash_matches` | `stored_sha256, supplied_sha256` | true when two hex digests are equal (case-insensitive, blanks trimmed), compared in constant time; null when either is missing or blank | `cc_hash_matches(SHA256, CHECK_SHA256)` | `cc_hash_matches('ABCDEF0123', 'abcdef0123') = true` |

<!-- commands:end -->

**Rachana:** its functions are the calc functions above; controls join to obligations: `join cc-control to cc-obligation on OBLIGATION_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/compliance_controls/api/cc-obligation/{id}      ->  /api/v1/views/cc-obligation/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `compliance_control_view` | a control with its tests, findings and attestations | `cc-control`, `cc-test`, `cc-finding`, `cc-attestation` |
| `compliance_obligations` | obligations and the controls that meet them | `cc-obligation`, `cc-control` |
| `compliance_evidence` | evidence references of a test | `cc-evidence` |

## Landing page

`module.yaml` carries `landing: home:compliance_controls`. UI: pick `compliance_controls` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module compliance_controls`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module compliance_controls` says why. The framework reads `landing:` and checks it (conformance C17).
