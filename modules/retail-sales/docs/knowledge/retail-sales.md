<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

# Retail sales: knowledge

Retail sales analysis over supplied data: sales lines, stores, products, promotions and stock. Measures are aggregations of what was supplied; the module does not price or forecast.

## Glossary

### basket

The sales lines that share one TXN_ID: one customer's purchase. A basket is a grouping in the model, not a stored table.

### units per transaction

Units sold divided by the number of baskets.

### like-for-like

Sales growth over comparable stores only: stores that traded for the whole of both periods and for the minimum number of trading days. An aggregation of supplied sales, not a forecast.

### comparable store

A store open for at least the like-for-like minimum trading days (default 364); its COMPARABLE_FROM date says from when.

### markdown

The discount taken on a sales line: DISCOUNT_AMOUNT, the difference between gross and net.

### cover

How long on-hand stock lasts at the recent sales rate. Shown from supplied stock and sales, never forecast.

### out of stock

A store and product with nothing on hand at close (IS_OUT_OF_STOCK, as supplied).

### promotion uplift

In this module only what the supplied sales show: sales on promotion against the same products off promotion. No model estimates what would have sold otherwise.
