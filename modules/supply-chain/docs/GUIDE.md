<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# supply-chain: guide

> **Planned design.** Commands and screens are the intended shape. Locations come from your app's `.ini` or environment variables.

## 1. Prepare your environment

A Drishti install, a running server and a lake section (and, for maps, the `geography` module):

```ini
[lake.supply]
root = ${site.dir}/lakes/supply
```

## 2. Install

**UI:** Admin, Modules, Available, `supply-chain`, Install. **CLI:**

```
python tools/drishti.py module install --file supply-chain-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, supply-chain, Roles); users activate it. Row rules can limit a user to the suppliers or nodes of one region.
Supplier names and prices are commercially sensitive: give the price columns to a narrower role.

## 4. Configure through the app's `.ini`

```ini
[module.supply-chain]
enabled           = true
lake              = lake.supply
otif-tolerance-days = 0        # days late still counted on time (0 = promised date)
otif-qty-tolerance  = 0.0      # shortfall fraction still counted in full
stock-cover-days-min = 7       # the "below cover" threshold shown on the home
```

The tolerances are display rules over supplied dates and quantities; they do not forecast.

## 5. Load the data

```
python tools/drishti.py module data supply-chain build --lake lake.supply           # synthetic JSONL -> Delta
python tools/drishti.py module data supply-chain load --kind order-line --file orders.jsonl --date 2026-12-05
python tools/drishti.py module data supply-chain verify
```

Order lines and shipments are loaded per business day (new and changed rows); stock is a daily snapshot; suppliers, items and nodes are dated reference snapshots.

## 6. Use it

**UI.** Open the Supply chain home: the OTIF trend by week, the suppliers with the lowest OTIF, the lines late today, nodes below the stock-cover
threshold, and the map of nodes with shipment lanes. Click a supplier to see its lines. A line with no promised date appears under "not measurable".

**CLI (planned):**

```
python tools/drishti.py cmd SCOL --filter "SUPPLIER_ID=SUP-0007,STATUS=late"
python tools/drishti.py cmd SCST --filter "NODE_ID=ND-DC-EAST" --date 2026-12-05
```

**Rachana (planned):** `join order-line to supplier on SUPPLIER_ID`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Supply chain home (landing) | OTIF, late lines, stock below cover, network map |
| OTIF explorer | pivot by supplier, item group, lane, node and week |
| Network map | nodes by country and admin-1 with shipment lanes |

## 8. Troubleshooting

"Not measurable" names the missing attribute (for example `PROMISED_DATE` for order line `PO-1001-3`). If the map is empty, check that `geography` is
installed and that `COUNTRY_ISO2` is present on nodes. Nothing is estimated or filled.

## Landing page (planned; framework support comes in i9f)

`landing: home:supply-chain-overview`. UI: module switcher. CLI: `module supply-chain`. If not installed, not entitled or not activated, the reason is given.
