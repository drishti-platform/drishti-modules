---
pack: public-finance
module: public-finance
domain: public-finance
version: 0.1.0
kinds: [jurisdiction, budget-line, spending, debt, award]
data: public or synthetic only; every figure is shown as supplied (Drishti never prices or models)
---
# Public finance pack

Government budgets, spending, debt and procurement awards from open-government sources, as published.

| Kind | Command | What it holds |
|---|---|---|
| `jurisdiction` | `PFJU` | A government whose finances are shown. |
| `budget-line` | `PFBL` | A budget amount by function, year and type, as published. |
| `spending` | `PFSP` | Spending of an agency in a month, as published. |
| `debt` | `PFDB` | Debt outstanding of a jurisdiction by instrument at a date. |
| `award` | `PFAW` | A procurement or grant award, one row per original and per modification. |

Columns, keys, partitioning and sources: [../../docs/DATA_GUIDE.md](../../docs/DATA_GUIDE.md).
