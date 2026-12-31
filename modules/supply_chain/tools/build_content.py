# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The specification of the supply_chain module's generated content (tools/contentgen.py of this repository): one entry per file, the text after the
licence header or ``Dump`` (comment lines, data, line width). Change an entry, then run ``python modules/supply_chain/tools/build_content.py``;
``--check`` lists every file that differs from this specification."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
from contentgen import Bare, Dump, run  # noqa: E402

SPEC = {"id": "supply_chain", "files": {
    'tables/supply_chain/supply_chain.model.yaml': '''rachana: 3
model: supply_chain
version: 1.0.0
title: Supply chain
description: "Sums and counts of the supplied figures of supply chain. Nothing is priced or modelled."
tags: [supply_chain]
tables:
  supplier: { table: bi.supply_chain_supplier, role: fact }
  item: { table: bi.supply_chain_item, role: fact }
  node: { table: bi.supply_chain_node, role: fact }
  order_line: { table: bi.supply_chain_order_line, role: fact }
  shipment: { table: bi.supply_chain_shipment, role: fact }
  stock: { table: bi.supply_chain_stock, role: fact }
measures:
  Supplier · Suppliers: { expr: "count(supplier)" }
  Item · Items: { expr: "count(item)" }
  Network node · Nodes: { expr: "count(node)" }
  Order line · Ordered qty: { expr: "sum(order_line.ORDERED_QTY)", format: amount0 }
  Order line · Delivered qty: { expr: "sum(order_line.DELIVERED_QTY)", format: amount0 }
  Order line · Lines: { expr: "count(order_line)" }
  Shipment · Shipped qty: { expr: "sum(shipment.SHIPPED_QTY)", format: amount0 }
  Shipment · Shipments: { expr: "count(shipment)" }
  Stock position · On hand: { expr: "sum(stock.ON_HAND_QTY)", format: amount0 }
  Stock position · Positions: { expr: "count(stock)" }
''',
    'tables/supply_chain/supply_chain_item.table.yaml': '''rachana: 3
table: bi.supply_chain_item
version: 1.0.0
title: "Supply chain: Item"
description: "A stock item."
endorsement: draft
tags: [supply_chain, item]
from: { kind: item }
columns:
  ITEM_ID: { path: "$.ITEM_ID", type: string }
  DESCRIPTION: { path: "$.DESCRIPTION", type: string }
  ITEM_GROUP: { path: "$.ITEM_GROUP", type: string }
  UOM: { path: "$.UOM", type: string }
  UNIT_COST: { path: "$.UNIT_COST", type: decimal, format: amount2 }
  COST_CCY: { path: "$.COST_CCY", type: string }
  SHELF_LIFE_DAYS: { path: "$.SHELF_LIFE_DAYS", type: integer }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/supply_chain/supply_chain_node.table.yaml': '''rachana: 3
table: bi.supply_chain_node
version: 1.0.0
title: "Supply chain: Network node"
description: "A plant, warehouse, store, port or site of the network."
endorsement: draft
tags: [supply_chain, node]
from: { kind: node }
columns:
  NODE_ID: { path: "$.NODE_ID", type: string }
  NAME: { path: "$.NAME", type: string }
  NODE_TYPE: { path: "$.NODE_TYPE", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  CITY_ID: { path: "$.CITY_ID", type: string }
  LAT: { path: "$.LAT", type: decimal, format: amount2 }
  LON: { path: "$.LON", type: decimal, format: amount2 }
  TZ_NAME: { path: "$.TZ_NAME", type: string }
  UNLOCODE: { path: "$.UNLOCODE", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/supply_chain/supply_chain_order_line.table.yaml': '''rachana: 3
table: bi.supply_chain_order_line
version: 1.0.0
title: "Supply chain: Order line"
description: "One line of an order with its promised and delivered dates and quantities."
endorsement: draft
tags: [supply_chain, order-line]
from: { kind: order-line }
columns:
  ORDER_LINE_ID: { path: "$.ORDER_LINE_ID", type: string }
  ORDER_ID: { path: "$.ORDER_ID", type: string }
  LINE_NO: { path: "$.LINE_NO", type: integer }
  ORDER_TYPE: { path: "$.ORDER_TYPE", type: string }
  SUPPLIER_ID: { path: "$.SUPPLIER_ID", type: string }
  ITEM_ID: { path: "$.ITEM_ID", type: string }
  SHIP_FROM_NODE_ID: { path: "$.SHIP_FROM_NODE_ID", type: string }
  SHIP_TO_NODE_ID: { path: "$.SHIP_TO_NODE_ID", type: string }
  ORDER_DATE: { path: "$.ORDER_DATE", type: date }
  PROMISED_DATE: { path: "$.PROMISED_DATE", type: date }
  ORDERED_QTY: { path: "$.ORDERED_QTY", type: decimal, format: amount2 }
  DELIVERED_QTY: { path: "$.DELIVERED_QTY", type: decimal, format: amount2 }
  DELIVERED_DATE: { path: "$.DELIVERED_DATE", type: date }
  STATUS: { path: "$.STATUS", type: string }
  UNIT_PRICE: { path: "$.UNIT_PRICE", type: decimal, format: amount2 }
  PRICE_CCY: { path: "$.PRICE_CCY", type: string }
  INCOTERM: { path: "$.INCOTERM", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/supply_chain/supply_chain_shipment.table.yaml': '''rachana: 3
table: bi.supply_chain_shipment
version: 1.0.0
title: "Supply chain: Shipment"
description: "One shipment (or the part of it for one order line)."
endorsement: draft
tags: [supply_chain, shipment]
from: { kind: shipment }
columns:
  SHIPMENT_ID: { path: "$.SHIPMENT_ID", type: string }
  ORDER_LINE_ID: { path: "$.ORDER_LINE_ID", type: string }
  CARRIER: { path: "$.CARRIER", type: string }
  MODE: { path: "$.MODE", type: string }
  ORIGIN_NODE_ID: { path: "$.ORIGIN_NODE_ID", type: string }
  DEST_NODE_ID: { path: "$.DEST_NODE_ID", type: string }
  DEPARTED_AT: { path: "$.DEPARTED_AT", type: timestamp }
  ETA_AT: { path: "$.ETA_AT", type: timestamp }
  ARRIVED_AT: { path: "$.ARRIVED_AT", type: timestamp }
  SHIPPED_QTY: { path: "$.SHIPPED_QTY", type: decimal, format: amount2 }
  STATUS: { path: "$.STATUS", type: string }
  EXCEPTION_NOTE: { path: "$.EXCEPTION_NOTE", type: string }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/supply_chain/supply_chain_stock.table.yaml': '''rachana: 3
table: bi.supply_chain_stock
version: 1.0.0
title: "Supply chain: Stock position"
description: "Stock of one item at one node on one day."
endorsement: draft
tags: [supply_chain, stock]
from: { kind: stock }
columns:
  STOCK_ID: { path: "$.STOCK_ID", type: string }
  NODE_ID: { path: "$.NODE_ID", type: string }
  ITEM_ID: { path: "$.ITEM_ID", type: string }
  ON_HAND_QTY: { path: "$.ON_HAND_QTY", type: decimal, format: amount2 }
  ON_ORDER_QTY: { path: "$.ON_ORDER_QTY", type: decimal, format: amount2 }
  RESERVED_QTY: { path: "$.RESERVED_QTY", type: decimal, format: amount2 }
  DAILY_DEMAND_QTY: { path: "$.DAILY_DEMAND_QTY", type: decimal, format: amount2 }
refresh: { on-load: true }
materialize: on-load
''',
    'tables/supply_chain/supply_chain_supplier.table.yaml': '''rachana: 3
table: bi.supply_chain_supplier
version: 1.0.0
title: "Supply chain: Supplier"
description: "A supplier of the customer."
endorsement: draft
tags: [supply_chain, supplier]
from: { kind: supplier }
columns:
  SUPPLIER_ID: { path: "$.SUPPLIER_ID", type: string }
  NAME: { path: "$.NAME", type: string }
  COUNTRY_ISO2: { path: "$.COUNTRY_ISO2", type: string }
  ADMIN1_ISO: { path: "$.ADMIN1_ISO", type: string }
  CITY_ID: { path: "$.CITY_ID", type: string }
  TIER: { path: "$.TIER", type: integer }
  CATEGORY: { path: "$.CATEGORY", type: string }
  PARTY_ID: { path: "$.PARTY_ID", type: string }
  ACTIVE_FLAG: { path: "$.ACTIVE_FLAG", type: boolean }
refresh: { on-load: true }
materialize: on-load
''',
    'console/plugin.yaml': '''# The module's pages: a Sutra page per function, under /m/supply_chain/. The landing page is the module's Home (module.yaml landing).
format: 2
module: supply_chain
title: Supply chain
routes:
- id: scsu
  path: /supply_chain/supplier/{id}
  sutra: supply_chain/supplier
  function: SCSU
  title: Supplier
- id: scit
  path: /supply_chain/item/{id}
  sutra: supply_chain/item
  function: SCIT
  title: Item
- id: scnd
  path: /supply_chain/node/{id}
  sutra: supply_chain/node
  function: SCND
  title: Network node
- id: scol
  path: /supply_chain/order-line/{id}
  sutra: supply_chain/order-line
  function: SCOL
  title: Order line
- id: scsh
  path: /supply_chain/shipment/{id}
  sutra: supply_chain/shipment
  function: SCSH
  title: Shipment
- id: scst
  path: /supply_chain/stock/{id}
  sutra: supply_chain/stock
  function: SCST
  title: Stock position
home:
  cards:
  - {title: "Supply chain", route: scsu, open: first, cmd: "SCSU"}
api:                         # the endpoints its pages may call at /m/supply_chain/api/..., forwarded to /api/v1/supply_chain/... as the person; this module has no server part, so none
  proxy: []
''',
    'data/needs.yaml': Dump('# The kinds the module reads (its own, then those of the modules it joins to); the site binds each to its own connectors (config/bindings.yaml).\n', {'needs': [{'kind': 'supplier', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'item', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'node', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'order-line', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'shipment', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'stock', 'contract': '>=1.0 <2', 'required': False},
           {'kind': 'country', 'module': 'geography', 'contract': '>=1.0 <2', 'required': True},
           {'kind': 'admin1', 'module': 'geography', 'contract': '>=1.0 <2', 'required': True},
           {'kind': 'city', 'module': 'geography', 'contract': '>=1.0 <2', 'required': False}]}, 80),
    'docs/help.yaml': Dump("# The module's Help section: its guides and its Knowledge page.\n", {'sections': [{'id': 'supply_chain',
               'title': 'Supply chain',
               'pages': [{'title': 'Guide', 'file': 'GUIDE.md'},
                         {'title': 'Tutorial', 'file': 'TUTORIAL.md'},
                         {'title': 'Data guide', 'file': 'DATA_GUIDE.md'},
                         {'title': 'Knowledge', 'file': 'knowledge/supply_chain.md'}]}]}, 80),
    'docs/knowledge/glossary.yaml': '''# The module's glossary: one entry per term (same entry form as the platform's Knowledge glossary); the module's Knowledge page shows them.
domains:
  supply_chain: { page: supply_chain.md, title: Supply chain }
terms:
  - term: OTIF
    domain: supply_chain
    meaning: "On time in full: the share of measurable order lines delivered complete and on or before the promised date, from supplied dates and quantities."
  - term: Lead time
    domain: supply_chain
    meaning: "Days from order date to delivered date, aggregated from supplied dates."
  - term: Stock cover
    domain: supply_chain
    meaning: "On-hand quantity divided by the supplied average daily demand; shown only when demand is supplied."
  - term: Lane
    domain: supply_chain
    meaning: "An origin node and a destination node joined by shipments."
  - term: Incoterm
    domain: supply_chain
    meaning: "The trade term that sets who carries cost and risk of a shipment, as supplied."
''',
    'homes/supply_chain.home.yaml': '''# The module's landing Home (module.yaml landing), made from the generic Home template (docs/architecture/ROLE_HOME_SUTRAS.md 7).
home: supply_chain
title: Supply chain overview
description: "OTIF, late lines, stock below cover and the network, from supplied data"
modules: [ supply_chain ]
template: home@1
arrange: allow
measures: supply_chain.measures.yaml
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
    'homes/supply_chain.measures.yaml': '''# What the Home follows: the freshness of this module's tables (the platform's own counts).
home: supply_chain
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
  - { mnemonic: "SCSU", about: "Supplier" }
  - { mnemonic: "SCIT", about: "Item" }
  - { mnemonic: "SCND", about: "Network node" }
  - { mnemonic: "SCOL", about: "Order line" }
  - { mnemonic: "SCSH", about: "Shipment" }
  - { mnemonic: "SCST", about: "Stock position" }
''',
    'homes/supply_chain.panels.yaml': '''# The module's panel for the Home template: the first kind's rows, as supplied (the table is the module's BI table).
panels:
  summary:
    tables: [ supply_chain_supplier ]
    place: { rows: 12, open: "SCSU" }
    sutra:
      kind: table
      title: "Supplier · ${size($.supply_chain_supplier)}"
      search: false
      rows: "$.supply_chain_supplier"
      empty: "No supplier rows are loaded"
      columns:
        - { label: "Name", bind: "@.NAME" }
        - { label: "Country Iso2", bind: "@.COUNTRY_ISO2" }
        - { label: "Tier", bind: "@.TIER" }
        - { label: "Category", bind: "@.CATEGORY" }
        - { label: "Active Flag", bind: "@.ACTIVE_FLAG" }
''',
    'lakes/supply_chain.yaml': '''# The supply_chain lake of the supply_chain module: Delta tables <domain>/<kind> under the lake root, partitioned by business_date (docs/DATA_GUIDE.md).
# The root comes from the app's .ini ([lake.*] root) or the data folder; nothing loaded here is committed.
lake: supply_chain
format: delta
root: ${lake.data.dir:${drishti.data.dir}}/delta/supply_chain
defaults: {load-mode: replace}
tables:
  supply_chain.supplier:
    uri: "${lake.root}/supply_chain/supplier"
    format: delta
    contract: supplier@1
    id: SUPPLIER_ID
    promote: [NAME, COUNTRY_ISO2, TIER, CATEGORY, ACTIVE_FLAG]
    retention: 260
  supply_chain.item:
    uri: "${lake.root}/supply_chain/item"
    format: delta
    contract: item@1
    id: ITEM_ID
    promote: [DESCRIPTION, ITEM_GROUP, UOM, UNIT_COST]
    retention: 260
  supply_chain.node:
    uri: "${lake.root}/supply_chain/node"
    format: delta
    contract: node@1
    id: NODE_ID
    promote: [NAME, NODE_TYPE, COUNTRY_ISO2, ADMIN1_ISO, LAT, LON]
    retention: 260
  supply_chain.order-line:
    uri: "${lake.root}/supply_chain/order-line"
    format: delta
    contract: order-line@1
    id: ORDER_LINE_ID
    promote: [SUPPLIER_ID, ITEM_ID, ORDER_DATE, PROMISED_DATE, DELIVERED_DATE, STATUS]
    retention: 260
  supply_chain.shipment:
    uri: "${lake.root}/supply_chain/shipment"
    format: delta
    contract: shipment@1
    id: SHIPMENT_ID
    promote: [ORDER_LINE_ID, CARRIER, MODE, ORIGIN_NODE_ID, DEST_NODE_ID, STATUS]
    retention: 260
  supply_chain.stock:
    uri: "${lake.root}/supply_chain/stock"
    format: delta
    contract: stock@1
    id: STOCK_ID
    promote: [NODE_ID, ITEM_ID, ON_HAND_QTY, DAILY_DEMAND_QTY]
    retention: 260
''',
    'lenses/supply_chain.yaml': '''# The Supply chain lens: a workspace that arranges what the distribution has (LENSES.md); it never hides anything.
edition: supply_chain
title: Drishti Supply chain
description: On-time-in-full, late lines, stock cover and the network map

menus:
  top: [views, supply_chain, bi, admin, help]
  views: [terminal, search, forms, functions, datamap, data, reports, workspaces, monitors, alerts]
  help: [help-centre, knowledge, install, about]
  footer: [help, about, release-notes]
  placeholder: "SCSU <id>, SCIT <id> …  then <GO>"

home:
  home: supply_chain
  sections: { stats: off, grammar: off, pipeline: off, capabilities: off, views: off }
''',
    'module.yaml': '''# The supply_chain module's manifest (docs/GUIDE.md): content (packs, lenses, homes, BI, console parts) and a thin Java entry; no server logic.
format: 1
id: supply_chain
version: 0.1.2
title: Supply chain
about: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
domain: supply_chain
origin: first-party
publisher:
  id: drishti
  name: Ashutosh Sinha
licence:
  feature: supply_chain
kernel: '>=1.0 <2.0'
rachana: '>=1.0'
contracts: '>=1.0'
plugin-api: '>=2.0'
elements: '>=5.0 <6'
landing: home:supply_chain   # the Home that opens first for `module supply_chain` and in the module switcher
requires:
  geography: ">=0.1 <1"
  optional:
    reference_data: ">=1.0 <2"
provides:
  kinds:
    supply_chain:
    - supplier
    - item
    - node
    - order-line
    - shipment
    - stock
packs:
  folder: packs
  list:
  - supply_chain
data:
  needs: data/needs.yaml
cli:
- cli/supply_chain_cli.py
lenses: lenses/supply_chain.yaml
console:
  plugin: console/plugin.yaml
  menus:
  - id: supply_chain
    domain: supply_chain
    label: Supply chain
    icon: truck
    subject: true
    columns:
    - title: Supply chain
      items:
      - id: scsu
        cmd: SCSU
        icon: table
        label: Supplier
        desc: A supplier of the customer.
      - id: scit
        cmd: SCIT
        icon: table
        label: Item
        desc: A stock item.
      - id: scnd
        cmd: SCND
        icon: table
        label: Network node
        desc: A plant, warehouse, store, port or site of the network.
      - id: scol
        cmd: SCOL
        icon: table
        label: Order line
        desc: One line of an order with its promised and delivered dates and quantities.
      - id: scsh
        cmd: SCSH
        icon: table
        label: Shipment
        desc: One shipment (or the part of it for one order line).
      - id: scst
        cmd: SCST
        icon: table
        label: Stock position
        desc: Stock of one item at one node on one day.
functions:
- word: SCSU
- word: SCIT
- word: SCND
- word: SCOL
- word: SCSH
- word: SCST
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
  - supply_chain
resources:
  memory-mb: 32
''',
    'packs/supply_chain/config/about.yaml': '''about: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
intro:
  refresh: tools/generate_data.py
  sources:
    - {name: Synthetic generator (tools/generate_data.py), licence: Proprietary (part of Drishti); fictitious figures and names, internal-only: false, used-for: every committed test file}
    - {name: Customer export (loaded with module data build), licence: "customer data, never committed", internal-only: false, used-for: "order-line, shipment, stock and the reference kinds"}
  sections:
    What it is: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
    Data sources and licences: "There is no public source. The committed test data is synthetic, from a seeded generator; a site supplies its own exports."
''',
    'packs/supply_chain/contracts/item.contract.yaml': '''# Data contract of the item kind (command SCIT).
kind: item
mnemonic: SCIT
pack: supply_chain
version: '1.0'
class: fundamental
status: draft
title: Item
description: "A stock item."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per item per business date, keyed by ITEM_ID.
key:
- ITEM_ID
id-pattern:
- ^ITM-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: supply_chain.item
  test-data:
  - data/testdata/supply_chain/item
fields:
- name: ITEM_ID
  type: id
  presence: required
  description: "ITM- and the customer code."
  example: "ITM-0000"
  pattern: "^ITM-"
- name: DESCRIPTION
  type: text
  presence: required
  description: "Item description."
  example: "Synthetic item 0"
- name: ITEM_GROUP
  type: code
  presence: required
  description: "Grouping for BI."
  example: "finished"
- name: UOM
  type: code
  presence: required
  description: "Unit of measure."
  example: "EA"
- name: UNIT_COST
  type: amount
  presence: optional
  description: "Supplied standard cost; never revalued here."
  example: 242.77
- name: COST_CCY
  type: code
  presence: optional
  description: "Cost currency."
  example: "USD"
- name: SHELF_LIFE_DAYS
  type: integer
  presence: optional
  description: "Supplied shelf life in days."
  example: 90
''',
    'packs/supply_chain/contracts/node.contract.yaml': '''# Data contract of the node kind (command SCND).
kind: node
mnemonic: SCND
pack: supply_chain
version: '1.0'
class: fundamental
status: draft
title: Network node
description: "A plant, warehouse, store, port or site of the network."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per node per business date, keyed by NODE_ID.
key:
- NODE_ID
id-pattern:
- ^ND-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: supply_chain.node
  test-data:
  - data/testdata/supply_chain/node
fields:
- name: NODE_ID
  type: id
  presence: required
  description: "ND- and the code."
  example: "ND-000"
  pattern: "^ND-"
- name: NAME
  type: text
  presence: required
  description: "Node name."
  example: "Node 0"
- name: NODE_TYPE
  type: code
  presence: required
  description: "plant, dc, store, port, supplier-site or customer."
  example: "port"
- name: COUNTRY_ISO2
  type: code
  presence: required
  description: "Country."
  example: "CL"
  pattern: "^[A-Z]{2}$"
  link: "country"
- name: ADMIN1_ISO
  type: code
  presence: optional
  description: "Region."
  example: "CL-RM"
  link: "admin1"
- name: CITY_ID
  type: id
  presence: optional
  description: "City."
  link: "city"
- name: LAT
  type: amount
  presence: optional
  description: "Latitude in degrees."
  example: 19.06
  unit: "degrees"
- name: LON
  type: amount
  presence: optional
  description: "Longitude in degrees."
  example: -99.26
  unit: "degrees"
- name: TZ_NAME
  type: text
  presence: optional
  description: "IANA time zone."
- name: UNLOCODE
  type: code
  presence: optional
  description: "UN/LOCODE for ports."
''',
    'packs/supply_chain/contracts/order-line.contract.yaml': '''# Data contract of the order-line kind (command SCOL).
kind: order-line
mnemonic: SCOL
pack: supply_chain
version: '1.0'
class: transactional
status: draft
title: Order line
description: "One line of an order with its promised and delivered dates and quantities."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per order-line per business date, keyed by ORDER_LINE_ID.
key:
- ORDER_LINE_ID
id-pattern:
- ^OL-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: supply_chain.order-line
  test-data:
  - data/testdata/supply_chain/order-line
fields:
- name: ORDER_LINE_ID
  type: id
  presence: required
  description: "OL- with the order and line number."
  example: "OL-PO1000-1"
  pattern: "^OL-"
- name: ORDER_ID
  type: text
  presence: required
  description: "The customer order number."
  example: "PO1000"
- name: LINE_NO
  type: integer
  presence: required
  description: "Line number."
  example: 1
- name: ORDER_TYPE
  type: code
  presence: required
  description: "purchase, sales or transfer."
  example: "purchase"
- name: SUPPLIER_ID
  type: id
  presence: optional
  description: "Supplier."
  example: "SUP-0005"
  link: "supplier"
- name: ITEM_ID
  type: id
  presence: required
  description: "Item."
  example: "ITM-0313"
  link: "item"
- name: SHIP_FROM_NODE_ID
  type: id
  presence: required
  description: "Origin node."
  example: "ND-024"
  link: "node"
- name: SHIP_TO_NODE_ID
  type: id
  presence: required
  description: "Destination node."
  example: "ND-028"
  link: "node"
- name: ORDER_DATE
  type: date
  presence: required
  description: "Date ordered."
  example: "2026-10-31"
- name: PROMISED_DATE
  type: date
  presence: optional
  description: "Date committed; without it the line is not measurable for OTIF."
  example: "2026-11-17"
- name: ORDERED_QTY
  type: amount
  presence: required
  description: "Quantity ordered."
  example: 1000
- name: DELIVERED_QTY
  type: amount
  presence: optional
  description: "Quantity received, as supplied."
  example: 1000
- name: DELIVERED_DATE
  type: date
  presence: optional
  description: "Date of the full or last receipt."
  example: "2026-11-17"
- name: STATUS
  type: code
  presence: required
  description: "open, partial, delivered or cancelled."
  example: "delivered"
- name: UNIT_PRICE
  type: amount
  presence: optional
  description: "Supplied price."
  example: 6.77
- name: PRICE_CCY
  type: code
  presence: optional
  description: "Price currency."
  example: "USD"
- name: INCOTERM
  type: code
  presence: optional
  description: "Incoterm."
  example: "FOB"
''',
    'packs/supply_chain/contracts/shipment.contract.yaml': '''# Data contract of the shipment kind (command SCSH).
kind: shipment
mnemonic: SCSH
pack: supply_chain
version: '1.0'
class: transactional
status: draft
title: Shipment
description: "One shipment (or the part of it for one order line)."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per shipment per business date, keyed by SHIPMENT_ID.
key:
- SHIPMENT_ID
id-pattern:
- ^SH-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: supply_chain.shipment
  test-data:
  - data/testdata/supply_chain/shipment
fields:
- name: SHIPMENT_ID
  type: id
  presence: required
  description: "SH- and the code."
  example: "SH-00000"
  pattern: "^SH-"
- name: ORDER_LINE_ID
  type: id
  presence: optional
  description: "Order line."
  example: "OL-PO1000-1"
  link: "order-line"
- name: CARRIER
  type: text
  presence: optional
  description: "Carrier."
  example: "Carrier 7"
- name: MODE
  type: code
  presence: required
  description: "road, rail, sea or air."
  example: "air"
- name: ORIGIN_NODE_ID
  type: id
  presence: required
  description: "Origin."
  example: "ND-024"
  link: "node"
- name: DEST_NODE_ID
  type: id
  presence: required
  description: "Destination."
  example: "ND-028"
  link: "node"
- name: DEPARTED_AT
  type: timestamp
  presence: optional
  description: "Departure time."
  example: "2026-11-08T08:00:00Z"
- name: ETA_AT
  type: timestamp
  presence: optional
  description: "The carrier ETA (supplied, not computed)."
- name: ARRIVED_AT
  type: timestamp
  presence: optional
  description: "Arrival time."
- name: SHIPPED_QTY
  type: amount
  presence: optional
  description: "Quantity shipped."
  example: 1000
- name: STATUS
  type: code
  presence: required
  description: "planned, in-transit, arrived or exception."
  example: "arrived"
- name: EXCEPTION_NOTE
  type: text
  presence: optional
  description: "Exception note."
''',
    'packs/supply_chain/contracts/stock.contract.yaml': '''# Data contract of the stock kind (command SCST).
kind: stock
mnemonic: SCST
pack: supply_chain
version: '1.0'
class: transactional
status: draft
title: Stock position
description: "Stock of one item at one node on one day."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per stock per business date, keyed by STOCK_ID.
key:
- STOCK_ID
id-pattern:
- ^ST-
dated-by: business_date
cadence:
  frequency: daily
  due: review
binding-hint:
  lake-table: supply_chain.stock
  test-data:
  - data/testdata/supply_chain/stock
fields:
- name: STOCK_ID
  type: id
  presence: required
  description: "ST- with node and item."
  example: "ST-ND-000-ITM-0157"
  pattern: "^ST-"
- name: NODE_ID
  type: id
  presence: required
  description: "Node."
  example: "ND-000"
  link: "node"
- name: ITEM_ID
  type: id
  presence: required
  description: "Item."
  example: "ITM-0157"
  link: "item"
- name: ON_HAND_QTY
  type: amount
  presence: required
  description: "On hand."
  example: 1070.0
- name: ON_ORDER_QTY
  type: amount
  presence: optional
  description: "On order."
  example: 0
- name: RESERVED_QTY
  type: amount
  presence: optional
  description: "Reserved."
- name: DAILY_DEMAND_QTY
  type: amount
  presence: optional
  description: "Supplied average daily demand; stock cover is shown only when supplied."
  example: 29.8
''',
    'packs/supply_chain/contracts/supplier.contract.yaml': '''# Data contract of the supplier kind (command SCSU).
kind: supplier
mnemonic: SCSU
pack: supply_chain
version: '1.0'
class: fundamental
status: draft
title: Supplier
description: "A supplier of the customer."
source: "public or synthetic data; see docs/DATA_GUIDE.md"
grain: One row per supplier per business date, keyed by SUPPLIER_ID.
key:
- SUPPLIER_ID
id-pattern:
- ^SUP-
dated-by: business_date
cadence:
  frequency: monthly
  due: review
binding-hint:
  lake-table: supply_chain.supplier
  test-data:
  - data/testdata/supply_chain/supplier
fields:
- name: SUPPLIER_ID
  type: id
  presence: required
  description: "SUP- and the customer code."
  example: "SUP-0000"
  pattern: "^SUP-"
- name: NAME
  type: text
  presence: required
  description: "Supplier name."
  example: "Example Supplier 0"
- name: COUNTRY_ISO2
  type: code
  presence: optional
  description: "Country."
  example: "GB"
  pattern: "^[A-Z]{2}$"
  link: "country"
- name: ADMIN1_ISO
  type: code
  presence: optional
  description: "Region."
  example: "GB-SCT"
  link: "admin1"
- name: CITY_ID
  type: id
  presence: optional
  description: "City."
  link: "city"
- name: TIER
  type: integer
  presence: optional
  description: "1 direct, 2 sub-supplier."
  example: 1
- name: CATEGORY
  type: code
  presence: optional
  description: "What it supplies."
  example: "components"
- name: PARTY_ID
  type: id
  presence: optional
  description: "Optional reference_data party."
- name: ACTIVE_FLAG
  type: flag
  presence: required
  description: "In use."
  example: true
''',
    'packs/supply_chain/pack.yaml': '''# Supply chain pack of the supply_chain module: Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities.
pack: supply_chain
domain: supply_chain
version: 0.1.2
code: SCH
title: Supply chain
description: "Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities"
kinds:
- supplier
- item
- node
- order-line
- shipment
- stock
sutras: sutras
mnemonics:
  SCSU:
    kind: supplier
    label: Supplier
  SCIT:
    kind: item
    label: Item
  SCND:
    kind: node
    label: Network node
  SCOL:
    kind: order-line
    label: Order line
  SCSH:
    kind: shipment
    label: Shipment
  SCST:
    kind: stock
    label: Stock position
graph:
  id-patterns:
    - {pattern: ^SUP-, kind: supplier}
    - {pattern: ^ITM-, kind: item}
    - {pattern: ^ND-, kind: node}
    - {pattern: ^OL-, kind: order-line}
    - {pattern: ^SH-, kind: shipment}
    - {pattern: ^ST-, kind: stock}
  fields:
    COUNTRY_ISO2:
      kind: country
      label: Country Iso2
    ADMIN1_ISO:
      kind: admin1
      label: Admin1 Iso
    CITY_ID:
      kind: city
      label: City Id
    SUPPLIER_ID:
      kind: supplier
      label: Supplier Id
    ITEM_ID:
      kind: item
      label: Item Id
    SHIP_FROM_NODE_ID:
      kind: node
      label: Ship From Node Id
    SHIP_TO_NODE_ID:
      kind: node
      label: Ship To Node Id
    ORDER_LINE_ID:
      kind: order-line
      label: Order Line Id
    ORIGIN_NODE_ID:
      kind: node
      label: Origin Node Id
    DEST_NODE_ID:
      kind: node
      label: Dest Node Id
    NODE_ID:
      kind: node
      label: Node Id
connectors:
  supply_chain_store:
    plugin: delta
    enabled: ${DRISHTI_LAKE_ENABLED:true}
    kinds: [supplier, item, node, order-line, shipment, stock]
    settings:
      layout:
        supplier: { search: true }
        item: { search: true }
        node: { search: true }
        order-line: { search: true }
        shipment: { search: true }
        stock: { search: true }
      lake: supply_chain
      lake-tables: supply_chain.supplier,supply_chain.item,supply_chain.node,supply_chain.order-line,supply_chain.shipment,supply_chain.stock
      mode.supplier: effective
      mode.item: effective
      mode.node: effective
      mode.order-line: effective
      mode.shipment: effective
      mode.stock: effective
''',
    'packs/supply_chain/sutras/item.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: item
version: 1
libraries: [core@1]
description: "A stock item."
doc:
  summary: "A stock item."
  description: "One page per item: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCIT <id>"
  category: "Supply chain"
  tags: ["item", "supply_chain", "record"]
  use-when: "You have one item and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One item record; the page reads DESCRIPTION, ITEM_GROUP, UOM, UNIT_COST, COST_CCY, SHELF_LIFE_DAYS."
  example: "SCIT <id>"
  see-also: []
  keywords: ["item", "supply_chain"]
  since: "0.1.0"
match: { kind: item, priority: 10 }
title: { pill: "Supply chain · Item", id: $.ITEM_ID, with: $.ITEM_ID }
strip:
  - { label: "Description", bind: $.DESCRIPTION }
  - { label: "Item Group", bind: $.ITEM_GROUP }
  - { label: "Uom", bind: $.UOM }
  - { label: "Unit Cost", bind: $.UNIT_COST, fmt: amount2 }
  - { label: "Cost Ccy", bind: $.COST_CCY }
  - { label: "Shelf Life Days", bind: $.SHELF_LIFE_DAYS }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/supply_chain/sutras/node.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: node
version: 1
libraries: [core@1]
description: "A plant, warehouse, store, port or site of the network."
doc:
  summary: "A plant, warehouse, store, port or site of the network."
  description: "One page per network node: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCND <id>"
  category: "Supply chain"
  tags: ["node", "supply_chain", "record"]
  use-when: "You have one network node and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One node record; the page reads NAME, NODE_TYPE, COUNTRY_ISO2, ADMIN1_ISO, CITY_ID, LAT."
  example: "SCND <id>"
  see-also: []
  keywords: ["node", "supply_chain"]
  since: "0.1.0"
match: { kind: node, priority: 10 }
title: { pill: "Supply chain · Network node", id: $.NODE_ID, with: $.NAME }
strip:
  - { label: "Name", bind: $.NAME }
  - { label: "Node Type", bind: $.NODE_TYPE }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
  - { label: "City Id", bind: $.CITY_ID }
  - { label: "Lat", bind: $.LAT, fmt: amount2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/supply_chain/sutras/order-line.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: order-line
version: 1
libraries: [core@1]
description: "One line of an order with its promised and delivered dates and quantities."
doc:
  summary: "One line of an order with its promised and delivered dates and quantities."
  description: "One page per order line: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCOL <id>"
  category: "Supply chain"
  tags: ["order-line", "supply_chain", "record"]
  use-when: "You have one order line and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One order-line record; the page reads ORDER_ID, LINE_NO, ORDER_TYPE, SUPPLIER_ID, ITEM_ID, SHIP_FROM_NODE_ID."
  example: "SCOL <id>"
  see-also: []
  keywords: ["order-line", "supply_chain"]
  since: "0.1.0"
match: { kind: order-line, priority: 10 }
title: { pill: "Supply chain · Order line", id: $.ORDER_LINE_ID, with: $.ORDER_LINE_ID }
strip:
  - { label: "Order Id", bind: $.ORDER_ID }
  - { label: "Line No", bind: $.LINE_NO }
  - { label: "Order Type", bind: $.ORDER_TYPE }
  - { label: "Supplier Id", bind: $.SUPPLIER_ID }
  - { label: "Item Id", bind: $.ITEM_ID }
  - { label: "Ship From Node Id", bind: $.SHIP_FROM_NODE_ID }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/supply_chain/sutras/shipment.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: shipment
version: 1
libraries: [core@1]
description: "One shipment (or the part of it for one order line)."
doc:
  summary: "One shipment (or the part of it for one order line)."
  description: "One page per shipment: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCSH <id>"
  category: "Supply chain"
  tags: ["shipment", "supply_chain", "record"]
  use-when: "You have one shipment and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One shipment record; the page reads ORDER_LINE_ID, CARRIER, MODE, ORIGIN_NODE_ID, DEST_NODE_ID, DEPARTED_AT."
  example: "SCSH <id>"
  see-also: []
  keywords: ["shipment", "supply_chain"]
  since: "0.1.0"
match: { kind: shipment, priority: 10 }
title: { pill: "Supply chain · Shipment", id: $.SHIPMENT_ID, with: $.SHIPMENT_ID }
strip:
  - { label: "Order Line Id", bind: $.ORDER_LINE_ID }
  - { label: "Carrier", bind: $.CARRIER }
  - { label: "Mode", bind: $.MODE }
  - { label: "Origin Node Id", bind: $.ORIGIN_NODE_ID }
  - { label: "Dest Node Id", bind: $.DEST_NODE_ID }
  - { label: "Departed At", bind: $.DEPARTED_AT }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/supply_chain/sutras/stock.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: stock
version: 1
libraries: [core@1]
description: "Stock of one item at one node on one day."
doc:
  summary: "Stock of one item at one node on one day."
  description: "One page per stock position: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCST <id>"
  category: "Supply chain"
  tags: ["stock", "supply_chain", "record"]
  use-when: "You have one stock position and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One stock record; the page reads NODE_ID, ITEM_ID, ON_HAND_QTY, ON_ORDER_QTY, RESERVED_QTY, DAILY_DEMAND_QTY."
  example: "SCST <id>"
  see-also: []
  keywords: ["stock", "supply_chain"]
  since: "0.1.0"
match: { kind: stock, priority: 10 }
title: { pill: "Supply chain · Stock position", id: $.STOCK_ID, with: $.STOCK_ID }
strip:
  - { label: "Node Id", bind: $.NODE_ID }
  - { label: "Item Id", bind: $.ITEM_ID }
  - { label: "On Hand Qty", bind: $.ON_HAND_QTY, fmt: amount2 }
  - { label: "On Order Qty", bind: $.ON_ORDER_QTY, fmt: amount2 }
  - { label: "Reserved Qty", bind: $.RESERVED_QTY, fmt: amount2 }
  - { label: "Daily Demand Qty", bind: $.DAILY_DEMAND_QTY, fmt: amount2 }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'packs/supply_chain/sutras/supplier.v1.sutra.yaml': '''# Built from the Drishti UI kit only: no screen code of its own.
rachana: 1.3
sutra: supplier
version: 1
libraries: [core@1]
description: "A supplier of the customer."
doc:
  summary: "A supplier of the customer."
  description: "One page per supplier: a strip of its main figures, as supplied. Nothing on the page is computed by Drishti beyond sums and counts."
  params: {}
  emits: []
  expects: []
  examples:
    - "SCSU <id>"
  category: "Supply chain"
  tags: ["supplier", "supply_chain", "record"]
  use-when: "You have one supplier and want to read it in full."
  avoid-when: "You want many records side by side: use the BI pivot; this page shows one."
  data:
    in-words: "One supplier record; the page reads NAME, COUNTRY_ISO2, ADMIN1_ISO, CITY_ID, TIER, CATEGORY."
  example: "SCSU <id>"
  see-also: []
  keywords: ["supplier", "supply_chain"]
  since: "0.1.0"
match: { kind: supplier, priority: 10 }
title: { pill: "Supply chain · Supplier", id: $.SUPPLIER_ID, with: $.NAME }
strip:
  - { label: "Name", bind: $.NAME }
  - { label: "Country Iso2", bind: $.COUNTRY_ISO2 }
  - { label: "Admin1 Iso", bind: $.ADMIN1_ISO }
  - { label: "City Id", bind: $.CITY_ID }
  - { label: "Tier", bind: $.TIER }
  - { label: "Category", bind: $.CATEGORY }
panels:
  - { use: source-footer@1 }
keys: { F9: raw }
''',
    'tests/supply_chain.acceptance.yaml': '''acceptance:
  checks:
    - {name: supply_chain is loaded, get: /modules/supply_chain/commands}
''',
}}


#: the command line (cli/supply_chain_cli.py), written from the one template by `python tools/modgen.py cli`
CLI = {
    "id": "supply_chain",
    "domain": "supply_chain",
    "title": "Supply chain",
    "widths": [
        14,
        14
    ],
    "kinds": {
        "supplier": {
            "mnemonic": "SCSU",
            "key": [
                "SUPPLIER_ID"
            ],
            "label": "Supplier"
        },
        "item": {
            "mnemonic": "SCIT",
            "key": [
                "ITEM_ID"
            ],
            "label": "Item"
        },
        "node": {
            "mnemonic": "SCND",
            "key": [
                "NODE_ID"
            ],
            "label": "Network node"
        },
        "order-line": {
            "mnemonic": "SCOL",
            "key": [
                "ORDER_LINE_ID"
            ],
            "label": "Order line"
        },
        "shipment": {
            "mnemonic": "SCSH",
            "key": [
                "SHIPMENT_ID"
            ],
            "label": "Shipment"
        },
        "stock": {
            "mnemonic": "SCST",
            "key": [
                "STOCK_ID"
            ],
            "label": "Stock position"
        }
    }
}

if __name__ == "__main__":
    run(SPEC, MODULE)
