<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# book-library: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/book-library/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `library`. **Lake tables:** `library.book`, `library.loan`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## book (key BOOK_ID; id `BK-<...>`; dated snapshot)

A title the library holds, with its author, genre and number of copies. One row per book per business date, keyed by BOOK_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| BOOK_ID | id | R | Book id: BK- and a number |
| TITLE | text | R | Title of the book |
| AUTHOR | text | R | Author (fictitious in the sample) |
| ISBN | code | O | ISBN-13 when the book has one |
| GENRE | code | R | FICTION, SCIENCE, HISTORY, CHILDREN or REFERENCE (one of `FICTION`, `SCIENCE`, `HISTORY`, `CHILDREN`, `REFERENCE`) |
| PUBLISHED_YEAR | integer | R | Year of first publication |
| COPIES | integer | R | Copies the library holds |

## loan (key LOAN_ID; id `LN-<...>`; business_date)

One loan of a book to a borrower, with its due date and, once returned, its return date and late fee. One row per loan per business date, keyed by LOAN_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LOAN_ID | id | R | Loan id: LN- and a number |
| BOOK_ID | id | R | The book lent (link to `book`) |
| BORROWER_NAME | text | R | Borrower (fictitious in the sample; masked for readers without the raw permission) (personal, masked by default (redact)) |
| BRANCH | code | R | NORTH, SOUTH or EAST (one of `NORTH`, `SOUTH`, `EAST`) |
| LOANED_ON | date | R | Day the book left the library |
| DUE_ON | date | R | Day it is due back |
| RETURNED_ON | date | O | Day it came back; absent while the loan is open |
| LATE_FEE | amount(USD) | O | Fee charged for a late return, as supplied |

Rules checked by `verify`: a loan is due on or after the day it started.

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: LATE_FEE is the library system's own figure; the module never calculates it. A figure that is not supplied is shown as missing.

## Joins to other modules

None. `loan.BOOK_ID` joins to `book` inside the module.

## Sources and refresh

No public source. A site loads its lending system's books and loans, one JSONL file per table and business date. The module's generator makes the synthetic sample only.

## Loading

The generator writes `<test-data folder>/library/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/library/<kind>/`. `python tools/drishti.py book-library build --lake <folder>` loads the Delta tables `library.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `book-library-store` serves them. Tested with the demo connector off. Example line (`book`, from the shipped data):

```json
{"BOOK_ID":"BK-00001","TITLE":"The Thistle Letters","AUTHOR":"Ivory Underhill","GENRE":"SCIENCE","PUBLISHED_YEAR":1994,"COPIES":4,"business_date":"2026-11-30","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| book | 80 | 2 (2026-11-30 to 2026-12-06) |
| loan | 79 | 7 (2026-11-30 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
