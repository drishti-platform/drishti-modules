<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Supply chain

Orders, shipments, stock, suppliers, items and network nodes, with on-time-in-full worked out as plain aggregation of supplied dates and quantities.

The data it holds, kind by kind, is in the [data guide](../DATA_GUIDE.md); how to install and use it is in the [guide](../GUIDE.md).

## Glossary

- **OTIF**: On time in full: the share of measurable order lines delivered complete and on or before the promised date, from supplied dates and quantities.
- **Lead time**: Days from order date to delivered date, aggregated from supplied dates.
- **Stock cover**: On-hand quantity divided by the supplied average daily demand; shown only when demand is supplied.
- **Lane**: An origin node and a destination node joined by shipments.
- **Incoterm**: The trade term that sets who carries cost and risk of a shipment, as supplied.
