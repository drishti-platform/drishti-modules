---
pack: supply-chain
module: supply-chain
domain: supply-chain
version: 0.1.0
kinds: [supplier, item, node, order-line, shipment, stock]
data: public or synthetic only; every figure is shown as supplied (Drishti never prices or models)
---
# Supply chain pack

Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities.

| Kind | Command | What it holds |
|---|---|---|
| `supplier` | `SCSU` | A supplier of the customer. |
| `item` | `SCIT` | A stock item. |
| `node` | `SCND` | A plant, warehouse, store, port or site of the network. |
| `order-line` | `SCOL` | One line of an order with its promised and delivered dates and quantities. |
| `shipment` | `SCSH` | One shipment (or the part of it for one order line). |
| `stock` | `SCST` | Stock of one item at one node on one day. |

Columns, keys, partitioning and sources: [../../docs/DATA_GUIDE.md](../../docs/DATA_GUIDE.md).
