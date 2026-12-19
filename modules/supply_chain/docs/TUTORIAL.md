<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply_chain: tutorial

Hands on, about fifteen minutes: install the module, check and load its synthetic test data into a lake, open a record, and join your own kind to it.
The data is synthetic. Replace `<lake folder>` with your own folder.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `supply_chain`, Install; then your module list, switch `supply_chain` on.

**From the command line:**

```
python tools/drishti.py module add supply_chain-0.1.0.dmod --reason "add supply_chain"
python tools/drishti.py module list
```

You should see `supply_chain 0.1.0` listed as installed.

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

## Step 4. Walk the links

`SCIT` opens item. Columns that point at another kind are links: click one to open the record it names. A link whose target kind is not
loaded (an optional module that is not installed) is shown as plain text and says which data was not found.

## Step 5. Pivot and join

Open the BI model `supply_chain` (BI menu): drag a column of any table to rows and a measure to values. In Rachana, join your own kind to a kind of this module
on the column the DATA_GUIDE names (a link column). Nothing is computed beyond sums and counts of what is supplied.

## Step 6. Your own data

Write your rows as JSONL in the layout of the DATA_GUIDE (one file per kind and date, `<YYYY-MM-DD>.jsonl.gz`) under your own data folder and run
`build` again with `--as-of` for the date. Real customer or personal data must never be committed to a repository.
