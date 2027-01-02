# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The specification of the climate_and_emissions module's generated content (tools/contentgen.py of this repository): one entry per file, the text after the
licence header or ``Dump`` (comment lines, data, line width). Change an entry, then run ``python modules/climate_and_emissions/tools/build_content.py``;
``--check`` lists every file that differs from this specification."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
from contentgen import Bare, Dump, run  # noqa: E402

SPEC = {"id": "climate_and_emissions", "files": {
    'tables/climate/climate.model.yaml': '''rachana: 3
model: climate_and_emissions
version: 1.0.0
title: Climate and emissions
description: "Sums and counts of the supplied figures of climate and emissions. Nothing is priced or modelled."
tags: [climate]
tables:
  emission_country: { table: bi.climate_emission_country, role: fact }
  emission_asset: { table: bi.climate_emission_asset, role: fact }
  hazard_zone: { table: bi.climate_hazard_zone, role: fact }
  corporate_emission: { table: bi.climate_corporate_emission, role: fact }
  financed_emission: { table: bi.climate_financed_emission, role: fact }
measures:
  Country emissions · Emissions kt: { expr: "sum(emission_country.EMISSIONS_KT)", format: amount0 }
  Country emissions · Rows: { expr: "count(emission_country)" }
  Facility emissions · Facility emissions t: { expr: "sum(emission_asset.EMISSIONS_T)", format: amount0 }
  Facility emissions · Facilities: { expr: "count(emission_asset)" }
  Hazard zone · Max rating: { expr: "max(hazard_zone.RATING)", format: price2 }
  Hazard zone · Zones: { expr: "count(hazard_zone)" }
  Corporate emissions · Reported tCO2e: { expr: "sum(corporate_emission.EMISSIONS_TCO2E)", format: amount0 }
  Corporate emissions · Reports: { expr: "count(corporate_emission)" }
  Financed emissions · Financed tCO2e: { expr: "sum(financed_emission.FINANCED_TCO2E)", format: amount0 }
  Financed emissions · Exposure: { expr: "sum(financed_emission.OUTSTANDING_AMOUNT)", format: amount0 }
  Financed emissions · Positions: { expr: "count(financed_emission)" }
''',
    'tables/climate/climate_corporate_emission.table.yaml': '''rachana: 3
table: bi.climate_corporate_emission
version: 1.0.0
title: "Climate and emissions: Corporate emissions"
description: "Emissions a company reports for one year and scope, as supplied."
endorsement: draft
tags: [climate, corporate-emission]
from: { kind: corporate-emission }
columns:
  CE_ID: { path: "$.CE_ID", type: string }
  PARTY_ID: { path: "$.PARTY_ID", type: string }
  PARTY_NAME: { path: "$.PARTY_NAME", type: string }
  PERIOD_YEAR: { path: "$.PERIOD_YEAR", type: integer }
  SCOPE: { path: "$.SCOPE", type: string }
  SCOPE3_CATEGORY: { path: "$.SCOPE3_CATEGORY", type: integer }
  EMISSIONS_TCO2E: { path: "$.EMISSIONS_TCO2E", type: decimal, format: amount2 }
  ASSURANCE: { path: "$.ASSURANCE", type: string }
  BOUNDARY_NOTE: { path: "$.BOUNDARY_NOTE", type: string }
  REVENUE_AMOUNT: { path: "$.REVENUE_AMOUNT", type: decimal, format: amount2 }
  REVENUE_CCY: { path: "$.REVENUE_CCY", type: string }
  SECTOR: { path: "$.SECTOR", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/climate/climate_emission_asset.table.yaml': '''rachana: 3
table: bi.climate_emission_asset
version: 1.0.0
title: "Climate and emissions: Facility emissions"
description: "Emissions of one facility, month and gas as estimated by the source; shown as supplied."
endorsement: draft
tags: [climate, emission-asset]
from: { kind: emission-asset }
columns:
  EA_ID: { path: "$.EA_ID", type: string }
  ASSET_ID: { path: "$.ASSET_ID", type: string }
  NAME: { path: "$.NAME", type: string }
  SECTOR: { path: "$.SECTOR", type: string }
  SUBSECTOR: { path: "$.SUBSECTOR", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  LAT: { path: "$.LAT", type: decimal, format: amount2 }
  LON: { path: "$.LON", type: decimal, format: amount2 }
  OWNER_NAME: { path: "$.OWNER_NAME", type: string }
  PERIOD: { path: "$.PERIOD", type: date }
  GAS: { path: "$.GAS", type: string }
  EMISSIONS_T: { path: "$.EMISSIONS_T", type: decimal, format: amount2 }
  CONFIDENCE: { path: "$.CONFIDENCE", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/climate/climate_emission_country.table.yaml': '''rachana: 3
table: bi.climate_emission_country
version: 1.0.0
title: "Climate and emissions: Country emissions"
description: "Emissions of one country, sector, gas and year as published by an inventory."
endorsement: draft
tags: [climate, emission-country]
from: { kind: emission-country }
rows: open
columns:
  EC_ID: { path: "$.EC_ID", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  YEAR: { path: "$.YEAR", type: integer }
  SECTOR: { path: "$.SECTOR", type: string }
  GAS: { path: "$.GAS", type: string }
  EMISSIONS_KT: { path: "$.EMISSIONS_KT", type: decimal, format: amount2 }
  SOURCE_VERSION: { path: "$.SOURCE_VERSION", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/climate/climate_financed_emission.table.yaml': '''rachana: 3
table: bi.climate_financed_emission
version: 1.0.0
title: "Climate and emissions: Financed emissions"
description: "Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here."
endorsement: draft
tags: [climate, financed-emission]
from: { kind: financed-emission }
columns:
  FE_ID: { path: "$.FE_ID", type: string }
  PORTFOLIO_ID: { path: "$.PORTFOLIO_ID", type: string }
  COUNTERPARTY_ID: { path: "$.COUNTERPARTY_ID", type: string }
  AS_OF: { path: "$.AS_OF", type: date }
  ASSET_CLASS: { path: "$.ASSET_CLASS", type: string }
  SECTOR: { path: "$.SECTOR", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  OUTSTANDING_AMOUNT: { path: "$.OUTSTANDING_AMOUNT", type: decimal, format: amount2 }
  CURRENCY: { path: "$.CURRENCY", type: string }
  ATTRIBUTION_FACTOR: { path: "$.ATTRIBUTION_FACTOR", type: decimal, format: amount2 }
  FINANCED_TCO2E: { path: "$.FINANCED_TCO2E", type: decimal, format: amount2 }
  DATA_QUALITY_SCORE: { path: "$.DATA_QUALITY_SCORE", type: integer }
  METHOD_NOTE: { path: "$.METHOD_NOTE", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/climate/climate_hazard_zone.table.yaml': '''rachana: 3
table: bi.climate_hazard_zone
version: 1.0.0
title: "Climate and emissions: Hazard zone"
description: "A hazard rating of a country or region for one peril, scenario and horizon, as published by an index."
endorsement: draft
tags: [climate, hazard-zone]
from: { kind: hazard-zone }
rows: open
columns:
  HZ_ID: { path: "$.HZ_ID", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  PERIL: { path: "$.PERIL", type: string }
  SCENARIO: { path: "$.SCENARIO", type: string }
  HORIZON_YEAR: { path: "$.HORIZON_YEAR", type: integer }
  RATING: { path: "$.RATING", type: decimal, format: amount2 }
  RATING_SCALE: { path: "$.RATING_SCALE", type: string }
  INDEX_NAME: { path: "$.INDEX_NAME", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'console/plugin.yaml': '''# The module's pages: a Sutra page per function, under /m/climate_and_emissions/. The landing page is the module's Home (module.yaml landing).
format: 2
module: climate_and_emissions
title: Climate and emissions
routes:
- id: clec
  path: /climate_and_emissions/emission-country/{id}
  sutra: climate_and_emissions/emission-country
  function: CLEC
  title: Country emissions
- id: clea
  path: /climate_and_emissions/emission-asset/{id}
  sutra: climate_and_emissions/emission-asset
  function: CLEA
  title: Facility emissions
- id: clhz
  path: /climate_and_emissions/hazard-zone/{id}
  sutra: climate_and_emissions/hazard-zone
  function: CLHZ
  title: Hazard zone
- id: clco
  path: /climate_and_emissions/corporate-emission/{id}
  sutra: climate_and_emissions/corporate-emission
  function: CLCO
  title: Corporate emissions
- id: clfe
  path: /climate_and_emissions/financed-emission/{id}
  sutra: climate_and_emissions/financed-emission
  function: CLFE
  title: Financed emissions
home:
  cards:
  - {title: "Climate and emissions", route: clec, open: first, cmd: "CLEC"}
api:                         # the endpoints its pages may call at /m/climate_and_emissions/api/..., forwarded to /api/v1/climate_and_emissions/... as the person; this module has no server part, so none
  proxy: []
''',
    'data/needs.yaml': Dump('# The kinds the module reads (its own, then those of the modules it joins to); the site binds each to its own connectors (config/bindings.yaml).\n', {'needs': [{'kind': 'emission-country', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'emission-asset', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'hazard-zone', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'corporate-emission', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'financed-emission', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'country', 'module': 'geography', 'contract': '>=1.0 <2', 'required': True},
           {'kind': 'admin1', 'module': 'geography', 'contract': '>=1.0 <2', 'required': True},
           {'kind': 'party', 'module': 'reference_data', 'contract': '>=1.0 <2', 'required': False}]}, 80),
    'docs/help.yaml': Dump("# The module's Help section: its guides and its Knowledge page.\n", {'sections': [{'id': 'climate_and_emissions',
               'title': 'Climate and emissions',
               'pages': [{'title': 'Guide', 'file': 'GUIDE.md'},
                         {'title': 'Tutorial', 'file': 'TUTORIAL.md'},
                         {'title': 'Data guide', 'file': 'DATA_GUIDE.md'},
                         {'title': 'Knowledge', 'file': 'knowledge/climate_and_emissions.md'}]}]}, 80),
    'docs/knowledge/glossary.yaml': '''# The module's glossary: one entry per term (same entry form as the platform's Knowledge glossary); the module's Knowledge page shows them.
domains:
  climate: { page: climate_and_emissions.md, title: Climate and emissions }
terms:
  - term: Scope 1
    domain: climate
    meaning: "Direct emissions from sources the reporter owns or controls; shown as the reporter supplied them."
  - term: Scope 2
    domain: climate
    meaning: "Emissions from purchased energy, reported by a location-based or a market-based method (both kept as supplied)."
  - term: Scope 3
    domain: climate
    meaning: "Other indirect emissions in the value chain, in 15 categories, as the reporter supplied them."
  - term: CO2e
    domain: climate
    meaning: "Carbon-dioxide equivalent: a total as supplied by the source; this module never converts gases."
  - term: Financed emissions
    domain: climate
    meaning: "The emissions attributed to a lender through its exposure to a counterparty; the attribution and the tonnes are supplied, not computed."
  - term: PCAF score
    domain: climate
    meaning: "A 1 to 5 data-quality score of a financed-emissions figure, as supplied."
  - term: Attribution factor
    domain: climate
    meaning: "The share of a counterparty's emissions assigned to the lender, as supplied."
''',
    'homes/climate_and_emissions.home.yaml': '''# The module's landing Home (module.yaml landing), made from the generic Home template (docs/architecture/ROLE_HOME_SUTRAS.md 7).
home: climate_and_emissions
title: Climate overview
description: "Emissions and hazard by place, financed emissions by sector; every figure as supplied"
modules: [ climate_and_emissions ]
template: home@1
arrange: allow
measures: climate_and_emissions.measures.yaml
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
    'homes/climate_and_emissions.measures.yaml': '''# What the Home follows: the freshness of this module's tables (the platform's own counts).
home: climate_and_emissions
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
  - { mnemonic: "CLEC", about: "Country emissions" }
  - { mnemonic: "CLEA", about: "Facility emissions" }
  - { mnemonic: "CLHZ", about: "Hazard zone" }
  - { mnemonic: "CLCO", about: "Corporate emissions" }
  - { mnemonic: "CLFE", about: "Financed emissions" }
''',
    'homes/climate_and_emissions.panels.yaml': '''# The module's panel for the Home template: the first kind's rows, as supplied (the table is the module's BI table).
panels:
  summary:
    tables: [ climate_emission_country ]
    place: { rows: 12, open: "CLEC" }
    sutra:
      kind: table
      title: "Country emissions · ${size($.climate_emission_country)}"
      search: false
      rows: "$.climate_emission_country"
      empty: "No country emissions rows are loaded"
      columns:
        - { label: "Country Iso2", bind: "@.COUNTRY_ISO2" }
        - { label: "Sector", bind: "@.SECTOR" }
        - { label: "Gas", bind: "@.GAS" }
        - { label: "Year", bind: "@.YEAR" }
        - { label: "Emissions Kt", bind: "@.EMISSIONS_KT" }
''',
    'lakes/climate.yaml': '''# The climate lake of the climate_and_emissions module: Delta tables <domain>/<kind> under the lake root, partitioned by business_date (docs/DATA_GUIDE.md).
# The root comes from the app's .ini ([lake.*] root) or the data folder; nothing loaded here is committed.
lake: climate
format: delta
root: ${lake.data.dir:${drishti.data.dir}}/delta/climate
defaults: {load-mode: replace}
tables:
  climate.emission-country:
    uri: "${lake.root}/climate/emission-country"
    format: delta
    contract: emission-country@1
    id: EC_ID
    promote: [COUNTRY_ISO2, SECTOR, GAS, YEAR, EMISSIONS_KT]
    retention: 260
  climate.emission-asset:
    uri: "${lake.root}/climate/emission-asset"
    format: delta
    contract: emission-asset@1
    id: EA_ID
    promote: [NAME, SECTOR, COUNTRY_ISO2, PERIOD, GAS, EMISSIONS_T]
    retention: 260
  climate.hazard-zone:
    uri: "${lake.root}/climate/hazard-zone"
    format: delta
    contract: hazard-zone@1
    id: HZ_ID
    promote: [COUNTRY_ISO2, ADMIN1_ISO, PERIL, SCENARIO, HORIZON_YEAR, RATING]
    retention: 260
  climate.corporate-emission:
    uri: "${lake.root}/climate/corporate-emission"
    format: delta
    contract: corporate-emission@1
    id: CE_ID
    promote: [PARTY_ID, PARTY_NAME, PERIOD_YEAR, SCOPE, EMISSIONS_TCO2E, SECTOR]
    retention: 260
  climate.financed-emission:
    uri: "${lake.root}/climate/financed-emission"
    format: delta
    contract: financed-emission@1
    id: FE_ID
    promote: [PORTFOLIO_ID, COUNTERPARTY_ID, ASSET_CLASS, SECTOR, OUTSTANDING_AMOUNT, FINANCED_TCO2E]
    retention: 260
''',
    'lenses/climate_and_emissions.yaml': '''# The Climate and emissions lens: a workspace that arranges what the distribution has (LENSES.md); it never hides anything.
edition: climate_and_emissions
title: Drishti Climate
description: Emissions, hazard and financed emissions on the map, as supplied

menus:
  top: [views, climate, bi, admin, help]
  views: [terminal, search, forms, functions, datamap, data, reports, workspaces, monitors, alerts]
  help: [help-centre, knowledge, install, about]
  footer: [help, about, release-notes]
  placeholder: "CLEC <id>, CLEA <id> …  then <GO>"

home:
  home: climate_and_emissions
  sections: { stats: off, grammar: off, pipeline: off, capabilities: off, views: off }
''',
    'module.yaml': '''# The climate_and_emissions module's manifest (docs/GUIDE.md): content (packs, lenses, homes, BI, console parts) and a thin Java entry; no server logic.
format: 1
id: climate_and_emissions
version: 0.1.3
title: Climate and emissions
about: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
domain: climate
origin: first-party
publisher:
  id: drishti
  name: Ashutosh Sinha
licence:
  feature: climate_and_emissions
kernel: '>=1.0 <2.0'
rachana: '>=1.0'
contracts: '>=1.0'
plugin-api: '>=2.0'
elements: '>=5.0 <6'
landing: home:climate_and_emissions   # the Home that opens first for `module climate_and_emissions` and in the module switcher
requires:
  geography: ">=0.1 <1"
  optional:
    economics: ">=1.0"
    reference_data: ">=1.0 <2"
provides:
  kinds:
    climate_and_emissions:
    - emission-country
    - emission-asset
    - hazard-zone
    - corporate-emission
    - financed-emission
packs:
  folder: packs
  list:
  - climate_and_emissions
data:
  needs: data/needs.yaml
cli:
- cli/climate_and_emissions_cli.py
lenses: lenses/climate_and_emissions.yaml
console:
  plugin: console/plugin.yaml
  menus:
  - id: climate
    domain: climate
    label: Climate
    icon: cloud-haze
    subject: true
    columns:
    - title: Climate and emissions
      items:
      - id: clec
        cmd: CLEC
        icon: table
        label: Country emissions
        desc: Emissions of one country, sector, gas and year as published by an inventory.
      - id: clea
        cmd: CLEA
        icon: table
        label: Facility emissions
        desc: Emissions of one facility, month and gas as estimated by the source; shown as supplied.
      - id: clhz
        cmd: CLHZ
        icon: table
        label: Hazard zone
        desc: A hazard rating of a country or region for one peril, scenario and horizon, as published by an index.
      - id: clco
        cmd: CLCO
        icon: table
        label: Corporate emissions
        desc: Emissions a company reports for one year and scope, as supplied.
      - id: clfe
        cmd: CLFE
        icon: table
        label: Financed emissions
        desc: Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here.
functions:
- word: CLEC
- word: CLEA
- word: CLHZ
- word: CLCO
- word: CLFE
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
  - climate
resources:
  memory-mb: 32
''',
    'packs/climate_and_emissions/config/about.yaml': '''about: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
intro:
  refresh: tools/generate_data.py
  sources:
    - {name: Synthetic generator (tools/generate_data.py), licence: Proprietary (part of Drishti); fictitious figures, internal-only: false, used-for: every committed test file}
    - {name: "EDGAR, Climate TRACE and hazard indices (refresh scripts planned)", licence: "attribution or CC BY 4.0 (check the current terms before any data is committed)", internal-only: true, used-for: "emission-country, emission-asset and hazard-zone"}
  sections:
    What it is: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
    Data sources and licences: "The committed test data is synthetic, from a seeded generator. The public sources are one planned refresh script each and are never combined; their terms are re-checked before any data is committed."
''',
    'packs/climate_and_emissions/contracts/corporate-emission.contract.yaml': '''# Data contract of the corporate-emission kind (command CLCO).
kind: corporate-emission
mnemonic: CLCO
pack: climate_and_emissions
version: '1.0'
class: transactional
status: draft
title: Corporate emissions
description: "Emissions a company reports for one year and scope, as supplied."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per corporate-emission per business date, keyed by CE_ID.
key:
- CE_ID
id-pattern:
- ^CLM-CE-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: climate.corporate-emission
  test-data:
  - data/testdata/climate/corporate-emission
fields:
- name: CE_ID
  type: id
  presence: required
  description: "CLM-CE- with party, year, scope and category."
  example: "CLM-CE-CP0000-2023-1"
  pattern: "^CLM-CE-"
- name: PARTY_ID
  type: id
  presence: required
  description: "The reporting party (a reference_data party when bound)."
  example: "CP0000"
  link: "party"
- name: PARTY_NAME
  type: text
  presence: optional
  description: "Name for display when the party is unbound."
  example: "Example Corp 0"
- name: PERIOD_YEAR
  type: integer
  presence: required
  description: "Reporting year."
  example: 2023
- name: SCOPE
  type: code
  presence: required
  description: "1, 2-LOCATION, 2-MARKET or 3."
  example: "1"
- name: SCOPE3_CATEGORY
  type: integer
  presence: optional
  description: "1 to 15, only when SCOPE is 3."
- name: EMISSIONS_TCO2E
  type: amount
  presence: required
  description: "Tonnes CO2e, as reported."
  example: 391803.1
  unit: "tCO2e"
- name: ASSURANCE
  type: code
  presence: optional
  description: "none, limited or reasonable."
  example: "reasonable"
- name: BOUNDARY_NOTE
  type: text
  presence: optional
  description: "The reporting boundary as stated."
- name: REVENUE_AMOUNT
  type: amount
  presence: optional
  description: "Revenue as supplied, for an intensity shown beside the total."
  example: 12363849048.0
- name: REVENUE_CCY
  type: code
  presence: optional
  description: "Revenue currency."
  example: "USD"
- name: SECTOR
  type: code
  presence: optional
  description: "Sector label as supplied."
  example: "power"
- name: COUNTRY_ISO2
  type: code
  presence: optional
  description: "Domicile."
  example: "PL"
  link: "country"
''',
    'packs/climate_and_emissions/contracts/emission-asset.contract.yaml': '''# Data contract of the emission-asset kind (command CLEA).
kind: emission-asset
mnemonic: CLEA
pack: climate_and_emissions
version: '1.0'
class: fundamental
status: draft
title: Facility emissions
description: "Emissions of one facility, month and gas as estimated by the source; shown as supplied."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per emission-asset per business date, keyed by EA_ID.
key:
- EA_ID
id-pattern:
- ^CLM-EA-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: climate.emission-asset
  test-data:
  - data/testdata/climate/emission-asset
fields:
- name: EA_ID
  type: id
  presence: required
  description: "CLM-EA- with the asset, period and gas."
  example: "CLM-EA-A0000-202608-CO2"
  pattern: "^CLM-EA-"
- name: ASSET_ID
  type: text
  presence: required
  description: "The source asset id."
  example: "A0000"
- name: NAME
  type: text
  presence: required
  description: "Facility name as published."
  example: "Synthetic power plant 0"
- name: SECTOR
  type: code
  presence: required
  description: "Sector of the facility."
  example: "power"
- name: SUBSECTOR
  type: code
  presence: optional
  description: "Subsector (for example coal, gas)."
  example: "blast-furnace"
- name: COUNTRY_ISO2
  type: code
  presence: required
  description: "Country of the facility."
  example: "CA"
  pattern: "^[A-Z]{2}$"
  link: "country"
- name: ADMIN1_ISO
  type: code
  presence: optional
  description: "ISO 3166-2 region."
  example: "CA-ON"
  link: "admin1"
- name: LAT
  type: amount
  presence: required
  description: "Latitude in degrees."
  example: -33.581
  unit: "degrees"
- name: LON
  type: amount
  presence: required
  description: "Longitude in degrees."
  example: -6.065
  unit: "degrees"
- name: OWNER_NAME
  type: text
  presence: optional
  description: "Owner as published (a name, not matched to a party)."
  example: "Example Holdings 29"
- name: PERIOD
  type: date
  presence: required
  description: "First day of the month."
  example: "2026-08-01"
- name: GAS
  type: code
  presence: required
  description: "CO2, CH4, N2O or CO2E."
  example: "CO2"
- name: EMISSIONS_T
  type: amount
  presence: required
  description: "Emissions in tonnes, as supplied by the source."
  example: 18034.7
  unit: "t"
- name: CONFIDENCE
  type: code
  presence: optional
  description: "The source confidence class."
  example: "high"
''',
    'packs/climate_and_emissions/contracts/emission-country.contract.yaml': '''# Data contract of the emission-country kind (command CLEC).
kind: emission-country
mnemonic: CLEC
pack: climate_and_emissions
version: '1.0'
class: fundamental
status: draft
title: Country emissions
description: "Emissions of one country, sector, gas and year as published by an inventory."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per emission-country per business date, keyed by EC_ID.
key:
- EC_ID
id-pattern:
- ^CLM-EC-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: climate.emission-country
  test-data:
  - data/testdata/climate/emission-country
fields:
- name: EC_ID
  type: id
  presence: required
  description: "CLM-EC- with country, sector, gas and year."
  example: "CLM-EC-US-POWER-CO2-2021"
  pattern: "^CLM-EC-"
- name: COUNTRY_ISO2
  type: code
  presence: required
  description: "ISO 3166-1 alpha-2 country code."
  example: "US"
  pattern: "^[A-Z]{2}$"
  link: "country"
- name: YEAR
  type: integer
  presence: required
  description: "Calendar year of the emission."
  example: 2021
- name: SECTOR
  type: code
  presence: required
  description: "Inventory sector (power, industry, transport, buildings, agriculture, waste, fuel-exploitation, other)."
  example: "power"
- name: GAS
  type: code
  presence: required
  description: "CO2, CH4, N2O, F-GAS or CO2E (CO2E as supplied by the source, never converted here)."
  example: "CO2"
- name: EMISSIONS_KT
  type: amount
  presence: required
  description: "Emissions in kilotonnes, as published."
  example: 1161.8
  unit: "kt"
- name: SOURCE_VERSION
  type: text
  presence: required
  description: "The inventory release the figure came from."
  example: "synthetic-v1"
''',
    'packs/climate_and_emissions/contracts/financed-emission.contract.yaml': '''# Data contract of the financed-emission kind (command CLFE).
kind: financed-emission
mnemonic: CLFE
pack: climate_and_emissions
version: '1.0'
class: transactional
status: draft
title: Financed emissions
description: "Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per financed-emission per business date, keyed by FE_ID.
key:
- FE_ID
id-pattern:
- ^CLM-FE-
dated-by: business_date
cadence:
  frequency: quarterly
  due: review
binding-hint:
  lake-table: climate.financed-emission
  test-data:
  - data/testdata/climate/financed-emission
fields:
- name: FE_ID
  type: id
  presence: required
  description: "CLM-FE- with portfolio, counterparty and as-of date."
  example: "CLM-FE-CORP-BOOK-CP0000-2026-11-30"
  pattern: "^CLM-FE-"
- name: PORTFOLIO_ID
  type: code
  presence: required
  description: "The customer portfolio or book."
  example: "CORP-BOOK"
- name: COUNTERPARTY_ID
  type: id
  presence: required
  description: "The counterparty (a reference_data party when bound)."
  example: "CP0000"
  link: "party"
- name: AS_OF
  type: date
  presence: required
  description: "The position date."
  example: "2026-11-30"
- name: ASSET_CLASS
  type: code
  presence: required
  description: "loans, bonds, equity, project-finance or mortgages."
  example: "loans"
- name: SECTOR
  type: code
  presence: optional
  description: "Sector as supplied."
  example: "power"
- name: COUNTRY_ISO2
  type: code
  presence: optional
  description: "Country."
  example: "PL"
  link: "country"
- name: OUTSTANDING_AMOUNT
  type: amount
  presence: required
  description: "The exposure, as supplied."
  example: 32603952.0
- name: CURRENCY
  type: code
  presence: required
  description: "Currency of the exposure."
  example: "USD"
- name: ATTRIBUTION_FACTOR
  type: amount
  presence: optional
  description: "Share of the counterparty emissions assigned to the lender, as supplied."
  example: 0.0778
- name: FINANCED_TCO2E
  type: amount
  presence: optional
  description: "Financed emissions in tonnes CO2e, as supplied."
  example: 51747.7
  unit: "tCO2e"
- name: DATA_QUALITY_SCORE
  type: integer
  presence: optional
  description: "1 to 5, as supplied."
  example: 5
- name: METHOD_NOTE
  type: text
  presence: optional
  description: "The customer method reference."
  example: "synthetic"
''',
    'packs/climate_and_emissions/contracts/hazard-zone.contract.yaml': '''# Data contract of the hazard-zone kind (command CLHZ).
kind: hazard-zone
mnemonic: CLHZ
pack: climate_and_emissions
version: '1.0'
class: fundamental
status: draft
title: Hazard zone
description: "A hazard rating of a country or region for one peril, scenario and horizon, as published by an index."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per hazard-zone per business date, keyed by HZ_ID.
key:
- HZ_ID
id-pattern:
- ^CLM-HZ-
dated-by: business_date
cadence:
  frequency: annual
  due: review
binding-hint:
  lake-table: climate.hazard-zone
  test-data:
  - data/testdata/climate/hazard-zone
fields:
- name: HZ_ID
  type: id
  presence: required
  description: "CLM-HZ- with place, peril, scenario and horizon."
  example: "CLM-HZ-US-flood-current-2026"
  pattern: "^CLM-HZ-"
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
  description: "Region; empty for a country-level rating."
  link: "admin1"
- name: PERIL
  type: code
  presence: required
  description: "flood, cyclone, wildfire, heat, drought, sea-level or earthquake."
  example: "flood"
- name: SCENARIO
  type: code
  presence: required
  description: "current or the scenario the source names."
  example: "current"
- name: HORIZON_YEAR
  type: integer
  presence: required
  description: "The year the rating refers to."
  example: 2026
- name: RATING
  type: amount
  presence: required
  description: "The index value, as published."
  example: 5.3
- name: RATING_SCALE
  type: text
  presence: required
  description: "The source scale (for example 0-10); ratings of different scales are never mixed."
  example: "0-10"
- name: INDEX_NAME
  type: text
  presence: required
  description: "The source index."
  example: "synthetic-hazard-index"
''',
    'packs/climate_and_emissions/pack.yaml': '''# Climate and emissions pack of the climate_and_emissions module: Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled).
pack: climate_and_emissions
domain: climate
version: 0.1.3
code: CLM
title: Climate and emissions
description: "Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled)"
kinds:
- emission-country
- emission-asset
- hazard-zone
- corporate-emission
- financed-emission
sutras: sutras
mnemonics:
  CLEC:
    kind: emission-country
    label: Country emissions
  CLEA:
    kind: emission-asset
    label: Facility emissions
  CLHZ:
    kind: hazard-zone
    label: Hazard zone
  CLCO:
    kind: corporate-emission
    label: Corporate emissions
  CLFE:
    kind: financed-emission
    label: Financed emissions
graph:
  id-patterns:
    - {pattern: ^CLM-EC-, kind: emission-country}
    - {pattern: ^CLM-EA-, kind: emission-asset}
    - {pattern: ^CLM-HZ-, kind: hazard-zone}
    - {pattern: ^CLM-CE-, kind: corporate-emission}
    - {pattern: ^CLM-FE-, kind: financed-emission}
  fields:
    COUNTRY_ISO2:
      kind: country
      label: Country iso2
    ADMIN1_ISO:
      kind: admin1
      label: Admin1 iso
    PARTY_ID:
      kind: party
      label: Party Id
    COUNTERPARTY_ID:
      kind: party
      label: Counterparty Id
connectors:
  climate_and_emissions_store:
    plugin: delta
    enabled: ${DRISHTI_LAKE_ENABLED:true}
    kinds: [emission-country, emission-asset, hazard-zone, corporate-emission, financed-emission]
    settings:
      layout:
        emission-country: { search: true }
        emission-asset: { search: true }
        hazard-zone: { search: true }
        corporate-emission: { search: true }
        financed-emission: { search: true }
      lake: climate
      lake-tables: climate.emission-country,climate.emission-asset,climate.hazard-zone,climate.corporate-emission,climate.financed-emission
      mode.emission-country: effective
      mode.emission-asset: effective
      mode.hazard-zone: effective
      mode.corporate-emission: effective
      mode.financed-emission: effective
''',
    'packs/climate_and_emissions/sutras/corporate-emission.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: corporate-emission
version: 1
libraries: [core@1]
description: "Emissions a company reports for one year and scope, as supplied."
doc:
  summary: "Emissions a company reports for one year and scope, as supplied."
  description: "One page per corporate emissions: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "CLCO <id>"
  category: "Climate and emissions"
  tags: ["corporate-emission", "climate", "record"]
  use-when: "You have one corporate emissions and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One corporate-emission record; the page reads PARTY_ID, PARTY_NAME, PERIOD_YEAR, SCOPE, SCOPE3_CATEGORY, EMISSIONS_TCO2E."
  example: "CLCO <id>"
  see-also: []
  keywords: ["corporate-emission", "climate"]
  since: "0.1.0"
match: { kind: corporate-emission, priority: 10 }
title: { pill: "Climate and emissions · Corporate emissions", id: $.CE_ID, with: $.CE_ID }
strip:
  - { label: "Party Id", bind: $.PARTY_ID }
  - { label: "Party Name", bind: $.PARTY_NAME }
  - { label: "Period Year", bind: $.PERIOD_YEAR }
  - { label: "Scope", bind: $.SCOPE }
  - { label: "Scope3 Category", bind: $.SCOPE3_CATEGORY }
  - { label: "Emissions Tco2E", bind: $.EMISSIONS_TCO2E, fmt: amount2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/climate_and_emissions/sutras/emission-asset.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: emission-asset
version: 1
libraries: [core@1]
description: "Emissions of one facility, month and gas as estimated by the source; shown as supplied."
doc:
  summary: "Emissions of one facility, month and gas as estimated by the source; shown as supplied."
  description: "One page per facility emissions: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "CLEA <id>"
  category: "Climate and emissions"
  tags: ["emission-asset", "climate", "record"]
  use-when: "You have one facility emissions and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One emission-asset record; the page reads ASSET_ID, NAME, SECTOR, SUBSECTOR, COUNTRY_ISO2, ADMIN1_ISO."
  example: "CLEA <id>"
  see-also: []
  keywords: ["emission-asset", "climate"]
  since: "0.1.0"
match: { kind: emission-asset, priority: 10 }
title: { pill: "Climate and emissions · Facility emissions", id: $.EA_ID, with: $.NAME }
strip:
  - { label: "Asset Id", bind: $.ASSET_ID }
  - { label: "Name", bind: $.NAME }
  - { label: "Sector", bind: $.SECTOR }
  - { label: "Subsector", bind: $.SUBSECTOR }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/climate_and_emissions/sutras/emission-country.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: emission-country
version: 1
libraries: [core@1]
description: "Emissions of one country, sector, gas and year as published by an inventory."
doc:
  summary: "Emissions of one country, sector, gas and year as published by an inventory."
  description: "One page per country emissions: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "CLEC <id>"
  category: "Climate and emissions"
  tags: ["emission-country", "climate", "record"]
  use-when: "You have one country emissions and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One emission-country record; the page reads COUNTRY_ISO2, YEAR, SECTOR, GAS, EMISSIONS_KT, SOURCE_VERSION."
  example: "CLEC <id>"
  see-also: []
  keywords: ["emission-country", "climate"]
  since: "0.1.0"
match: { kind: emission-country, priority: 10 }
title: { pill: "Climate and emissions · Country emissions", id: $.EC_ID, with: $.EC_ID }
strip:
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Year", bind: $.YEAR }
  - { label: "Sector", bind: $.SECTOR }
  - { label: "Gas", bind: $.GAS }
  - { label: "Emissions Kt", bind: $.EMISSIONS_KT, fmt: amount2 }
  - { label: "Source Version", bind: $.SOURCE_VERSION }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/climate_and_emissions/sutras/financed-emission.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: financed-emission
version: 1
libraries: [core@1]
description: "Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here."
doc:
  summary: "Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here."
  description: "One page per financed emissions: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "CLFE <id>"
  category: "Climate and emissions"
  tags: ["financed-emission", "climate", "record"]
  use-when: "You have one financed emissions and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One financed-emission record; the page reads PORTFOLIO_ID, COUNTERPARTY_ID, AS_OF, ASSET_CLASS, SECTOR, COUNTRY_ISO2."
  example: "CLFE <id>"
  see-also: []
  keywords: ["financed-emission", "climate"]
  since: "0.1.0"
match: { kind: financed-emission, priority: 10 }
title: { pill: "Climate and emissions · Financed emissions", id: $.FE_ID, with: $.FE_ID }
strip:
  - { label: "Portfolio Id", bind: $.PORTFOLIO_ID }
  - { label: "Counterparty Id", bind: $.COUNTERPARTY_ID }
  - { label: "As Of", bind: $.AS_OF }
  - { label: "Asset Class", bind: $.ASSET_CLASS }
  - { label: "Sector", bind: $.SECTOR }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/climate_and_emissions/sutras/hazard-zone.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: hazard-zone
version: 1
libraries: [core@1]
description: "A hazard rating of a country or region for one peril, scenario and horizon, as published by an index."
doc:
  summary: "A hazard rating of a country or region for one peril, scenario and horizon, as published by an index."
  description: "One page per hazard zone: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "CLHZ <id>"
  category: "Climate and emissions"
  tags: ["hazard-zone", "climate", "record"]
  use-when: "You have one hazard zone and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One hazard-zone record; the page reads COUNTRY_ISO2, ADMIN1_ISO, PERIL, SCENARIO, HORIZON_YEAR, RATING."
  example: "CLHZ <id>"
  see-also: []
  keywords: ["hazard-zone", "climate"]
  since: "0.1.0"
match: { kind: hazard-zone, priority: 10 }
title: { pill: "Climate and emissions · Hazard zone", id: $.HZ_ID, with: $.HZ_ID }
strip:
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
  - { label: "Peril", bind: $.PERIL }
  - { label: "Scenario", bind: $.SCENARIO }
  - { label: "Horizon Year", bind: $.HORIZON_YEAR }
  - { label: "Rating", bind: $.RATING, fmt: amount2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'tests/climate_and_emissions.acceptance.yaml': '''acceptance:
  checks:
    - {name: climate_and_emissions is loaded, get: /modules/climate_and_emissions/commands}
''',
}}


#: the command line (cli/climate_and_emissions_cli.py), written from the one template by `python tools/modgen.py cli`
CLI = {
    "id": "climate_and_emissions",
    "domain": "climate",
    "title": "Climate and emissions",
    "widths": [
        14,
        14
    ],
    "kinds": {
        "emission-country": {
            "mnemonic": "CLEC",
            "key": [
                "EC_ID"
            ],
            "label": "Country emissions"
        },
        "emission-asset": {
            "mnemonic": "CLEA",
            "key": [
                "EA_ID"
            ],
            "label": "Facility emissions"
        },
        "hazard-zone": {
            "mnemonic": "CLHZ",
            "key": [
                "HZ_ID"
            ],
            "label": "Hazard zone"
        },
        "corporate-emission": {
            "mnemonic": "CLCO",
            "key": [
                "CE_ID"
            ],
            "label": "Corporate emissions"
        },
        "financed-emission": {
            "mnemonic": "CLFE",
            "key": [
                "FE_ID"
            ],
            "label": "Financed emissions"
        }
    }
}

if __name__ == "__main__":
    run(SPEC, MODULE)
