# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The specification of the public_finance module's generated content (tools/contentgen.py of this repository): one entry per file, the text after the
licence header or ``Dump`` (comment lines, data, line width). Change an entry, then run ``python modules/public_finance/tools/build_content.py``;
``--check`` lists every file that differs from this specification."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
from contentgen import Bare, Dump, run  # noqa: E402

SPEC = {"id": "public_finance", "files": {
    'tables/public_finance/public_finance.model.yaml': '''rachana: 3
model: public_finance
version: 1.0.0
title: Public finance
description: "Sums and counts of the supplied figures of public finance. Nothing is priced or modelled."
tags: [public_finance]
tables:
  jurisdiction: { table: bi.public_finance_jurisdiction, role: fact }
  budget_line: { table: bi.public_finance_budget_line, role: fact }
  spending: { table: bi.public_finance_spending, role: fact }
  debt: { table: bi.public_finance_debt, role: fact }
  award: { table: bi.public_finance_award, role: fact }
measures:
  Jurisdiction · Jurisdictions: { expr: "count(jurisdiction)" }
  Budget line · Budget amount: { expr: "sum(budget_line.AMOUNT)", format: amount0 }
  Budget line · Lines: { expr: "count(budget_line)" }
  Spending · Obligated: { expr: "sum(spending.OBLIGATED_AMOUNT)", format: amount0 }
  Spending · Outlayed: { expr: "sum(spending.OUTLAYED_AMOUNT)", format: amount0 }
  Debt · Outstanding: { expr: "sum(debt.OUTSTANDING_AMOUNT)", format: amount0 }
  Award · Awarded: { expr: "sum(award.AMOUNT)", format: amount0 }
  Award · Awards: { expr: "count(award)" }
''',
    'tables/public_finance/public_finance_award.table.yaml': '''rachana: 3
table: bi.public_finance_award
version: 1.0.0
title: "Public finance: Award"
description: "A procurement or grant award, one row per original and per modification."
endorsement: draft
tags: [public_finance, award]
from: { kind: award }
columns:
  AWARD_KEY: { path: "$.AWARD_KEY", type: string }
  AWARD_ID: { path: "$.AWARD_ID", type: string }
  MODIFICATION_NO: { path: "$.MODIFICATION_NO", type: integer }
  JURISDICTION_ID: { path: "$.JURISDICTION_ID", type: string }
  AWARD_DATE: { path: "$.AWARD_DATE", type: date }
  AWARD_YEAR: { path: "$.AWARD_YEAR", type: integer }
  AGENCY_CODE: { path: "$.AGENCY_CODE", type: string }
  AGENCY_NAME: { path: "$.AGENCY_NAME", type: string }
  AWARDEE_NAME: { path: "$.AWARDEE_NAME", type: string }
  AWARDEE_ID: { path: "$.AWARDEE_ID", type: string }
  AWARD_CLASS: { path: "$.AWARD_CLASS", type: string }
  PRODUCT_CODE: { path: "$.PRODUCT_CODE", type: string }
  DESCRIPTION: { path: "$.DESCRIPTION", type: string }
  PLACE_COUNTRY_ISO2: { path: "$.PLACE_COUNTRY_ISO2", type: string }
  PLACE_ADMIN1_ISO: { path: "$.PLACE_ADMIN1_ISO", type: string }
  AMOUNT: { path: "$.AMOUNT", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/public_finance/public_finance_budget_line.table.yaml': '''rachana: 3
table: bi.public_finance_budget_line
version: 1.0.0
title: "Public finance: Budget line"
description: "A budget amount by function, year and type, as published."
endorsement: draft
tags: [public_finance, budget-line]
from: { kind: budget-line }
rows: open
columns:
  BL_ID: { path: "$.BL_ID", type: string }
  JURISDICTION_ID: { path: "$.JURISDICTION_ID", type: string }
  FISCAL_YEAR: { path: "$.FISCAL_YEAR", type: integer }
  FUNCTION_CODE: { path: "$.FUNCTION_CODE", type: string }
  FUNCTION_NAME: { path: "$.FUNCTION_NAME", type: string }
  LINE_TYPE: { path: "$.LINE_TYPE", type: string }
  VERSION: { path: "$.VERSION", type: string }
  AMOUNT: { path: "$.AMOUNT", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/public_finance/public_finance_debt.table.yaml': '''rachana: 3
table: bi.public_finance_debt
version: 1.0.0
title: "Public finance: Debt"
description: "Debt outstanding of a jurisdiction by instrument at a date."
endorsement: draft
tags: [public_finance, debt]
from: { kind: debt }
rows: open
columns:
  DEBT_ID: { path: "$.DEBT_ID", type: string }
  JURISDICTION_ID: { path: "$.JURISDICTION_ID", type: string }
  INSTRUMENT: { path: "$.INSTRUMENT", type: string }
  HOLDER_CLASS: { path: "$.HOLDER_CLASS", type: string }
  OUTSTANDING_AMOUNT: { path: "$.OUTSTANDING_AMOUNT", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/public_finance/public_finance_jurisdiction.table.yaml': '''rachana: 3
table: bi.public_finance_jurisdiction
version: 1.0.0
title: "Public finance: Jurisdiction"
description: "A government whose finances are shown."
endorsement: draft
tags: [public_finance, jurisdiction]
from: { kind: pf-jurisdiction }
rows: open
columns:
  JURISDICTION_ID: { path: "$.JURISDICTION_ID", type: string }
  NAME: { path: "$.NAME", type: string }
  LEVEL: { path: "$.LEVEL", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  CURRENCY: { path: "$.CURRENCY", type: string }
  FISCAL_YEAR_START_MMDD: { path: "$.FISCAL_YEAR_START_MMDD", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/public_finance/public_finance_spending.table.yaml': '''rachana: 3
table: bi.public_finance_spending
version: 1.0.0
title: "Public finance: Spending"
description: "Spending of an agency in a month, as published."
endorsement: draft
tags: [public_finance, spending]
from: { kind: spending }
rows: open
columns:
  SPEND_ID: { path: "$.SPEND_ID", type: string }
  JURISDICTION_ID: { path: "$.JURISDICTION_ID", type: string }
  AGENCY_CODE: { path: "$.AGENCY_CODE", type: string }
  AGENCY_NAME: { path: "$.AGENCY_NAME", type: string }
  PERIOD: { path: "$.PERIOD", type: date }
  FUNCTION_CODE: { path: "$.FUNCTION_CODE", type: string }
  OBLIGATED_AMOUNT: { path: "$.OBLIGATED_AMOUNT", type: decimal, format: amount2 }
  OUTLAYED_AMOUNT: { path: "$.OUTLAYED_AMOUNT", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'console/plugin.yaml': '''# The module's pages: a Sutra page per function, under /m/public_finance/. The landing page is the module's Home (module.yaml landing).
format: 2
module: public_finance
title: Public finance
routes:
- id: pfju
  path: /public_finance/pf-jurisdiction/{id}
  sutra: public_finance/pf-jurisdiction
  function: PFJU
  title: Jurisdiction
- id: pfbl
  path: /public_finance/budget-line/{id}
  sutra: public_finance/budget-line
  function: PFBL
  title: Budget line
- id: pfsp
  path: /public_finance/spending/{id}
  sutra: public_finance/spending
  function: PFSP
  title: Spending
- id: pfdb
  path: /public_finance/debt/{id}
  sutra: public_finance/debt
  function: PFDB
  title: Debt
- id: pfaw
  path: /public_finance/award/{id}
  sutra: public_finance/award
  function: PFAW
  title: Award
home:
  cards:
  - {title: "Public finance", route: pfju, open: first, cmd: "PFJU"}
api:                         # the endpoints its pages may call at /m/public_finance/api/..., forwarded to /api/v1/public_finance/... as the person; this module has no server part, so none
  proxy: []
''',
    'data/needs.yaml': Dump('# The kinds the module reads (its own, then those of the modules it joins to); the site binds each to its own connectors (config/bindings.yaml).\n', {'needs': [{'kind': 'pf-jurisdiction', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'budget-line', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'spending', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'debt', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'award', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'country', 'module': 'geography', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'admin1', 'module': 'geography', 'contract': '>=1.0 <2', 'required': False}]}, 80),
    'docs/help.yaml': Dump("# The module's Help section: its guides and its Knowledge page.\n", {'sections': [{'id': 'public_finance',
               'title': 'Public finance',
               'pages': [{'title': 'Guide', 'file': 'GUIDE.md'},
                         {'title': 'Tutorial', 'file': 'TUTORIAL.md'},
                         {'title': 'Data guide', 'file': 'DATA_GUIDE.md'},
                         {'title': 'Knowledge', 'file': 'knowledge/public_finance.md'}]}]}, 80),
    'docs/knowledge/glossary.yaml': '''# The module's glossary: one entry per term (same entry form as the platform's Knowledge glossary); the module's Knowledge page shows them.
domains:
  public_finance: { page: public_finance.md, title: Public finance }
terms:
  - term: Appropriation
    domain: public_finance
    meaning: "Authority to spend granted by a legislature, as published."
  - term: Outlay
    domain: public_finance
    meaning: "Money actually paid out, as published."
  - term: Obligation
    domain: public_finance
    meaning: "A legally binding commitment to pay, as published."
  - term: Award
    domain: public_finance
    meaning: "A procurement contract or grant given to an organisation; each modification is its own row."
  - term: Function code
    domain: public_finance
    meaning: "The source classification of what a budget line is for; code systems differ by source and are never mapped by guess."
  - term: Debt held by the public
    domain: public_finance
    meaning: "Debt outstanding excluding what government accounts hold, where the source gives the split."
''',
    'homes/public_finance.home.yaml': '''# The module's landing Home (module.yaml landing), made from the generic Home template (docs/architecture/ROLE_HOME_SUTRAS.md 7).
home: public_finance
title: Public finance overview
description: "Budget by function, spending, debt and awards on the map"
modules: [ public_finance ]
template: home@1
arrange: allow
measures: public_finance.measures.yaml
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
    'homes/public_finance.measures.yaml': '''# What the Home follows: the freshness of this module's tables (the platform's own counts).
home: public_finance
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
  - { mnemonic: "PFJU", about: "Jurisdiction" }
  - { mnemonic: "PFBL", about: "Budget line" }
  - { mnemonic: "PFSP", about: "Spending" }
  - { mnemonic: "PFDB", about: "Debt" }
  - { mnemonic: "PFAW", about: "Award" }
''',
    'homes/public_finance.panels.yaml': '''# The module's panel for the Home template: the first kind's rows, as supplied (the table is the module's BI table).
panels:
  summary:
    tables: [ public_finance_jurisdiction ]
    place: { rows: 12, open: "PFJU" }
    sutra:
      kind: table
      title: "Jurisdiction · ${size($.public_finance_jurisdiction)}"
      search: false
      rows: "$.public_finance_jurisdiction"
      empty: "No jurisdiction rows are loaded"
      columns:
        - { label: "Name", bind: "@.NAME" }
        - { label: "Level", bind: "@.LEVEL" }
        - { label: "Country Iso2", bind: "@.COUNTRY_ISO2" }
        - { label: "Admin1 Iso", bind: "@.ADMIN1_ISO" }
        - { label: "Currency", bind: "@.CURRENCY" }
''',
    'lakes/public_finance.yaml': '''# The public_finance lake of the public_finance module: Delta tables <domain>/<kind> under the lake root, partitioned by business_date (docs/DATA_GUIDE.md).
# The root comes from the app's .ini ([lake.*] root) or the data folder; nothing loaded here is committed.
lake: public_finance
format: delta
root: ${lake.data.dir:${drishti.data.dir}}/delta/public_finance
defaults: {load-mode: replace}
tables:
  public_finance.jurisdiction:
    kind: pf-jurisdiction
    uri: "${lake.root}/public_finance/jurisdiction"
    format: delta
    contract: pf-jurisdiction@1
    id: JURISDICTION_ID
    promote: [NAME, LEVEL, COUNTRY_ISO2, ADMIN1_ISO, CURRENCY]
    retention: 260
  public_finance.budget-line:
    uri: "${lake.root}/public_finance/budget-line"
    format: delta
    contract: budget-line@1
    id: BL_ID
    promote: [JURISDICTION_ID, FISCAL_YEAR, FUNCTION_CODE, FUNCTION_NAME, LINE_TYPE, AMOUNT, CURRENCY]
    retention: 260
  public_finance.spending:
    uri: "${lake.root}/public_finance/spending"
    format: delta
    contract: spending@1
    id: SPEND_ID
    promote: [JURISDICTION_ID, AGENCY_NAME, PERIOD, OBLIGATED_AMOUNT, OUTLAYED_AMOUNT, CURRENCY]
    retention: 260
  public_finance.debt:
    uri: "${lake.root}/public_finance/debt"
    format: delta
    contract: debt@1
    id: DEBT_ID
    promote: [JURISDICTION_ID, INSTRUMENT, HOLDER_CLASS, OUTSTANDING_AMOUNT, CURRENCY]
    retention: 260
  public_finance.award:
    uri: "${lake.root}/public_finance/award"
    format: delta
    contract: award@1
    id: AWARD_KEY
    promote: [JURISDICTION_ID, AWARD_DATE, AGENCY_NAME, AWARDEE_NAME, AWARD_CLASS, PLACE_ADMIN1_ISO, AMOUNT]
    retention: 260
''',
    'lenses/public_finance.yaml': '''# The Public finance lens: a workspace that arranges what the distribution has (LENSES.md); it never hides anything.
edition: public_finance
title: Drishti Public finance
description: Budgets, spending, debt and procurement awards, as published

menus:
  top: [views, public_finance, bi, admin, help]
  views: [terminal, search, forms, functions, datamap, data, reports, workspaces, monitors, alerts]
  help: [help-centre, knowledge, install, about]
  footer: [help, about, release-notes]
  placeholder: "PFJU <id>, PFBL <id> …  then <GO>"

home:
  home: public_finance
  sections: { stats: off, grammar: off, pipeline: off, capabilities: off, views: off }
''',
    'module.yaml': '''# The public_finance module's manifest (docs/GUIDE.md): content (packs, lenses, homes, BI, console parts) and a thin Java entry; no server logic.
format: 1
id: public_finance
version: 0.1.3
title: Public finance
about: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
domain: public_finance
origin: first-party
publisher:
  id: drishti
  name: Ashutosh Sinha
licence:
  feature: public_finance
kernel: '>=1.0 <2.0'
rachana: '>=1.0'
contracts: '>=1.0'
plugin-api: '>=2.0'
elements: '>=5.0 <6'
landing: home:public_finance   # the Home that opens first for `module public_finance` and in the module switcher
requires:
  optional:
    economics: ">=1.0"
    geography: ">=0.1 <1"
provides:
  kinds:
    public_finance:
    - pf-jurisdiction
    - budget-line
    - spending
    - debt
    - award
packs:
  folder: packs
  list:
  - public_finance
data:
  needs: data/needs.yaml
cli:
- cli/public_finance_cli.py
lenses: lenses/public_finance.yaml
console:
  plugin: console/plugin.yaml
  menus:
  - id: public_finance
    domain: public_finance
    label: Public finance
    icon: bank
    subject: true
    columns:
    - title: Public finance
      items:
      - id: pfju
        cmd: PFJU
        icon: table
        label: Jurisdiction
        desc: A government whose finances are shown.
      - id: pfbl
        cmd: PFBL
        icon: table
        label: Budget line
        desc: A budget amount by function, year and type, as published.
      - id: pfsp
        cmd: PFSP
        icon: table
        label: Spending
        desc: Spending of an agency in a month, as published.
      - id: pfdb
        cmd: PFDB
        icon: table
        label: Debt
        desc: Debt outstanding of a jurisdiction by instrument at a date.
      - id: pfaw
        cmd: PFAW
        icon: table
        label: Award
        desc: A procurement or grant award, one row per original and per modification.
functions:
- word: PFJU
- word: PFBL
- word: PFSP
- word: PFDB
- word: PFAW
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
  - public_finance
resources:
  memory-mb: 32
''',
    'packs/public_finance/config/about.yaml': '''about: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
intro:
  refresh: tools/generate_data.py
  sources:
    - {name: Synthetic generator (tools/generate_data.py), licence: Proprietary (part of Drishti); fictitious figures, internal-only: false, used-for: every committed test file}
    - {name: "Open government sources: USAspending, Fiscal Data, Open Canada, TED (refresh scripts planned)", licence: "open terms (check the current terms before any data is committed); IMF data is excluded", internal-only: true, used-for: "award, spending, debt and budget-line"}
  sections:
    What it is: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
    Data sources and licences: "The committed test data is synthetic, from a seeded generator. The public sources are one planned refresh script each and are never combined; their terms are re-checked before any data is committed. IMF data is excluded."
''',
    'packs/public_finance/contracts/award.contract.yaml': '''# Data contract of the award kind (command PFAW).
kind: award
mnemonic: PFAW
pack: public_finance
version: '1.0'
class: transactional
status: draft
title: Award
description: "A procurement or grant award, one row per original and per modification."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per award per business date, keyed by AWARD_KEY.
key:
- AWARD_KEY
id-pattern:
- ^PF-AW-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: public_finance.award
  test-data:
  - data/testdata/public_finance/award
fields:
- name: AWARD_KEY
  type: id
  presence: required
  description: "PF-AW- with the award id and modification number."
  example: "PF-AW-SYN-000000-0"
  pattern: "^PF-AW-"
- name: AWARD_ID
  type: text
  presence: required
  description: "The source award id."
  example: "SYN-000000"
- name: MODIFICATION_NO
  type: integer
  presence: required
  description: "0 for the original."
  example: 0
- name: JURISDICTION_ID
  type: id
  presence: required
  description: "Jurisdiction."
  example: "PF-J-CA-FED"
  link: "pf-jurisdiction"
- name: AWARD_DATE
  type: date
  presence: required
  description: "Award date."
  example: "2025-02-19"
- name: AWARD_YEAR
  type: integer
  presence: required
  description: "Award year."
  example: 2025
- name: AGENCY_CODE
  type: code
  presence: required
  description: "Buyer code."
  example: "AGY-08"
- name: AGENCY_NAME
  type: text
  presence: required
  description: "Buyer name."
  example: "Synthetic Agency 12"
- name: AWARDEE_NAME
  type: text
  presence: required
  description: "The organisation as published."
  example: "Example Roadworks 49 Ltd"
- name: AWARDEE_ID
  type: text
  presence: optional
  description: "The source identifier as supplied."
- name: AWARD_CLASS
  type: code
  presence: optional
  description: "contract, grant, loan or other."
  example: "contract"
- name: PRODUCT_CODE
  type: code
  presence: optional
  description: "NAICS, PSC or CPV code as published."
  example: "621111"
- name: DESCRIPTION
  type: text
  presence: optional
  description: "Description."
- name: PLACE_COUNTRY_ISO2
  type: code
  presence: optional
  description: "Place of performance country."
  example: "CA"
  link: "country"
- name: PLACE_ADMIN1_ISO
  type: code
  presence: optional
  description: "Place of performance region."
  example: "CA-QC"
  link: "admin1"
- name: AMOUNT
  type: amount
  presence: required
  description: "As published."
  example: 37156480.0
- name: CURRENCY
  type: code
  presence: required
  description: "Currency."
  example: "CAD"
''',
    'packs/public_finance/contracts/budget-line.contract.yaml': '''# Data contract of the budget-line kind (command PFBL).
kind: budget-line
mnemonic: PFBL
pack: public_finance
version: '1.0'
class: fundamental
status: draft
title: Budget line
description: "A budget amount by function, year and type, as published."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per budget-line per business date, keyed by BL_ID.
key:
- BL_ID
id-pattern:
- ^PF-BL-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: public_finance.budget-line
  test-data:
  - data/testdata/public_finance/budget-line
fields:
- name: BL_ID
  type: id
  presence: required
  description: "PF-BL- with jurisdiction, year, function and type."
  example: "PF-BL-US-FED-2023-010-appropriation"
  pattern: "^PF-BL-"
- name: JURISDICTION_ID
  type: id
  presence: required
  description: "Jurisdiction."
  example: "PF-J-US-FED"
  link: "pf-jurisdiction"
- name: FISCAL_YEAR
  type: integer
  presence: required
  description: "Fiscal year."
  example: 2023
- name: FUNCTION_CODE
  type: code
  presence: required
  description: "The source functional code."
  example: "010"
- name: FUNCTION_NAME
  type: text
  presence: required
  description: "Function name."
  example: "General government"
- name: LINE_TYPE
  type: code
  presence: required
  description: "appropriation, outlay, revenue or estimate."
  example: "appropriation"
- name: VERSION
  type: code
  presence: required
  description: "proposed, enacted or actual, as labelled."
  example: "actual"
- name: AMOUNT
  type: amount
  presence: required
  description: "As published."
  example: 3694722795.0
- name: CURRENCY
  type: code
  presence: required
  description: "Currency."
  example: "USD"
''',
    'packs/public_finance/contracts/debt.contract.yaml': '''# Data contract of the debt kind (command PFDB).
kind: debt
mnemonic: PFDB
pack: public_finance
version: '1.0'
class: transactional
status: draft
title: Debt
description: "Debt outstanding of a jurisdiction by instrument at a date."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per debt per business date, keyed by DEBT_ID.
key:
- DEBT_ID
id-pattern:
- ^PF-DB-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: public_finance.debt
  test-data:
  - data/testdata/public_finance/debt
fields:
- name: DEBT_ID
  type: id
  presence: required
  description: "PF-DB- with jurisdiction, instrument and date."
  example: "PF-DB-US-FED-bills-2026-12-01"
  pattern: "^PF-DB-"
- name: JURISDICTION_ID
  type: id
  presence: required
  description: "Jurisdiction."
  example: "PF-J-US-FED"
  link: "pf-jurisdiction"
- name: INSTRUMENT
  type: code
  presence: required
  description: "bills, notes, bonds, inflation-linked, savings or other."
  example: "bills"
- name: HOLDER_CLASS
  type: code
  presence: optional
  description: "public, intragovernmental or total."
  example: "total"
- name: OUTSTANDING_AMOUNT
  type: amount
  presence: required
  description: "Face value outstanding, as published."
  example: 4367124244278.0
- name: CURRENCY
  type: code
  presence: required
  description: "Currency."
  example: "USD"
''',
    'packs/public_finance/contracts/pf-jurisdiction.contract.yaml': '''# Data contract of the jurisdiction kind (command PFJU).
kind: pf-jurisdiction
mnemonic: PFJU
pack: public_finance
version: '1.0'
class: fundamental
status: draft
title: Jurisdiction
description: "A government whose finances are shown."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per jurisdiction per business date, keyed by JURISDICTION_ID.
key:
- JURISDICTION_ID
id-pattern:
- ^PF-J-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: public_finance.jurisdiction
  test-data:
  - data/testdata/public_finance/pf-jurisdiction
fields:
- name: JURISDICTION_ID
  type: id
  presence: required
  description: "PF-J- and the code."
  example: "PF-J-US-FED"
  pattern: "^PF-J-"
- name: NAME
  type: text
  presence: required
  description: "Name."
  example: "Example federal government (US)"
- name: LEVEL
  type: code
  presence: required
  description: "national, state-province, local or supranational."
  example: "national"
- name: COUNTRY_ISO2
  type: code
  presence: required
  description: "Country."
  example: "US"
  pattern: "^[A-Z]{2}$"
  link: "country"
- name: ADMIN1_ISO
  type: code
  presence: optional
  description: "Region."
  link: "admin1"
- name: CURRENCY
  type: code
  presence: required
  description: "Reporting currency."
  example: "USD"
- name: FISCAL_YEAR_START_MMDD
  type: text
  presence: required
  description: "Fiscal year start, for example 1001."
  example: "1001"
''',
    'packs/public_finance/contracts/spending.contract.yaml': '''# Data contract of the spending kind (command PFSP).
kind: spending
mnemonic: PFSP
pack: public_finance
version: '1.0'
class: transactional
status: draft
title: Spending
description: "Spending of an agency in a month, as published."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per spending per business date, keyed by SPEND_ID.
key:
- SPEND_ID
id-pattern:
- ^PF-SP-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: public_finance.spending
  test-data:
  - data/testdata/public_finance/spending
fields:
- name: SPEND_ID
  type: id
  presence: required
  description: "PF-SP- and the source key."
  example: "PF-SP-US-FED-A1-202501"
  pattern: "^PF-SP-"
- name: JURISDICTION_ID
  type: id
  presence: required
  description: "Jurisdiction."
  example: "PF-J-US-FED"
  link: "pf-jurisdiction"
- name: AGENCY_CODE
  type: code
  presence: required
  description: "Agency code."
  example: "AGY-01"
- name: AGENCY_NAME
  type: text
  presence: required
  description: "Agency name."
  example: "Synthetic Agency 1"
- name: PERIOD
  type: date
  presence: required
  description: "First day of the month."
  example: "2025-01-01"
- name: FUNCTION_CODE
  type: code
  presence: optional
  description: "Function."
- name: OBLIGATED_AMOUNT
  type: amount
  presence: optional
  description: "Obligated, as published."
  example: 1442163771.0
- name: OUTLAYED_AMOUNT
  type: amount
  presence: optional
  description: "Outlayed, as published."
  example: 1189093426.0
- name: CURRENCY
  type: code
  presence: required
  description: "Currency."
  example: "USD"
''',
    'packs/public_finance/pack.yaml': '''# Public finance pack of the public_finance module: Government budgets, spending, debt and procurement awards from open-government sources, as published.
pack: public_finance
domain: public_finance
version: 0.1.3
code: PFN
title: Public finance
description: "Government budgets, spending, debt and procurement awards from open-government sources, as published"
kinds:
- pf-jurisdiction
- budget-line
- spending
- debt
- award
sutras: sutras
mnemonics:
  PFJU:
    kind: pf-jurisdiction
    label: Jurisdiction
  PFBL:
    kind: budget-line
    label: Budget line
  PFSP:
    kind: spending
    label: Spending
  PFDB:
    kind: debt
    label: Debt
  PFAW:
    kind: award
    label: Award
graph:
  id-patterns:
    - {pattern: ^PF-J-, kind: pf-jurisdiction}
    - {pattern: ^PF-BL-, kind: budget-line}
    - {pattern: ^PF-SP-, kind: spending}
    - {pattern: ^PF-DB-, kind: debt}
    - {pattern: ^PF-AW-, kind: award}
  fields:
    COUNTRY_ISO2:
      kind: country
      label: Country iso2
    ADMIN1_ISO:
      kind: admin1
      label: Admin1 iso
    JURISDICTION_ID:
      kind: pf-jurisdiction
      label: Jurisdiction Id
    PLACE_COUNTRY_ISO2:
      kind: country
      label: Place Country Iso2
    PLACE_ADMIN1_ISO:
      kind: admin1
      label: Place Admin1 Iso
connectors:
  public_finance_store:
    plugin: delta
    enabled: ${DRISHTI_LAKE_ENABLED:true}
    kinds: [pf-jurisdiction, budget-line, spending, debt, award]
    settings:
      layout:
        pf-jurisdiction: { search: true }
        budget-line: { search: true }
        spending: { search: true }
        debt: { search: true }
        award: { search: true }
      lake: public_finance
      lake-tables: public_finance.jurisdiction,public_finance.budget-line,public_finance.spending,public_finance.debt,public_finance.award
      mode.pf-jurisdiction: effective
      mode.budget-line: effective
      mode.spending: effective
      mode.debt: effective
      mode.award: effective
lake:
  tables:
    public_finance.jurisdiction:
      kind: pf-jurisdiction
      id: JURISDICTION_ID
      promote: [NAME, LEVEL, COUNTRY_ISO2, ADMIN1_ISO, CURRENCY]
''',
    'packs/public_finance/sutras/award.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: award
version: 1
libraries: [core@1]
description: "A procurement or grant award, one row per original and per modification."
doc:
  summary: "A procurement or grant award, one row per original and per modification."
  description: "One page per award: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "PFAW <id>"
  category: "Public finance"
  tags: ["award", "public_finance", "record"]
  use-when: "You have one award and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One award record; the page reads AWARD_ID, MODIFICATION_NO, JURISDICTION_ID, AWARD_DATE, AWARD_YEAR, AGENCY_CODE."
  example: "PFAW <id>"
  see-also: []
  keywords: ["award", "public_finance"]
  since: "0.1.0"
match: { kind: award, priority: 10 }
title: { pill: "Public finance · Award", id: $.AWARD_KEY, with: $.AWARD_KEY }
strip:
  - { label: "Award Id", bind: $.AWARD_ID }
  - { label: "Modification No", bind: $.MODIFICATION_NO }
  - { label: "Jurisdiction Id", bind: $.JURISDICTION_ID }
  - { label: "Award Date", bind: $.AWARD_DATE }
  - { label: "Award Year", bind: $.AWARD_YEAR }
  - { label: "Agency Code", bind: $.AGENCY_CODE }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/public_finance/sutras/budget-line.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: budget-line
version: 1
libraries: [core@1]
description: "A budget amount by function, year and type, as published."
doc:
  summary: "A budget amount by function, year and type, as published."
  description: "One page per budget line: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "PFBL <id>"
  category: "Public finance"
  tags: ["budget-line", "public_finance", "record"]
  use-when: "You have one budget line and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One budget-line record; the page reads JURISDICTION_ID, FISCAL_YEAR, FUNCTION_CODE, FUNCTION_NAME, LINE_TYPE, VERSION."
  example: "PFBL <id>"
  see-also: []
  keywords: ["budget-line", "public_finance"]
  since: "0.1.0"
match: { kind: budget-line, priority: 10 }
title: { pill: "Public finance · Budget line", id: $.BL_ID, with: $.BL_ID }
strip:
  - { label: "Jurisdiction Id", bind: $.JURISDICTION_ID }
  - { label: "Fiscal Year", bind: $.FISCAL_YEAR }
  - { label: "Function Code", bind: $.FUNCTION_CODE }
  - { label: "Function Name", bind: $.FUNCTION_NAME }
  - { label: "Line Type", bind: $.LINE_TYPE }
  - { label: "Version", bind: $.VERSION }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/public_finance/sutras/debt.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: debt
version: 1
libraries: [core@1]
description: "Debt outstanding of a jurisdiction by instrument at a date."
doc:
  summary: "Debt outstanding of a jurisdiction by instrument at a date."
  description: "One page per debt: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "PFDB <id>"
  category: "Public finance"
  tags: ["debt", "public_finance", "record"]
  use-when: "You have one debt and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One debt record; the page reads JURISDICTION_ID, INSTRUMENT, HOLDER_CLASS, OUTSTANDING_AMOUNT, CURRENCY."
  example: "PFDB <id>"
  see-also: []
  keywords: ["debt", "public_finance"]
  since: "0.1.0"
match: { kind: debt, priority: 10 }
title: { pill: "Public finance · Debt", id: $.DEBT_ID, with: $.DEBT_ID }
strip:
  - { label: "Jurisdiction Id", bind: $.JURISDICTION_ID }
  - { label: "Instrument", bind: $.INSTRUMENT }
  - { label: "Holder Class", bind: $.HOLDER_CLASS }
  - { label: "Outstanding Amount", bind: $.OUTSTANDING_AMOUNT, fmt: amount2 }
  - { label: "Currency", bind: $.CURRENCY }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/public_finance/sutras/pf-jurisdiction.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: pf-jurisdiction
version: 1
libraries: [core@1]
description: "A government whose finances are shown."
doc:
  summary: "A government whose finances are shown."
  description: "One page per jurisdiction: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "PFJU <id>"
  category: "Public finance"
  tags: ["jurisdiction", "public_finance", "record"]
  use-when: "You have one jurisdiction and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One jurisdiction record; the page reads NAME, LEVEL, COUNTRY_ISO2, ADMIN1_ISO, CURRENCY, FISCAL_YEAR_START_MMDD."
  example: "PFJU <id>"
  see-also: []
  keywords: ["jurisdiction", "public_finance"]
  since: "0.1.0"
match: { kind: pf-jurisdiction, priority: 10 }
title: { pill: "Public finance · Jurisdiction", id: $.JURISDICTION_ID, with: $.NAME }
strip:
  - { label: "Name", bind: $.NAME }
  - { label: "Level", bind: $.LEVEL }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
  - { label: "Currency", bind: $.CURRENCY }
  - { label: "Fiscal Year Start Mmdd", bind: $.FISCAL_YEAR_START_MMDD }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/public_finance/sutras/spending.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: spending
version: 1
libraries: [core@1]
description: "Spending of an agency in a month, as published."
doc:
  summary: "Spending of an agency in a month, as published."
  description: "One page per spending: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "PFSP <id>"
  category: "Public finance"
  tags: ["spending", "public_finance", "record"]
  use-when: "You have one spending and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One spending record; the page reads JURISDICTION_ID, AGENCY_CODE, AGENCY_NAME, PERIOD, FUNCTION_CODE, OBLIGATED_AMOUNT."
  example: "PFSP <id>"
  see-also: []
  keywords: ["spending", "public_finance"]
  since: "0.1.0"
match: { kind: spending, priority: 10 }
title: { pill: "Public finance · Spending", id: $.SPEND_ID, with: $.SPEND_ID }
strip:
  - { label: "Jurisdiction Id", bind: $.JURISDICTION_ID }
  - { label: "Agency Code", bind: $.AGENCY_CODE }
  - { label: "Agency Name", bind: $.AGENCY_NAME }
  - { label: "Period", bind: $.PERIOD }
  - { label: "Function Code", bind: $.FUNCTION_CODE }
  - { label: "Obligated Amount", bind: $.OBLIGATED_AMOUNT, fmt: amount2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'tests/public_finance.acceptance.yaml': '''acceptance:
  checks:
    - {name: public_finance is loaded, get: /modules/public_finance/commands}
''',
}}


#: the command line (cli/public_finance_cli.py), written from the one template by `python tools/modgen.py cli`
CLI = {
    "id": "public_finance",
    "domain": "public_finance",
    "title": "Public finance",
    "widths": [
        14,
        14
    ],
    "kinds": {
        "pf-jurisdiction": {
            "mnemonic": "PFJU",
            "key": [
                "JURISDICTION_ID"
            ],
            "label": "Jurisdiction"
        },
        "budget-line": {
            "mnemonic": "PFBL",
            "key": [
                "BL_ID"
            ],
            "label": "Budget line"
        },
        "spending": {
            "mnemonic": "PFSP",
            "key": [
                "SPEND_ID"
            ],
            "label": "Spending"
        },
        "debt": {
            "mnemonic": "PFDB",
            "key": [
                "DEBT_ID"
            ],
            "label": "Debt"
        },
        "award": {
            "mnemonic": "PFAW",
            "key": [
                "AWARD_KEY"
            ],
            "label": "Award"
        }
    }
}

if __name__ == "__main__":
    run(SPEC, MODULE)
