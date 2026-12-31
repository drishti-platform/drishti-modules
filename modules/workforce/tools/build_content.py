# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The specification of the workforce module's generated content (tools/contentgen.py of this repository): one entry per file, the text after the
licence header or ``Dump`` (comment lines, data, line width). Change an entry, then run ``python modules/workforce/tools/build_content.py``;
``--check`` lists every file that differs from this specification."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
from contentgen import Bare, Dump, run  # noqa: E402

SPEC = {"id": "workforce", "files": {
    'tables/workforce/workforce.model.yaml': '''rachana: 3
model: workforce
version: 1.0.0
title: Workforce
description: "Sums and counts of the supplied figures of workforce. Nothing is priced or modelled."
tags: [workforce]
tables:
  org_unit: { table: bi.workforce_org_unit, role: fact }
  headcount: { table: bi.workforce_headcount, role: fact }
  movement: { table: bi.workforce_movement, role: fact }
  absence: { table: bi.workforce_absence, role: fact }
  pay_band: { table: bi.workforce_pay_band, role: fact }
measures:
  Organisation unit · Units: { expr: "count(org_unit)" }
  Headcount · Headcount: { expr: "count(headcount)" }
  Headcount · FTE: { expr: "sum(headcount.FTE)", format: price2 }
  Movement · Movements: { expr: "count(movement)" }
  Absence · Absence days: { expr: "sum(absence.DAYS)", format: price2 }
  Absence · Absences: { expr: "count(absence)" }
  Pay band · Bands: { expr: "count(pay_band)" }
''',
    'tables/workforce/workforce_absence.table.yaml': '''rachana: 3
table: bi.workforce_absence
version: 1.0.0
title: "Workforce: Absence"
description: "A period of absence (coarse type only, no medical detail)."
endorsement: draft
tags: [workforce, absence]
from: { kind: absence }
columns:
  AB_ID: { path: "$.AB_ID", type: string }
  EMPLOYEE_KEY: { path: "$.EMPLOYEE_KEY", type: string }
  ABSENCE_TYPE: { path: "$.ABSENCE_TYPE", type: string }
  START_DATE: { path: "$.START_DATE", type: date }
  END_DATE: { path: "$.END_DATE", type: date }
  DAYS: { path: "$.DAYS", type: decimal, format: amount2 }
  ORG_UNIT_ID: { path: "$.ORG_UNIT_ID", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/workforce/workforce_headcount.table.yaml': '''rachana: 3
table: bi.workforce_headcount
version: 1.0.0
title: "Workforce: Headcount"
description: "One person (pseudonymous) on one month end."
endorsement: draft
tags: [workforce, headcount]
from: { kind: headcount }
columns:
  HC_ID: { path: "$.HC_ID", type: string }
  EMPLOYEE_KEY: { path: "$.EMPLOYEE_KEY", type: string }
  ORG_UNIT_ID: { path: "$.ORG_UNIT_ID", type: string }
  JOB_FAMILY: { path: "$.JOB_FAMILY", type: string }
  GRADE: { path: "$.GRADE", type: string }
  PAY_BAND_ID: { path: "$.PAY_BAND_ID", type: string }
  EMPLOYMENT_TYPE: { path: "$.EMPLOYMENT_TYPE", type: string }
  FTE: { path: "$.FTE", type: decimal, format: amount2 }
  WORK_COUNTRY_ISO2: { path: "$.WORK_COUNTRY_ISO2", type: string }
  WORK_ADMIN1_ISO: { path: "$.WORK_ADMIN1_ISO", type: string }
  AGE_BAND: { path: "$.AGE_BAND", type: string }
  TENURE_YEARS: { path: "$.TENURE_YEARS", type: decimal, format: amount2 }
  START_DATE: { path: "$.START_DATE", type: date }
  MANAGER_KEY: { path: "$.MANAGER_KEY", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/workforce/workforce_movement.table.yaml': '''rachana: 3
table: bi.workforce_movement
version: 1.0.0
title: "Workforce: Movement"
description: "A join, leave, transfer or promotion."
endorsement: draft
tags: [workforce, movement]
from: { kind: movement }
columns:
  MV_ID: { path: "$.MV_ID", type: string }
  EMPLOYEE_KEY: { path: "$.EMPLOYEE_KEY", type: string }
  MOVEMENT_TYPE: { path: "$.MOVEMENT_TYPE", type: string }
  EVENT_DATE: { path: "$.EVENT_DATE", type: date }
  FROM_UNIT_ID: { path: "$.FROM_UNIT_ID", type: string }
  TO_UNIT_ID: { path: "$.TO_UNIT_ID", type: string }
  LEAVE_REASON: { path: "$.LEAVE_REASON", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/workforce/workforce_org_unit.table.yaml': '''rachana: 3
table: bi.workforce_org_unit
version: 1.0.0
title: "Workforce: Organisation unit"
description: "A unit of the organisation tree."
endorsement: draft
tags: [workforce, org-unit]
from: { kind: org-unit }
columns:
  ORG_UNIT_ID: { path: "$.ORG_UNIT_ID", type: string }
  NAME: { path: "$.NAME", type: string }
  PARENT_UNIT_ID: { path: "$.PARENT_UNIT_ID", type: string }
  LEVEL_NO: { path: "$.LEVEL_NO", type: integer }
  LEGAL_ENTITY_ID: { path: "$.LEGAL_ENTITY_ID", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  COST_CENTRE: { path: "$.COST_CENTRE", type: string }
  VALID_FROM: { path: "$.VALID_FROM", type: date }
  VALID_TO: { path: "$.VALID_TO", type: date }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/workforce/workforce_pay_band.table.yaml': '''rachana: 3
table: bi.workforce_pay_band
version: 1.0.0
title: "Workforce: Pay band"
description: "A pay band limits table (policy, not a person pay)."
endorsement: draft
tags: [workforce, pay-band]
from: { kind: pay-band }
columns:
  PAY_BAND_ID: { path: "$.PAY_BAND_ID", type: string }
  GRADE: { path: "$.GRADE", type: string }
  BAND_MIN: { path: "$.BAND_MIN", type: decimal, format: amount2 }
  BAND_MAX: { path: "$.BAND_MAX", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'console/plugin.yaml': '''# The module's pages: a Sutra page per function, under /m/workforce/. The landing page is the module's Home (module.yaml landing).
format: 2
module: workforce
title: Workforce
routes:
- id: wfou
  path: /workforce/org-unit/{id}
  sutra: workforce/org-unit
  function: WFOU
  title: Organisation unit
- id: wfhc
  path: /workforce/headcount/{id}
  sutra: workforce/headcount
  function: WFHC
  title: Headcount
- id: wfmv
  path: /workforce/movement/{id}
  sutra: workforce/movement
  function: WFMV
  title: Movement
- id: wfab
  path: /workforce/absence/{id}
  sutra: workforce/absence
  function: WFAB
  title: Absence
- id: wfpb
  path: /workforce/pay-band/{id}
  sutra: workforce/pay-band
  function: WFPB
  title: Pay band
home:
  cards:
  - {title: "Workforce", route: wfou, open: first, cmd: "WFOU"}
api:                         # the endpoints its pages may call at /m/workforce/api/..., forwarded to /api/v1/workforce/... as the person; this module has no server part, so none
  proxy: []
''',
    'data/needs.yaml': Dump('# The kinds the module reads (its own, then those of the modules it joins to); the site binds each to its own connectors (config/bindings.yaml).\n', {'needs': [{'kind': 'org-unit', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'headcount', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'movement', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'absence', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'pay-band', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'country', 'module': 'geography', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'admin1', 'module': 'geography', 'contract': '>=1.0 <2', 'required': False}]}, 80),
    'docs/help.yaml': Dump("# The module's Help section: its guides and its Knowledge page.\n", {'sections': [{'id': 'workforce',
               'title': 'Workforce',
               'pages': [{'title': 'Guide', 'file': 'GUIDE.md'},
                         {'title': 'Tutorial', 'file': 'TUTORIAL.md'},
                         {'title': 'Data guide', 'file': 'DATA_GUIDE.md'},
                         {'title': 'Knowledge', 'file': 'knowledge/workforce.md'}]}]}, 80),
    'docs/knowledge/glossary.yaml': '# The module\'s glossary: one entry per term (same entry form as the platform\'s Knowledge glossary); the module\'s Knowledge page shows them.\ndomains:\n  workforce: { page: workforce.md, title: Workforce }\nterms:\n  - term: Headcount\n    domain: workforce\n    meaning: "The number of people on the month-end snapshot, counted from the supplied rows."\n  - term: FTE\n    domain: workforce\n    meaning: "Full-time equivalent: the sum of the supplied FTE values."\n  - term: Attrition\n    domain: workforce\n    meaning: "Leavers in a period over the average of opening and closing headcount: a ratio of supplied counts."\n  - term: Pay band\n    domain: workforce\n    meaning: "A grade limits table (a minimum and maximum), a policy and not a person pay."\n  - term: Absence rate\n    domain: workforce\n    meaning: "Absence days over working days of headcount, from supplied counts."\n  - term: Minimum group size\n    domain: workforce\n    meaning: "Groups smaller than this are shown as \\"fewer than N\\" (planned, with masks)."\n',
    'homes/workforce.home.yaml': '''# The module's landing Home (module.yaml landing), made from the generic Home template (docs/architecture/ROLE_HOME_SUTRAS.md 7).
home: workforce
title: Workforce overview
description: "Headcount, joiners and leavers, absence and band mix; synthetic data only"
modules: [ workforce ]
template: home@1
arrange: allow
measures: workforce.measures.yaml
layout: cockpit
layouts:
  cockpit:
    columns: [6, 6]
    areas:
      - "summary summary"
      - "health attention"
      - "days log"
    large:
      columns: [6, 6, 4]
      areas:
        - "summary summary attention"
        - "health days log"
    panels:
      summary: [ summary ]
      attention: [ exceptions, needs ]
      health: [ health, watchlist ]
      days: [ table-days ]
      log: [ load-log ]
''',
    'homes/workforce.measures.yaml': '''# What the Home follows: the freshness of this module's tables (the platform's own counts).
home: workforce
reference: { cut-off: "17:00", zone: site, day: previous-business-day }
kpis:
  - { label: Tables tracked, engine: platform, measure: KINDS, fmt: count, open: "LOADS" }
  - { label: Tables behind, engine: platform, measure: KINDS_BEHIND, of: KINDS, fmt: count, open: "LOADS" }
  - { label: Loads today, engine: platform, measure: LOADS_TODAY, fmt: count, open: "LOADS" }
  - { label: Failed today, engine: platform, measure: LOADS_FAILED, fmt: count, open: "LOADS" }
follow: [ ]
events: [ load ]
exceptions:
  - { when: load-failed, severity: medium, text: "{subject} failed the load check", open: "LOADS" }
  - { when: kind-behind, severity: low, text: "{subject} is {value} business days behind", open: "LOADS {subject}" }
mnemonics:
  - { mnemonic: "WFOU", about: "Organisation unit" }
  - { mnemonic: "WFHC", about: "Headcount" }
  - { mnemonic: "WFMV", about: "Movement" }
  - { mnemonic: "WFAB", about: "Absence" }
  - { mnemonic: "WFPB", about: "Pay band" }
''',
    'homes/workforce.panels.yaml': '''# The module's panel for the Home template: the first kind's rows, as supplied (the table is the module's BI table).
panels:
  summary:
    tables: [ workforce_org_unit ]
    place: { rows: 12, open: "WFOU" }
    sutra:
      kind: table
      title: "Organisation unit · ${size($.workforce_org_unit)}"
      search: false
      rows: "$.workforce_org_unit"
      empty: "No organisation unit rows are loaded"
      columns:
        - { label: "Name", bind: "@.NAME" }
        - { label: "Parent Unit Id", bind: "@.PARENT_UNIT_ID" }
        - { label: "Level No", bind: "@.LEVEL_NO" }
        - { label: "Country Iso2", bind: "@.COUNTRY_ISO2" }
''',
    'lakes/workforce.yaml': '''# The workforce lake of the workforce module: Delta tables <domain>/<kind> under the lake root, partitioned by business_date (docs/DATA_GUIDE.md).
# The root comes from the app's .ini ([lake.*] root) or the data folder; nothing loaded here is committed.
lake: workforce
format: delta
root: ${lake.data.dir:${drishti.data.dir}}/delta/workforce
defaults: {load-mode: replace}
tables:
  workforce.org-unit:
    uri: "${lake.root}/workforce/org-unit"
    format: delta
    contract: org-unit@1
    id: ORG_UNIT_ID
    promote: [NAME, PARENT_UNIT_ID, LEVEL_NO, COUNTRY_ISO2]
    retention: 260
  workforce.headcount:
    uri: "${lake.root}/workforce/headcount"
    format: delta
    contract: headcount@1
    id: HC_ID
    promote: [ORG_UNIT_ID, JOB_FAMILY, GRADE, PAY_BAND_ID, EMPLOYMENT_TYPE, FTE]
    retention: 260
  workforce.movement:
    uri: "${lake.root}/workforce/movement"
    format: delta
    contract: movement@1
    id: MV_ID
    promote: [EMPLOYEE_KEY, MOVEMENT_TYPE, EVENT_DATE, FROM_UNIT_ID, TO_UNIT_ID]
    retention: 260
  workforce.absence:
    uri: "${lake.root}/workforce/absence"
    format: delta
    contract: absence@1
    id: AB_ID
    promote: [EMPLOYEE_KEY, ABSENCE_TYPE, START_DATE, DAYS, ORG_UNIT_ID]
    retention: 260
  workforce.pay-band:
    uri: "${lake.root}/workforce/pay-band"
    format: delta
    contract: pay-band@1
    id: PAY_BAND_ID
    promote: [GRADE, BAND_MIN, BAND_MAX, CURRENCY, COUNTRY_ISO2]
    retention: 260
''',
    'lenses/workforce.yaml': '''# The Workforce lens: a workspace that arranges what the distribution has (LENSES.md); it never hides anything.
edition: workforce
title: Drishti Workforce
description: Headcount, movement, absence and band mix by organisation unit

menus:
  top: [views, workforce, bi, admin, help]
  views: [terminal, search, forms, functions, datamap, data, reports, workspaces, monitors, alerts]
  help: [help-centre, knowledge, install, about]
  footer: [help, about, release-notes]
  placeholder: "WFOU <id>, WFHC <id> …  then <GO>"

home:
  home: workforce
  sections: { stats: off, grammar: off, pipeline: off, capabilities: off, views: off }
''',
    'module.yaml': '''# The workforce module's manifest (docs/GUIDE.md): content (packs, lenses, homes, BI, console parts) and a thin Java entry; no server logic.
format: 1
id: workforce
version: 0.1.1
title: Workforce
about: "Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details"
domain: workforce
origin: first-party
publisher:
  id: drishti
  name: Ashutosh Sinha
licence:
  feature: workforce
kernel: '>=1.0 <2.0'
rachana: '>=1.0'
contracts: '>=1.0'
plugin-api: '>=2.0'
elements: '>=5.0 <6'
landing: home:workforce   # the Home that opens first for `module workforce` and in the module switcher
requires:
  optional:
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    workforce:
    - org-unit
    - headcount
    - movement
    - absence
    - pay-band
packs:
  folder: packs
  list:
  - workforce
data:
  needs: data/needs.yaml
cli:
- cli/workforce_cli.py
lenses: lenses/workforce.yaml
console:
  plugin: console/plugin.yaml
  menus:
  - id: workforce
    domain: workforce
    label: Workforce
    icon: people
    subject: true
    columns:
    - title: Workforce
      items:
      - id: wfou
        cmd: WFOU
        icon: table
        label: Organisation unit
        desc: A unit of the organisation tree.
      - id: wfhc
        cmd: WFHC
        icon: table
        label: Headcount
        desc: One person (pseudonymous) on one month end.
      - id: wfmv
        cmd: WFMV
        icon: table
        label: Movement
        desc: A join, leave, transfer or promotion.
      - id: wfab
        cmd: WFAB
        icon: table
        label: Absence
        desc: A period of absence (coarse type only, no medical detail).
      - id: wfpb
        cmd: WFPB
        icon: table
        label: Pay band
        desc: A pay band limits table (policy, not a person pay).
functions:
- word: WFOU
- word: WFHC
- word: WFMV
- word: WFAB
- word: WFPB
docs:
  readme: README.md
  help: docs/help.yaml
  glossary: docs/knowledge/glossary.yaml
  guides:
  - docs/GUIDE.md
  - docs/DATA_GUIDE.md
  tutorials:
  - docs/TUTORIAL.md
  domains:
  - workforce
resources:
  memory-mb: 32
''',
    'packs/workforce/config/about.yaml': '''about: "Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details"
intro:
  refresh: tools/generate_data.py
  sources:
    - {name: Synthetic generator (tools/generate_data.py), licence: Proprietary (part of Drishti); fictitious figures and names, internal-only: false, used-for: every committed test file}
  sections:
    What it is: "Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details"
    Data sources and licences: "There is no public source and no refresh script. The committed test data is synthetic, from a seeded generator; a site supplies its own data."
''',
    'packs/workforce/contracts/absence.contract.yaml': '''# Data contract of the absence kind (command WFAB).
kind: absence
mnemonic: WFAB
pack: workforce
version: '1.0'
class: transactional
status: draft
title: Absence
description: "A period of absence (coarse type only, no medical detail)."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per absence per business date, keyed by AB_ID.
key:
- AB_ID
id-pattern:
- ^WF-AB-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: workforce.absence
  test-data:
  - data/testdata/workforce/absence
fields:
- name: AB_ID
  type: id
  presence: required
  description: "WF-AB- with key, start and type."
  example: "WF-AB-E00268-2026-03-12-annual"
  pattern: "^WF-AB-"
- name: EMPLOYEE_KEY
  type: id
  presence: required
  description: "Pseudonymous key."
  example: "E00268"
- name: ABSENCE_TYPE
  type: code
  presence: required
  description: "annual, sick, parental, unpaid or other."
  example: "annual"
- name: START_DATE
  type: date
  presence: required
  description: "First day."
  example: "2026-03-12"
- name: END_DATE
  type: date
  presence: optional
  description: "Last day; empty while open."
  example: "2026-03-12"
- name: DAYS
  type: amount
  presence: required
  description: "Working days in the record."
  example: 1.0
- name: ORG_UNIT_ID
  type: id
  presence: required
  description: "Unit at the time."
  example: "OU-D3-P2"
  link: "org-unit"
''',
    'packs/workforce/contracts/headcount.contract.yaml': '''# Data contract of the headcount kind (command WFHC).
kind: headcount
mnemonic: WFHC
pack: workforce
version: '1.0'
class: transactional
status: draft
title: Headcount
description: "One person (pseudonymous) on one month end."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per headcount per business date, keyed by HC_ID.
key:
- HC_ID
id-pattern:
- ^WF-HC-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: workforce.headcount
  test-data:
  - data/testdata/workforce/headcount
fields:
- name: HC_ID
  type: id
  presence: required
  description: "WF-HC- with the key and month."
  example: "WF-HC-E00000-202611"
  pattern: "^WF-HC-"
- name: EMPLOYEE_KEY
  type: id
  presence: required
  description: "Pseudonymous key, no link to a real person."
  example: "E00000"
- name: ORG_UNIT_ID
  type: id
  presence: required
  description: "Unit."
  example: "OU-D3-P2"
  link: "org-unit"
- name: JOB_FAMILY
  type: code
  presence: required
  description: "Job family."
  example: "finance"
- name: GRADE
  type: code
  presence: optional
  description: "Grade."
  example: "G3"
- name: PAY_BAND_ID
  type: id
  presence: optional
  description: "Pay band."
  example: "PB-G3-US"
  link: "pay-band"
- name: EMPLOYMENT_TYPE
  type: code
  presence: required
  description: "permanent, fixed-term or contractor."
  example: "permanent"
- name: FTE
  type: amount
  presence: required
  description: "0 to 1."
  example: 1.0
- name: WORK_COUNTRY_ISO2
  type: code
  presence: optional
  description: "Work country."
  example: "US"
  link: "country"
- name: WORK_ADMIN1_ISO
  type: code
  presence: optional
  description: "Work region."
  link: "admin1"
- name: AGE_BAND
  type: code
  presence: optional
  description: "Age band (never a birth date)."
  example: "<25"
- name: TENURE_YEARS
  type: amount
  presence: optional
  description: "Whole years, supplied."
  example: 2
- name: START_DATE
  type: date
  presence: optional
  description: "Month of joining, first of the month."
  example: "2024-11-01"
- name: MANAGER_KEY
  type: id
  presence: optional
  description: "EMPLOYEE_KEY of the manager."
  example: "E00032"
''',
    'packs/workforce/contracts/movement.contract.yaml': '''# Data contract of the movement kind (command WFMV).
kind: movement
mnemonic: WFMV
pack: workforce
version: '1.0'
class: transactional
status: draft
title: Movement
description: "A join, leave, transfer or promotion."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per movement per business date, keyed by MV_ID.
key:
- MV_ID
id-pattern:
- ^WF-MV-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: workforce.movement
  test-data:
  - data/testdata/workforce/movement
fields:
- name: MV_ID
  type: id
  presence: required
  description: "WF-MV- with key, date and type."
  example: "WF-MV-E00213-2026-02-21-leave"
  pattern: "^WF-MV-"
- name: EMPLOYEE_KEY
  type: id
  presence: required
  description: "Pseudonymous key."
  example: "E00213"
- name: MOVEMENT_TYPE
  type: code
  presence: required
  description: "join, leave, transfer or promotion."
  example: "leave"
- name: EVENT_DATE
  type: date
  presence: required
  description: "Date of the event."
  example: "2026-02-21"
- name: FROM_UNIT_ID
  type: id
  presence: optional
  description: "Unit left."
  example: "OU-D1-P4"
  link: "org-unit"
- name: TO_UNIT_ID
  type: id
  presence: optional
  description: "Unit joined."
  link: "org-unit"
- name: LEAVE_REASON
  type: code
  presence: optional
  description: "voluntary, involuntary, retirement, end-of-contract or other."
  example: "end-of-contract"
''',
    'packs/workforce/contracts/org-unit.contract.yaml': '''# Data contract of the org-unit kind (command WFOU).
kind: org-unit
mnemonic: WFOU
pack: workforce
version: '1.0'
class: fundamental
status: draft
title: Organisation unit
description: "A unit of the organisation tree."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per org-unit per business date, keyed by ORG_UNIT_ID.
key:
- ORG_UNIT_ID
id-pattern:
- ^OU-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: workforce.org-unit
  test-data:
  - data/testdata/workforce/org-unit
fields:
- name: ORG_UNIT_ID
  type: id
  presence: required
  description: "OU- and the code."
  example: "OU-ROOT"
  pattern: "^OU-"
- name: NAME
  type: text
  presence: required
  description: "Unit name."
  example: "Example Group"
- name: PARENT_UNIT_ID
  type: id
  presence: optional
  description: "Parent unit; empty at the root."
  link: "org-unit"
- name: LEVEL_NO
  type: integer
  presence: required
  description: "1 is the top."
  example: 1
- name: LEGAL_ENTITY_ID
  type: id
  presence: optional
  description: "Optional reference_data party."
- name: COUNTRY_ISO2
  type: code
  presence: optional
  description: "Base country."
  link: "country"
- name: ADMIN1_ISO
  type: code
  presence: optional
  description: "Base region."
  link: "admin1"
- name: COST_CENTRE
  type: text
  presence: optional
  description: "Cost centre."
- name: VALID_FROM
  type: date
  presence: required
  description: "Start of validity."
  example: "2020-01-01"
- name: VALID_TO
  type: date
  presence: optional
  description: "End of validity; empty is open."
''',
    'packs/workforce/contracts/pay-band.contract.yaml': '''# Data contract of the pay-band kind (command WFPB).
kind: pay-band
mnemonic: WFPB
pack: workforce
version: '1.0'
class: fundamental
status: draft
title: Pay band
description: "A pay band limits table (policy, not a person pay)."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per pay-band per business date, keyed by PAY_BAND_ID.
key:
- PAY_BAND_ID
id-pattern:
- ^PB-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: workforce.pay-band
  test-data:
  - data/testdata/workforce/pay-band
fields:
- name: PAY_BAND_ID
  type: id
  presence: required
  description: "PB- and the code."
  example: "PB-G1-US"
  pattern: "^PB-"
- name: GRADE
  type: code
  presence: required
  description: "Grade."
  example: "G1"
- name: BAND_MIN
  type: amount
  presence: required
  description: "Lower limit as supplied."
  example: 39000
- name: BAND_MAX
  type: amount
  presence: required
  description: "Upper limit as supplied."
  example: 53000
- name: CURRENCY
  type: code
  presence: required
  description: "Currency."
  example: "USD"
- name: COUNTRY_ISO2
  type: code
  presence: optional
  description: "Country of the band."
  example: "US"
  link: "country"
''',
    'packs/workforce/pack.yaml': '''# Workforce pack of the workforce module: Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details.
pack: workforce
domain: workforce
version: 0.1.1
code: WRK
title: Workforce
description: "Headcount, organisation, joiners and leavers, absence and pay bands as aggregations of supplied counts; synthetic data only, no personal details"
kinds:
- org-unit
- headcount
- movement
- absence
- pay-band
sutras: sutras
mnemonics:
  WFOU:
    kind: org-unit
    label: Organisation unit
  WFHC:
    kind: headcount
    label: Headcount
  WFMV:
    kind: movement
    label: Movement
  WFAB:
    kind: absence
    label: Absence
  WFPB:
    kind: pay-band
    label: Pay band
graph:
  id-patterns:
    - {pattern: ^OU-, kind: org-unit}
    - {pattern: ^WF-HC-, kind: headcount}
    - {pattern: ^WF-MV-, kind: movement}
    - {pattern: ^WF-AB-, kind: absence}
    - {pattern: ^PB-, kind: pay-band}
  fields:
    PARENT_UNIT_ID:
      kind: org-unit
      label: Parent Unit Id
    COUNTRY_ISO2:
      kind: country
      label: Country Iso2
    ADMIN1_ISO:
      kind: admin1
      label: Admin1 Iso
    ORG_UNIT_ID:
      kind: org-unit
      label: Org Unit Id
    PAY_BAND_ID:
      kind: pay-band
      label: Pay Band Id
    WORK_COUNTRY_ISO2:
      kind: country
      label: Work Country Iso2
    WORK_ADMIN1_ISO:
      kind: admin1
      label: Work Admin1 Iso
    FROM_UNIT_ID:
      kind: org-unit
      label: From Unit Id
    TO_UNIT_ID:
      kind: org-unit
      label: To Unit Id
connectors:
  workforce_store:
    plugin: delta
    enabled: ${DRISHTI_LAKE_ENABLED:true}
    kinds: [org-unit, headcount, movement, absence, pay-band]
    settings:
      layout:
        org-unit: { search: true }
        headcount: { search: true }
        movement: { search: true }
        absence: { search: true }
        pay-band: { search: true }
      lake: workforce
      lake-tables: workforce.org-unit,workforce.headcount,workforce.movement,workforce.absence,workforce.pay-band
      mode.org-unit: effective
      mode.headcount: effective
      mode.movement: effective
      mode.absence: effective
      mode.pay-band: effective
''',
    'packs/workforce/sutras/absence.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: absence
version: 1
libraries: [core@1]
description: "A period of absence (coarse type only, no medical detail)."
doc:
  summary: "A period of absence (coarse type only, no medical detail)."
  description: "One page per absence: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "WFAB <id>"
  category: "Workforce"
  tags: ["absence", "workforce", "record"]
  use-when: "You have one absence and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One absence record; the page reads EMPLOYEE_KEY, ABSENCE_TYPE, START_DATE, END_DATE, DAYS, ORG_UNIT_ID."
  example: "WFAB <id>"
  see-also: []
  keywords: ["absence", "workforce"]
  since: "0.1.0"
match: { kind: absence, priority: 10 }
title: { pill: "Workforce · Absence", id: $.AB_ID, with: $.AB_ID }
strip:
  - { label: "Employee Key", bind: $.EMPLOYEE_KEY }
  - { label: "Absence Type", bind: $.ABSENCE_TYPE }
  - { label: "Start Date", bind: $.START_DATE }
  - { label: "End Date", bind: $.END_DATE }
  - { label: "Days", bind: $.DAYS, fmt: amount2 }
  - { label: "Org Unit Id", bind: $.ORG_UNIT_ID }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/workforce/sutras/headcount.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: headcount
version: 1
libraries: [core@1]
description: "One person (pseudonymous) on one month end."
doc:
  summary: "One person (pseudonymous) on one month end."
  description: "One page per headcount: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "WFHC <id>"
  category: "Workforce"
  tags: ["headcount", "workforce", "record"]
  use-when: "You have one headcount and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One headcount record; the page reads EMPLOYEE_KEY, ORG_UNIT_ID, JOB_FAMILY, GRADE, PAY_BAND_ID, EMPLOYMENT_TYPE."
  example: "WFHC <id>"
  see-also: []
  keywords: ["headcount", "workforce"]
  since: "0.1.0"
match: { kind: headcount, priority: 10 }
title: { pill: "Workforce · Headcount", id: $.HC_ID, with: $.HC_ID }
strip:
  - { label: "Employee Key", bind: $.EMPLOYEE_KEY }
  - { label: "Org Unit Id", bind: $.ORG_UNIT_ID }
  - { label: "Job Family", bind: $.JOB_FAMILY }
  - { label: "Grade", bind: $.GRADE }
  - { label: "Pay Band Id", bind: $.PAY_BAND_ID }
  - { label: "Employment Type", bind: $.EMPLOYMENT_TYPE }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/workforce/sutras/movement.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: movement
version: 1
libraries: [core@1]
description: "A join, leave, transfer or promotion."
doc:
  summary: "A join, leave, transfer or promotion."
  description: "One page per movement: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "WFMV <id>"
  category: "Workforce"
  tags: ["movement", "workforce", "record"]
  use-when: "You have one movement and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One movement record; the page reads EMPLOYEE_KEY, MOVEMENT_TYPE, EVENT_DATE, FROM_UNIT_ID, TO_UNIT_ID, LEAVE_REASON."
  example: "WFMV <id>"
  see-also: []
  keywords: ["movement", "workforce"]
  since: "0.1.0"
match: { kind: movement, priority: 10 }
title: { pill: "Workforce · Movement", id: $.MV_ID, with: $.MV_ID }
strip:
  - { label: "Employee Key", bind: $.EMPLOYEE_KEY }
  - { label: "Movement Type", bind: $.MOVEMENT_TYPE }
  - { label: "Event Date", bind: $.EVENT_DATE }
  - { label: "From Unit Id", bind: $.FROM_UNIT_ID }
  - { label: "To Unit Id", bind: $.TO_UNIT_ID }
  - { label: "Leave Reason", bind: $.LEAVE_REASON }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/workforce/sutras/org-unit.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: org-unit
version: 1
libraries: [core@1]
description: "A unit of the organisation tree."
doc:
  summary: "A unit of the organisation tree."
  description: "One page per organisation unit: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "WFOU <id>"
  category: "Workforce"
  tags: ["org-unit", "workforce", "record"]
  use-when: "You have one organisation unit and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One org-unit record; the page reads NAME, PARENT_UNIT_ID, LEVEL_NO, LEGAL_ENTITY_ID, COUNTRY_ISO2, ADMIN1_ISO."
  example: "WFOU <id>"
  see-also: []
  keywords: ["org-unit", "workforce"]
  since: "0.1.0"
match: { kind: org-unit, priority: 10 }
title: { pill: "Workforce · Organisation unit", id: $.ORG_UNIT_ID, with: $.NAME }
strip:
  - { label: "Name", bind: $.NAME }
  - { label: "Parent Unit Id", bind: $.PARENT_UNIT_ID }
  - { label: "Level No", bind: $.LEVEL_NO }
  - { label: "Legal Entity Id", bind: $.LEGAL_ENTITY_ID }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/workforce/sutras/pay-band.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: pay-band
version: 1
libraries: [core@1]
description: "A pay band limits table (policy, not a person pay)."
doc:
  summary: "A pay band limits table (policy, not a person pay)."
  description: "One page per pay band: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "WFPB <id>"
  category: "Workforce"
  tags: ["pay-band", "workforce", "record"]
  use-when: "You have one pay band and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One pay-band record; the page reads GRADE, BAND_MIN, BAND_MAX, CURRENCY, COUNTRY_ISO2."
  example: "WFPB <id>"
  see-also: []
  keywords: ["pay-band", "workforce"]
  since: "0.1.0"
match: { kind: pay-band, priority: 10 }
title: { pill: "Workforce · Pay band", id: $.PAY_BAND_ID, with: $.PAY_BAND_ID }
strip:
  - { label: "Grade", bind: $.GRADE }
  - { label: "Band Min", bind: $.BAND_MIN, fmt: amount2 }
  - { label: "Band Max", bind: $.BAND_MAX, fmt: amount2 }
  - { label: "Currency", bind: $.CURRENCY }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'tests/workforce.acceptance.yaml': '''acceptance:
  checks:
    - {name: workforce is loaded, get: /modules/workforce/commands}
''',
}}


#: the command line (cli/workforce_cli.py), written from the one template by `python tools/modgen.py cli`
CLI = {
    "id": "workforce",
    "domain": "workforce",
    "title": "Workforce",
    "widths": [
        14,
        14
    ],
    "kinds": {
        "org-unit": {
            "mnemonic": "WFOU",
            "key": [
                "ORG_UNIT_ID"
            ],
            "label": "Organisation unit"
        },
        "headcount": {
            "mnemonic": "WFHC",
            "key": [
                "HC_ID"
            ],
            "label": "Headcount"
        },
        "movement": {
            "mnemonic": "WFMV",
            "key": [
                "MV_ID"
            ],
            "label": "Movement"
        },
        "absence": {
            "mnemonic": "WFAB",
            "key": [
                "AB_ID"
            ],
            "label": "Absence"
        },
        "pay-band": {
            "mnemonic": "WFPB",
            "key": [
                "PAY_BAND_ID"
            ],
            "label": "Pay band"
        }
    }
}

if __name__ == "__main__":
    run(SPEC, MODULE)
