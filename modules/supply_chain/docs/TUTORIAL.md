<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: bi
minutes: 15
level: beginner
needs:
  modules: [geography, supply_chain]
  data: [supplier, item, order-line]
-->
# supply_chain: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `supply_chain`, Install; then your module list, switch `supply_chain` on.

**From the command line:**

```
python tools/drishti.py module add supply_chain-0.1.1.dmod --reason "add supply_chain"
python tools/drishti.py module list
```

You should see `supply_chain 0.1.1` listed as installed.

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: supply_chain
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
```

## Step 2. Check and load the data

**In the UI:** Admin, Lakes lists the loaded `supply_chain` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py supply_chain verify
python tools/drishti.py supply_chain build --lake <lake folder>
```

Printed:

```
supplier: 60 rows checked
item: 400 rows checked
node: 40 rows checked
order-line: 4987 rows checked
shipment: 3948 rows checked
stock: 8000 rows checked
```

`verify` prints one line per kind (supplier, item, node, order-line, shipment, stock) and returns 0 when every key is present and unique. `build` writes Delta tables
`supply_chain.<kind>`, partitioned by `business_date`.

**YAML:** bind the lake in your `.ini`:

```ini
[lake.supply_chain]
root = <lake folder>
```

## Step 3. Open a record

**In the UI:** type `SCSU` in the command box, then `<GO>`: the list of supplier rows opens; pick one to see its page (every figure is shown as supplied).

**CLI (a running server):**

```
python tools/drishti.py supply_chain kinds
python tools/drishti.py supply_chain lookup supplier <id>
```

Printed:

```
SCSU     supplier       key SUPPLIER_ID    Supplier
SCIT     item           key ITEM_ID        Item
SCND     node           key NODE_ID        Network node
SCOL     order-line     key ORDER_LINE_ID  Order line
SCSH     shipment       key SHIPMENT_ID    Shipment
SCST     stock          key STOCK_ID       Stock position
```

The `supplier` record page (example `SCSU <id>`) shows: Name, Country Iso2, Admin1 Iso, City Id, Tier, Category.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: supplier
mnemonic: SCSU
key: [SUPPLIER_ID]
id-pattern: [^SUP-]
dated-by: business_date
fields:
  - {name: SUPPLIER_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: COUNTRY_ISO2, type: code, presence: optional, link: country}
  - {name: ADMIN1_ISO, type: code, presence: optional, link: admin1}
```

## Step 4. Walk the links

**In the UI:** `SCIT` opens item. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

The `item` record page (example `SCIT <id>`) shows: Description, Item Group, Uom, Unit Cost, Cost Ccy, Shelf Life Days.

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: item
mnemonic: SCIT
key: [ITEM_ID]
id-pattern: [^ITM-]
dated-by: business_date
fields:
  - {name: ITEM_ID, type: id, presence: required}
  - {name: DESCRIPTION, type: text, presence: required}
  - {name: ITEM_GROUP, type: code, presence: required}
  - {name: UOM, type: code, presence: required}
```

**From the command line:**

```
python tools/drishti.py supply_chain kinds
```

## Step 5. Pivot and join

**In the UI:** Open the BI model `supply_chain` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

**From the command line:**

The rows behind a pivot are checked with `python tools/drishti.py supply_chain verify`, as in step 2.

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run

**In the UI:** Admin, Lakes shows the rows of each kind once they are loaded.
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.

**From the command line:**

```
python tools/drishti.py supply_chain verify
python tools/drishti.py supply_chain build --lake <lake folder>
```

`verify` and `build` read the module's `data/testdata`; your own files are loaded with the framework loader (`python tools/drishti.py lake build`, see its `--help`).

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz`, one per business date, in the layout of the DATA_GUIDE contracts.

