<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# book-library: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a loan to its book. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it, and the module is on unless a setting says otherwise.

**CLI:**

```
cp target/dmod/book-library-0.1.0.dmod <modules folder>/        # then restart the server
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py book-library verify
python tools/drishti.py book-library build --lake <lake folder>
```

```ini
[lake.library]
root = <lake folder>
```

`verify` prints the rows per kind (80 book, 79 loan). `build` writes Delta tables `library.<kind>` partitioned by `business_date`.

## Step 3. Open a loan

**UI:** `LIBLN` with a loan id from the search opens the loan: book, branch, dates, late fee as supplied. The borrower's name is `•••` until your role has `raw`.

**CLI:**

```
python tools/drishti.py book-library tally loan --by BRANCH
python tools/drishti.py book-library lookup loan <loan id> --json
```

## Step 4. From the loan to the book

From a loan, follow `BOOK_ID` to the book (`LIBBK <book id>`): title, author, genre and copies.

**CLI:**

```
python tools/drishti.py book-library lookup book <book id> --json
```

## Step 5. Pivot and BI

Open a pivot preset: `LIBBRN` (loans and late fees by branch); `LIBGEN` (titles and copies by genre). The BI models are "Lending", "Holdings" (`bi/tables/library/`).

## Step 6. Regenerate the sample (build-time)

```
python modules/book-library/tools/gen_book_library_sample.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your own lending system's export to the two kinds and load a day of real data in place of the sample.
