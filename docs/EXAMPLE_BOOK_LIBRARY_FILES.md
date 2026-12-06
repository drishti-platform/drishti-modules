---
title: The files of the book-library example
audience: developers following the Module Developer Guide
summary: "Every file of examples/book-library, in full, in the order of the folder"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# The files of the `book-library` example

The complete content of `examples/book-library/`, as [chapter 16 of the Module Developer Guide](MODULE_DEVELOPER_GUIDE.md#16-worked-example-book-library) builds it. The nine data files
under `data/testdata/library/` are gzip-compressed JSONL (`book.<date>.jsonl.gz`, `loan.<date>.jsonl.gz`) and are not listed; `python3 tools/gen_book_library_sample.py` writes them.

## `README.md`

```markdown
---
module: book-library
title: Book library
domain: library
version: 0.1.0
summary: Books and loans of a small lending library: what is on the shelf, what is out, what is late
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# book-library

Books and loans of a lending library, as the library's own system supplies them. A teaching module: it shows how a Drishti module is made, packed, checked and deployed. **Drishti adds up and compares; it does not decide anything.** A late fee is as supplied, never calculated here.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

Two data kinds with a lens, a Home and a BI model: the book list (a dated snapshot) and the loans (one row per loan per business date). A site binds its library system's export to these kinds. The loan's borrower name is personal and masked by default.

## Safety rules

- **Fees are as supplied.** The module shows and adds up; it does not charge, waive or decide.
- **Borrower names are masked by default** (`mask: redact` in the loan contract) and row rules at the site decide who sees them.
- **Synthetic data only** is committed: invented titles and names.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `book-library`, domain `library`: `book`, `loan` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/book-library/contracts/`, `sutras/`); personal fields carry `mask:` | built |
| Mnemonics | `LIBBK`, `LIBLN` | built |
| Lake | the named lake form `lakes/library.yaml`; the delta connector `book-library-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/library/<kind>/<kind>.<date>.jsonl.gz`), 159 rows, seeded generator `tools/gen_book_library_sample.py` | built |
| Lens and Home | lens `lenses/book-library.yaml`; Home `library` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `bi/tables/library/`; models "Lending", "Holdings" | built |
| Pivot presets | `LIBBRN` loans by branch, `LIBGEN` books by genre | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `book-library` (`cli/book_library_cli.py`) | built |
| GenUI / MCP tool suggestions | `docs/genui-tools.yaml`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `LIBBK`, `LIBLN` | `LIBBK BK-00001` |
| Pivot words | `LIBBRN`, `LIBGEN` | `LIBBRN BY BRANCH` |
| CLI group (`cli:` in `module.yaml`) | `book-library kinds`, `lookup`, `build`, `verify`, `tally` | `python tools/drishti.py book-library verify` |
| API (console proxy) | `GET /m/book-library/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/book-library/api/book/BK-00001` |
| GenUI / MCP tools | `library_loan_view` (read only, masked) | see the GUIDE, section 9 |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** none.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/gen_book_library_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The library's lending system (exports as JSONL) | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): book 80; loan 79. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by copying `book-library-0.1.0.dmod` into the server's modules folder and restarting. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/book-library/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`); a Delta load of one table proven |
| Domain panels and charts (Elements) | planned |
| Install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:library` (the Book library Home). `module book-library` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).
```

## `bi/tables/library/holdings.model.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 3
model: holdings
version: "1.0.0"
title: Holdings
description: Titles and copies by genre.
tags: [book-library]
tables:
  books:
    table: bi.library_book
    role: fact
measures:
  Titles:
    expr: count(books)
    description: How many titles.
  Copies:
    expr: sum(books.COPIES)
    description: Copies held.
```

## `bi/tables/library/lending.model.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 3
model: lending
version: "1.0.0"
title: Lending
description: Loans by branch with the late fees as supplied.
tags: [book-library]
tables:
  loans:
    table: bi.library_loan
    role: fact
measures:
  Loans:
    expr: count(loans)
    description: How many loans.
  Late fees (USD):
    expr: sum(loans.LATE_FEE)
    format: amount0
    description: Sum of the fees as supplied.
```

## `bi/tables/library/library_book.table.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 3
table: bi.library_book
version: "1.0.0"
title: "Book library: Book"
description: "Book: A title the library holds, with its author, genre and number of copies."
tags: [book-library]
from:
  kind: book
columns:
  GENRE:
    path: $.GENRE
    type: string
  AUTHOR:
    path: $.AUTHOR
    type: string
  PUBLISHED_YEAR:
    path: $.PUBLISHED_YEAR
    type: integer
  COPIES:
    path: $.COPIES
    type: integer
refresh:
  on-load: true
materialize: on-load
```

## `bi/tables/library/library_loan.table.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 3
table: bi.library_loan
version: "1.0.0"
title: "Book library: Loan"
description: "Loan: One loan of a book to a borrower, with its due date and, once returned, its return date and late fee."
tags: [book-library]
from:
  kind: loan
columns:
  BRANCH:
    path: $.BRANCH
    type: string
  LOANED_ON:
    path: $.LOANED_ON
    type: date
  RETURNED_ON:
    path: $.RETURNED_ON
    type: date
  LATE_FEE:
    path: $.LATE_FEE
    type: decimal
    format: amount0
refresh:
  on-load: true
materialize: on-load
```

## `cli/book_library_cli.py`

```python
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``book-library`` command group of the book-library module (module.yaml ``cli:``): the module's kinds and command words, one record, the module's
synthetic test data loaded into a Delta lake, a check of that data against the module's contracts and rules, and a count by a field.

    drishti.py book-library kinds
    drishti.py book-library lookup <kind> <id> [--json]
    drishti.py book-library build --lake <name or folder> [--only <kind>] [--dry-run]
    drishti.py book-library verify [--only <kind>]
    drishti.py book-library tally <kind> --by <FIELD> [--sum <FIELD>]
Nothing here names a folder: the module's own folder is where this file is installed, the lake is the one you name.
"""
import argparse
import gzip
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
DOMAIN = "library"
KINDS = {
    "book": [
        "LIBBK",
        "BOOK_ID",
        "Book"
    ],
    "loan": [
        "LIBLN",
        "LOAN_ID",
        "Loan"
    ]
}
RULES = {
    "loan": [
        {
            "type": "order",
            "a": "LOANED_ON",
            "b": "DUE_ON",
            "text": "a loan is due on or after the day it started"
        }
    ]
}


def _rows(kind):
    for f in sorted((MODULE / "data" / "testdata" / DOMAIN / kind).glob("*.jsonl*")):
        op = gzip.open if f.suffix == ".gz" else open
        with op(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield f, json.loads(line)


def _rule_message(rule, r):
    w = rule.get("when")
    if w and r.get(w[0]) not in w[1]:
        return None
    a, b = r.get(rule["a"]), r.get(rule.get("b", "_"))
    if rule["type"] == "differ" and a is not None and b is not None and a == b:
        return rule.get("text") or f"{rule['a']} and {rule['b']} must differ"
    if rule["type"] == "order" and a is not None and b is not None and a > b:
        return rule.get("text") or f"{rule['a']} must not be after {rule['b']}"
    if rule["type"] == "present" and r.get(rule["a"]) is None:
        return rule.get("text") or f"{rule['a']} must be present"
    return None


def register(groups, srv, ctx):
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    q = lambda s: urllib.parse.quote(s, safe="")   # noqa: E731

    def cmd(a, extra):
        c = a.book_library_cmd
        if c == "kinds":
            for k, (word, key, label) in KINDS.items():
                print(f"{word:8} {k:26} key {key:30} {label}")
            return 0
        if c == "lookup":
            res = Api.from_args(a).json("GET", f"/api/v1/views/{q(a.kind)}/{q(a.id)}")
            if a.json:
                say_json(res)
            else:
                for k, v in (res.get("record") or res).items():
                    print(f"{k}: {v}")
            return 0
        kinds = [a.only] if getattr(a, "only", None) else list(KINDS)
        if c == "verify":
            bad = 0
            for k in kinds:
                n, key, seen = 0, KINDS[k][1].split("+"), set()
                for f, r in _rows(k):
                    n += 1
                    ident = (tuple(r.get(x) for x in key), r.get("business_date"))
                    if None in ident[0] or ident in seen:
                        bad += 1
                        print(f"{k}: row {n}: missing or repeated key {key}")
                    seen.add(ident)
                    if not r.get("business_date") or not r.get("source"):
                        bad += 1
                        print(f"{k}: row {n}: business_date or source missing")
                    for rule in RULES.get(k, []):
                        m = _rule_message(rule, r)
                        if m:
                            bad += 1
                            print(f"{k}: row {n}: {m}")
                print(f"{k}: {n} rows checked")
            return 1 if bad else 0
        if c == "tally":
            if a.kind not in KINDS:
                raise CliError(f"unknown kind {a.kind}", 2)
            tot = {}
            for f, r in _rows(a.kind):
                key = str(r.get(a.by))
                n, s = tot.get(key, (0, 0.0))
                tot[key] = (n + 1, s + (float(r.get(a.sum) or 0) if a.sum else 0.0))
            for key, (n, s) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
                print(f"{key:28} {n:7d}" + (f" {s:18,.2f}" if a.sum else ""))
            return 0
        if c == "build":
            drishti = Path(ctx["root"]) / "tools" / "drishti.py"
            for k in kinds:
                files = sorted((MODULE / "data" / "testdata" / DOMAIN / k).glob("*.jsonl*"))
                for f in files:
                    date = re.search(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)
                    cmd_l = [sys.executable, str(drishti), "lake", "build", "--from", str(f), "--lake", a.lake, "--new-table", "--domain", DOMAIN,
                             "--kind", k, "--table", k, "--key", KINDS[k][1].split("+")[0], "--as-of", date, "--mode", "overwrite-dates", "-q"]
                    print(" ".join(cmd_l) if a.dry_run else f"{k} {date}")
                    if not a.dry_run:
                        rc = subprocess.run(cmd_l).returncode
                        if rc not in (0, 2):
                            raise CliError(f"lake build of {k} {date} failed ({rc})", rc)
            return 0
        return 2

    p = groups.add_parser("book-library", help="Book library: its kinds and words, one record, load the module's test data into a lake, verify it",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="book_library_cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds, command words and keys")
    lk = sub.add_parser("lookup", help="one record, as you", parents=[srv])
    lk.add_argument("kind", choices=list(KINDS))
    lk.add_argument("id")
    lk.add_argument("--json", action="store_true")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini) or a lake folder")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify", help="check the test data: keys present and unique, business_date and source set, the module's rules")
    v.add_argument("--only", choices=list(KINDS))
    t = sub.add_parser("tally", help="count the test rows of a kind by a field (and add up another)")
    t.add_argument("kind", choices=list(KINDS))
    t.add_argument("--by", required=True, help="a column of the kind")
    t.add_argument("--sum", help="a numeric column to add up")
    p.set_defaults(func=cmd, cmd=None)
```

## `console/pivot-presets.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

presets:
  loans-by-branch:
    title: Loans by branch
    word: LIBBRN
    source: bi.library_loan
    view: loans-by-branch-default
    views:
      - id: loans-by-branch-default
        name: Loans by branch
        detail: Loans and late fees by branch
        rows: [BRANCH]
        columns: []
        values:
          - {measure: Loans, as: Loans}
  books-by-genre:
    title: Books by genre
    word: LIBGEN
    source: bi.library_book
    view: books-by-genre-default
    views:
      - id: books-by-genre-default
        name: Books by genre
        detail: Titles and copies by genre
        rows: [GENRE]
        columns: []
        values:
          - {measure: Titles, as: Titles}
          - {measure: Copies, as: Copies}
```

## `console/plugin.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

format: 2
module: book-library
title: Book library
routes:
  - {id: libbk, path: "/book-library/book/{id}", sutra: book-library/book, function: LIBBK, title: Book}
  - {id: libln, path: "/book-library/loan/{id}", sutra: book-library/loan, function: LIBLN, title: Loan}
menus:
  - menu: library
    label: Book
    route: libbk
    params:
      id: BK-00001
    icon: book
    desc: "A title the library holds, with its author, genre and number of copies."
  - menu: library
    label: Loan
    route: libln
    params:
      id: LN-000001
    icon: book
    desc: "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee."
home:
  cards:
    - title: Book
      route: libbk
      params:
        id: BK-00001
      cmd: LIBBK BK-00001
    - title: Loan
      route: libln
      params:
        id: LN-000001
      cmd: LIBLN LN-000001
api:
  prefix: views
  proxy: ["GET /book/{id}", "GET /loan/{id}"]
```

## `data/needs.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

# What the module reads: kinds and contract ranges, never where they live (the site binds them).
needs:
  - {kind: book, contract: ">=1.0 <2", required: false}
  - {kind: loan, contract: ">=1.0 <2", required: false}
```

## `docs/DATA_GUIDE.md`

````markdown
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
````

## `docs/GUIDE.md`

````markdown
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# book-library: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.library]
root = ${site.dir}/lakes/library
```

## 2. Install

Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it.

**Command line:**

```
cp target/dmod/book-library-0.1.0.dmod <modules folder>/        # then restart the server
python tools/drishti.py module list
```



## 3. Enable per user

The module is on when its package is in the modules folder and `drishti.modules.book-library.enabled` is not false. The Drishti Library lens and Home then appear.

## 4. Load the data

The module ships synthetic data (book 80; loan 79). Load it into the lake as Delta:

```
python tools/drishti.py book-library verify
python tools/drishti.py book-library build --lake <lake folder>
python tools/drishti.py book-library build --lake library --only book --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/book-library/tools/gen_book_library_sample.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

BORROWER_NAME is fictitious in the sample and masked for every reader without the `raw` permission.

## 5. Use it

**In the UI.** Switch to the Drishti Library lens or type `module book-library`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Lending", "Holdings" (`bi/tables/library/`); pivot presets `LIBBRN`, `LIBGEN`.

**Reading a loan.** `LIBLN <loan id>` shows the book, the branch, the day it left, the due day, the return day if any and the late fee as supplied. The borrower's name is `•••` until your role has `raw`. **Reading a book** (`LIBBK`) shows its author, genre and copies.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|
| `loan` | `BORROWER_NAME` (redact) |

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    redact: [BORROWER_NAME]
    roles:
      library-staff:
        kinds: [book, loan]
      library-manager:
        kinds: [book, loan]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Book library Home (`home:library`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"library.loan not found for date ...": the lake is not bound or has no rows on or before that date: run `book-library verify`, then `build`, and check the module's data binding in Admin. A masked field shows `•••`: that is the default for a reader without the `raw` permission.

## 9. Commands

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `LIBBK <id>` | book | `LIBBK BK-00001` |
| `LIBLN <id>` | loan | `LIBLN LN-000001` |
| `LIBBRN` | pivot preset: loans by branch | `LIBBRN BY BRANCH` |
| `LIBGEN` | pivot preset: books by genre | `LIBGEN BY GENRE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd LIBBK --filter "BOOK_ID=BK-00001"`; `python tools/drishti.py cmd LIBLN --filter "LOAN_ID=LN-000001"`.

**CLI group `book-library`** (`cli:` in `module.yaml`):

```
python tools/drishti.py book-library kinds
python tools/drishti.py book-library lookup book BK-00001 --json
python tools/drishti.py book-library build --lake <folder>
python tools/drishti.py book-library verify --only book
python tools/drishti.py book-library tally loan --by BRANCH --sum LATE_FEE
```

**Rachana:** no function of its own; a loan joins to its book: `join loan to library.book on BOOK_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/book-library/api/book/{id}      ->  /api/v1/views/book/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`docs/genui-tools.yaml`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `library_loan_view` | a loan with its book and late fee as supplied | `loan`, `book` |

## Landing page

`module.yaml` carries `landing: home:library`. UI: pick `book-library` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module book-library`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module book-library` says why. The framework reads `landing:` from i9f.
````

## `docs/TUTORIAL.md`

````markdown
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
````

## `docs/genui-tools.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

# GenUI / MCP tool suggestions of the book-library module (read only; offered as sajhamcpserver plugin tools; the reader's own roles, row rules and masks apply).
tools:
  - name: library_loan_view
    about: a loan with its book and late fee as supplied
    access: read
    calls: "GET /api/v1/views/{kind}/{id}"
    kinds: [loan, book]
    mask-sensitive: true
```

## `docs/help.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

sections:
  - id: book-library
    title: Book library
    pages:
      - {title: "book-library: the guide", file: GUIDE.md}
      - {title: "book-library: the tutorial", file: TUTORIAL.md}
      - {title: "book-library: the data guide", file: DATA_GUIDE.md}
```

## `docs/knowledge/book-library.md`

```markdown
# Book library

Books and loans of a small lending library: what is on the shelf, what is out, what is late

## Kinds

- **Book** (`LIBBK`, kind `book`): A title the library holds, with its author, genre and number of copies.
- **Loan** (`LIBLN`, kind `loan`): One loan of a book to a borrower, with its due date and, once returned, its return date and late fee.

## Glossary

- **Loan**: One book lent to one borrower for a period.
- **Due date**: The day a loaned book is expected back.
- **Late fee**: A charge for a book returned after its due date, as the library system supplies it.
```

## `docs/knowledge/glossary.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

domains:
  book-library:
    page: book-library.md
    title: Book library
terms:
  - {term: Loan, domain: book-library, meaning: One book lent to one borrower for a period., command: LIBLN}
  - term: Due date
    domain: book-library
    meaning: The day a loaned book is expected back.
    synonyms: [due]
  - {term: Late fee, domain: book-library, meaning: "A charge for a book returned after its due date, as the library system supplies it."}
```

## `homes/library.home.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

home: library
title: Book library
description: "Loans by branch, books on loan, late returns: freshness by table and what needs you"
modules: [book-library]
template: "home@1"
arrange: allow
measures: library.measures.yaml
layout: wall
layouts:
  wall:
    columns: [5, 4, 3]
    areas: [status status attention, days days health, log visit visit]
    large:
      columns: [5, 4, 3, 4]
      areas: [status status attention visit, days days health visit, log log log log]
    panels:
      status: [health, watchlist]
      attention: [exceptions, needs]
      days: [table-days]
      health: [health]
      log: [load-log]
      visit: [activity]
```

## `homes/library.measures.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

home: library
reference:
  cut-off: "17:00"
  zone: site
  day: previous-business-day
kpis:
  - {label: Tables tracked, engine: platform, measure: KINDS, fmt: count, open: LOADS}
  - {label: Tables behind, engine: platform, measure: KINDS_BEHIND, of: KINDS, fmt: count, open: LOADS}
  - {label: Loads today, engine: platform, measure: LOADS_TODAY, fmt: count, open: LOADS}
  - {label: Failed today, engine: platform, measure: LOADS_FAILED, fmt: count, open: LOADS}
follow: []
events: [load]
exceptions:
  - {when: load-failed, severity: high, text: "{subject} failed the load check", open: LOADS}
  - {when: kind-gap, severity: low, text: "{subject} misses {value} business days", open: "LOADS {subject}"}
  - {when: kind-behind, severity: low, text: "{subject} is {value} business days behind", open: "LOADS {subject}"}
mnemonics:
  - {mnemonic: LIBBK, about: Book}
  - {mnemonic: LIBLN, about: Loan}
  - {mnemonic: LOADS, about: Data loads and their state}
```

## `lakes/library.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

lake: library
format: delta
defaults:
  load-mode: overwrite-dates
tables:
  library.book:
    uri: "${lake.root}/library/book"
    format: delta
    contract: "book@1"
    id: BOOK_ID
    promote: [BOOK_ID, TITLE, AUTHOR, ISBN, GENRE, PUBLISHED_YEAR, COPIES]
    retention: 40
  library.loan:
    uri: "${lake.root}/library/loan"
    format: delta
    contract: "loan@1"
    id: LOAN_ID
    promote: [LOAN_ID, BOOK_ID, BORROWER_NAME, BRANCH, LOANED_ON, DUE_ON, RETURNED_ON, LATE_FEE]
    retention: 400
```

## `lenses/book-library.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

edition: book-library
title: Drishti Library
description: Books and loans as the library system supplies them. Nothing is decided here; borrower names are masked
menus:
  top: [library, views, bi, admin, help]
  views: [terminal, search, forms, functions, datamap, data, reports]
  help: [help-centre, knowledge, about]
  footer: [help, about, release-notes]
  placeholder: "LIBBK <book id>, LIBLN <loan id>  then <GO>"
home:
  home: library
  sections:
    stats: off
    grammar: off
    pipeline: off
    capabilities: off
    views: off
quality:
  stale-days: 3
```

## `module.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

format: 1
id: book-library
version: "0.1.0"
title: Book library
about: "Books and loans of a small lending library: what is on the shelf, what is out, what is late"
domain: library
origin: third-party
publisher:
  id: example
  name: Example Publisher
licence:
  feature: book-library
kernel: ">=0.2 <1.0"
rachana: ">=1.0"
contracts: ">=1.0"
plugin-api: ">=2.0"
elements: ">=3.6 <4"
landing: "home:library"
provides:
  kinds:
    book-library: [book, loan]
packs:
  folder: packs
  list: [book-library]
data:
  needs: data/needs.yaml
console:
  plugin: console/plugin.yaml
  pivot-presets: console/pivot-presets.yaml
functions:
  - {word: LIBBK}
  - {word: LIBLN}
cli: [cli/book_library_cli.py]
lenses: lenses/book-library.yaml
home:
  home: library
  file: homes/library.home.yaml
docs:
  readme: README.md
  help: docs/help.yaml
  guides: [docs/GUIDE.md, docs/DATA_GUIDE.md]
  tutorials: [docs/TUTORIAL.md]
  knowledge: docs/knowledge/book-library.md
  glossary: docs/knowledge/glossary.yaml
resources:
  memory-mb: 64

commands:                       # documented in README and GUIDE; this SDK pins no schema for it, so a conformance run stages a copy without it
  words: [LIBBK, LIBLN]       # each a kind's record page and search word
  pivot-words: [LIBBRN, LIBGEN]
  cli: book-library                  # drishti.py book-library kinds|lookup|build|verify|tally
  api:
    - GET /m/book-library/api/<kind>/{id}
  genui: docs/genui-tools.yaml
```

## `packs/book-library/config/about.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

about: 1
intro:
  refresh: tools/gen_book_library_sample.py
  sources:
    - {name: Synthetic generator (tools/gen_book_library_sample.py), licence: Proprietary (part of Drishti); fictitious figures and names, internal-only: false, used-for: every committed test file}
sections:
  What it is: "Books and loans of a small lending library: what is on the shelf, what is out, what is late"
  Data sources and licences: "The committed test data is synthetic: fictitious names and invented figures from a seeded generator, so tests need no key or network. A site supplies its own data through its own sources; nothing real is committed."
```

## `packs/book-library/contracts/book.contract.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

kind: book
mnemonic: LIBBK
pack: book-library
version: "1.0"
class: fundamental
status: active
title: Book
description: "A title the library holds, with its author, genre and number of copies."
source: "synthetic data only: the committed sample is made by the module's seeded generator (tools/gen_<module>_sample.py); a site supplies its own"
grain: "One row per book per business date, keyed by BOOK_ID."
key: [BOOK_ID]
id-pattern: [^BK-]
dated-by: business_date
cadence:
  frequency: daily
  due: loaded daily
binding-hint:
  lake-table: library.book
  partition: [business_date]
  test-data: [data/testdata/library/book]
fields:
  - {name: BOOK_ID, type: id, presence: required, description: "Book id: BK- and a number", example: BK-00001, pattern: ^BK-}
  - {name: TITLE, type: text, presence: required, description: Title of the book, example: The Thistle Letters}
  - {name: AUTHOR, type: text, presence: required, description: Author (fictitious in the sample), example: Ivory Underhill}
  - {name: ISBN, type: text, presence: optional, description: ISBN-13 when the book has one}
  - name: GENRE
    type: text
    presence: required
    description: "FICTION, SCIENCE, HISTORY, CHILDREN or REFERENCE (one of FICTION, SCIENCE, HISTORY, CHILDREN, REFERENCE)"
    example: SCIENCE
    enum: [FICTION, SCIENCE, HISTORY, CHILDREN, REFERENCE]
  - {name: PUBLISHED_YEAR, type: integer, presence: required, description: Year of first publication, example: 1994}
  - {name: COPIES, type: integer, presence: required, description: Copies the library holds, example: 4}
  - {name: business_date, type: date, presence: required, description: The business date the row belongs to (the partition column)}
  - {name: source, type: text, presence: required, description: Where the row came from}
  - {name: loaded_at, type: timestamp, presence: optional, description: When the loader wrote the row (set by the loader)}
validation:
  - rule: required
    fields: [BOOK_ID, TITLE, AUTHOR, GENRE, PUBLISHED_YEAR, COPIES, business_date, source]
  - rule: unique
    key: [BOOK_ID]
    per: business_date
  - {rule: pattern, field: BOOK_ID, pattern: ^BK-}
  - rule: enum
    field: GENRE
    values: [FICTION, SCIENCE, HISTORY, CHILDREN, REFERENCE]
  - {rule: range, field: COPIES, min: 0}
notes: []
review: []
```

## `packs/book-library/contracts/loan.contract.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

kind: loan
mnemonic: LIBLN
pack: book-library
version: "1.0"
class: fundamental
status: active
title: Loan
description: "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee."
source: "synthetic data only: the committed sample is made by the module's seeded generator (tools/gen_<module>_sample.py); a site supplies its own"
grain: "One row per loan per business date, keyed by LOAN_ID."
key: [LOAN_ID]
id-pattern: [^LN-]
dated-by: business_date
cadence:
  frequency: daily
  due: loaded daily
binding-hint:
  lake-table: library.loan
  partition: [business_date]
  test-data: [data/testdata/library/loan]
masking: "personal fields are masked by default; the site's roles and row rules decide who sees them"
fields:
  - {name: LOAN_ID, type: id, presence: required, description: "Loan id: LN- and a number", example: LN-000001, pattern: ^LN-}
  - {name: BOOK_ID, type: id, presence: required, description: The book lent (link to book), example: BK-00003, link: book}
  - name: BORROWER_NAME
    type: text
    presence: required
    mask: redact
    sensitivity: personal
    description: "Borrower (fictitious in the sample; masked for readers without the raw permission) (personal, masked by default (redact))"
    example: Garland Hartwell
  - name: BRANCH
    type: text
    presence: required
    description: "NORTH, SOUTH or EAST (one of NORTH, SOUTH, EAST)"
    example: SOUTH
    enum: [NORTH, SOUTH, EAST]
  - {name: LOANED_ON, type: date, presence: required, description: Day the book left the library, example: "2026-11-30"}
  - {name: DUE_ON, type: date, presence: required, description: Day it is due back, example: "2026-12-14"}
  - {name: RETURNED_ON, type: date, presence: optional, description: Day it came back; absent while the loan is open}
  - {name: LATE_FEE, type: amount, presence: optional, unit: USD, description: "Fee charged for a late return, as supplied"}
  - {name: business_date, type: date, presence: required, description: The business date the row belongs to (the partition column)}
  - {name: source, type: text, presence: required, description: Where the row came from}
  - {name: loaded_at, type: timestamp, presence: optional, description: When the loader wrote the row (set by the loader)}
links:
  - {field: BOOK_ID, kind: book}
validation:
  - rule: required
    fields: [LOAN_ID, BOOK_ID, BORROWER_NAME, BRANCH, LOANED_ON, DUE_ON, business_date, source]
  - rule: unique
    key: [LOAN_ID]
    per: business_date
  - {rule: pattern, field: LOAN_ID, pattern: ^LN-}
  - rule: enum
    field: BRANCH
    values: [NORTH, SOUTH, EAST]
  - {rule: link, field: BOOK_ID, kind: book}
  - {rule: range, field: LATE_FEE, min: 0}
notes: []
review: []
```

## `packs/book-library/pack.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

pack: book-library
domain: library
version: "0.1.0"
code: LIB
title: Book library
description: "Books and loans of a small lending library: what is on the shelf, what is out, what is late"
kinds: [book, loan]
sutras: sutras
mnemonics:
  LIBBK:
    kind: book
    label: Book
  LIBLN:
    kind: loan
    label: Loan
graph:
  id-patterns:
    - {pattern: ^BK-, kind: book}
    - {pattern: ^LN-, kind: loan}
  fields:
    BOOK_ID:
      kind: book
      label: Book id
  badges: {}
connectors:
  book-library-store:
    plugin: delta
    enabled: "${DRISHTI_LAKE_ENABLED:true}"
    kinds: [book, loan]
    settings:
      layout:
        book:
          search: true
        loan:
          search: true
      lake: library
      lake-tables: "library.book,library.loan"
      mode.book: effective
      mode.loan: effective
lake:
  tables:
    library.book:
      id: BOOK_ID
      promote: [BOOK_ID, TITLE, AUTHOR, ISBN, GENRE, PUBLISHED_YEAR, COPIES]
      retention: 40
    library.loan:
      id: LOAN_ID
      promote: [LOAN_ID, BOOK_ID, BORROWER_NAME, BRANCH, LOANED_ON, DUE_ON, RETURNED_ON, LATE_FEE]
      retention: 400
routes:
  book: book-library-store
  loan: book-library-store
form:
  book:
    - {path: BOOK_ID, label: Book id, type: id, group: Identity}
    - {path: TITLE, label: Title, type: text, group: Identity}
    - {path: AUTHOR, label: Author, type: text, group: Identity}
    - {path: ISBN, label: Isbn, type: text, group: Detail}
    - {path: GENRE, label: Genre, type: enum, group: Detail}
    - {path: PUBLISHED_YEAR, label: Published year, type: number, group: Detail}
  loan:
    - {path: LOAN_ID, label: Loan id, type: id, group: Identity}
    - {path: BOOK_ID, label: Book id, type: id, group: Identity}
    - {path: BORROWER_NAME, label: Borrower name, type: text, group: Identity}
    - {path: BRANCH, label: Branch, type: enum, group: Detail}
    - {path: LOANED_ON, label: Loaned on, type: date, group: Detail}
    - {path: DUE_ON, label: Due on, type: date, group: Detail}
console:
  examples:
    - "['LIBBK BK-00001', 'Book BK-00001 (The Thistle Letters)']"
    - "['LIBLN LN-000001', 'Loan LN-000001 (SOUTH)']"
```

## `packs/book-library/sutras/book.v1.sutra.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 1.3
sutra: book
version: 1
libraries: ["core@1"]
description: "A title the library holds, with its author, genre and number of copies."
doc:
  summary: "A title the library holds, with its author, genre and number of copies."
  description: "A title the library holds, with its author, genre and number of copies. One row per book per business date, keyed by BOOK_ID."
  params: {}
  emits: []
  expects: []
  examples: [/v/book/BK-00001, LIBBK BK-00001]
  category: Book library
  tags: [book-library, book, record]
  use-when: "You have one book (its id, or a link from another screen) and want to read it in full."
  avoid-when: "You want many records of this kind side by side: use the pack's list or the BI pivot; this page shows one."
  data:
    in-words: "One book record; the page reads BOOK_ID, TITLE, AUTHOR, ISBN, GENRE, PUBLISHED_YEAR, COPIES and more."
    sample-row:
      BOOK_ID: BK-00001
      TITLE: The Thistle Letters
      AUTHOR: Ivory Underhill
      GENRE: SCIENCE
      PUBLISHED_YEAR: 1994
      COPIES: 4
      business_date: "2026-11-30"
  example: LIBBK BK-00001
  see-also: [loan]
  keywords: [book-library, book]
  since: "0.1.0"
match:
  kind: book
  priority: 10
title:
  pill: Book library · Book
  id: $.BOOK_ID
  with: $.TITLE
strip:
  - {label: Title, bind: $.TITLE, emphasis: true}
  - {label: Author, bind: $.AUTHOR}
  - {label: Isbn, bind: $.ISBN}
  - {label: Genre, bind: $.GENRE}
  - {label: Published year, bind: $.PUBLISHED_YEAR}
panels:
  - id: detail
    kind: kv
    title: Book
    columns:
      - {label: Book id, bind: $.BOOK_ID}
      - {label: Title, bind: $.TITLE}
      - {label: Author, bind: $.AUTHOR}
      - {label: Isbn, bind: $.ISBN}
      - {label: Genre, bind: $.GENRE}
      - {label: Published year, bind: $.PUBLISHED_YEAR}
      - {label: Copies, bind: $.COPIES}
  - {use: "source-footer@1"}
keys:
  F9: raw
```

## `packs/book-library/sutras/loan.v1.sutra.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

rachana: 1.3
sutra: loan
version: 1
libraries: ["core@1"]
description: "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee."
doc:
  summary: "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee."
  description: "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee. One row per loan per business date, keyed by LOAN_ID."
  params: {}
  emits: []
  expects: []
  examples: [/v/loan/LN-000001, LIBLN LN-000001]
  category: Book library
  tags: [book-library, loan, record]
  use-when: "You have one loan (its id, or a link from another screen) and want to read it in full."
  avoid-when: "You want many records of this kind side by side: use the pack's list or the BI pivot; this page shows one."
  data:
    in-words: "One loan record; the page reads LOAN_ID, BOOK_ID, BORROWER_NAME, BRANCH, LOANED_ON, DUE_ON, RETURNED_ON, LATE_FEE and more."
    sample-row:
      LOAN_ID: LN-000001
      BOOK_ID: BK-00003
      BORROWER_NAME: Garland Hartwell
      BRANCH: SOUTH
      LOANED_ON: "2026-11-30"
      DUE_ON: "2026-12-14"
      business_date: "2026-11-30"
  example: LIBLN LN-000001
  see-also: [book]
  keywords: [book-library, loan]
  since: "0.1.0"
match:
  kind: loan
  priority: 10
title:
  pill: Book library · Loan
  id: $.LOAN_ID
  with: $.BRANCH
strip:
  - {label: Borrower name, bind: $.BORROWER_NAME, emphasis: true}
  - {label: Branch, bind: $.BRANCH}
  - {label: Loaned on, bind: $.LOANED_ON, fmt: date}
  - {label: Due on, bind: $.DUE_ON, fmt: date}
  - {label: Returned on, bind: $.RETURNED_ON, fmt: date}
panels:
  - id: detail
    kind: kv
    title: Loan
    columns:
      - {label: Loan id, bind: $.LOAN_ID}
      - {label: Book id, bind: $.BOOK_ID}
      - {label: Borrower name, bind: $.BORROWER_NAME}
      - {label: Branch, bind: $.BRANCH}
      - {label: Loaned on, bind: $.LOANED_ON}
      - {label: Due on, bind: $.DUE_ON}
      - {label: Returned on, bind: $.RETURNED_ON}
      - {label: Late fee, bind: $.LATE_FEE}
  - {use: "source-footer@1"}
keys:
  F9: raw
```

## `pom.xml`

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- The module project of book-library: a content-only module (no java/ part). Its parent is the framework's drishti-module-parent at the version
     pinned in sdk.pin of this repository (resolved from the SDK's Maven repository: mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>).
     The parent's executions pack this folder into target/dmod/book-library-0.1.0.dmod and run the conformance checks C1-C14. -->
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.ash.drishti</groupId>
    <artifactId>drishti-module-parent</artifactId>
    <version>2.9.11.i9e</version>
    <relativePath/>
  </parent>
  <groupId>com.ash.drishti.modules</groupId>
  <artifactId>book-library</artifactId>
  <version>0.1.0</version>
  <packaging>pom</packaging>
  <name>book-library</name>
  <properties>
    <!-- a content-only module: its .dmod content is this folder itself (the parent's default is two folders up, for java/<project>) -->
    <drishti.dmod.source>${project.basedir}</drishti.dmod.source>
  </properties>
  <build>
    <plugins>
      <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>exec-maven-plugin</artifactId>
        <executions>
          <!-- no java/ part, so no jar option: the packer packs this folder alone -->
          <execution>
            <id>drishti-assemble</id>
            <configuration>
              <arguments>
                <argument>-jar</argument><argument>${drishti.server.jar}</argument><argument>module</argument><argument>pack</argument>
                <argument>${drishti.dmod.source}</argument><argument>--out</argument><argument>${project.build.directory}/dmod</argument>
              </arguments>
            </configuration>
          </execution>
        </executions>
      </plugin>
    </plugins>
  </build>
</project>
```

## `tests/book-library.acceptance.yaml`

```yaml
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

acceptance:
  checks:
    - {name: book-library is loaded, get: /api/v1/modules/book-library, via: server}
```

## `tools/build_content.py`

```python
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The book-library example's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python examples/book-library/tools/build_content.py [--regen]`` after changing it: it writes the documents, the sample data (when absent) and every generated file.
The last step corrects the install text of the generated documents to today's way (copy the .dmod, restart) and makes the manifest a third-party one."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_book_library_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

BRANCH = ["NORTH", "SOUTH", "EAST"]
K_ = {
    "book": K("LIBBK", "Book", "A title the library holds, with its author, genre and number of copies.", "BOOK_ID", "BK", """
BOOK_ID id R Book id: BK- and a number
TITLE text R Title of the book
AUTHOR text R Author (fictitious in the sample)
ISBN code O ISBN-13 when the book has one
GENRE code R FICTION, SCIENCE, HISTORY, CHILDREN or REFERENCE
PUBLISHED_YEAR integer R Year of first publication
COPIES integer R Copies the library holds
""", dated="dated snapshot", freq="daily", enums={"GENRE": ["FICTION", "SCIENCE", "HISTORY", "CHILDREN", "REFERENCE"]}, ranges={"COPIES": (0, None)},
                  name="TITLE", see=["loan"], bi=["GENRE", "AUTHOR", "PUBLISHED_YEAR", "COPIES"], retention=40),
    "loan": K("LIBLN", "Loan", "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee.", "LOAN_ID", "LN", """
LOAN_ID id R Loan id: LN- and a number
BOOK_ID id R The book lent
BORROWER_NAME text R:redact Borrower (fictitious in the sample; masked for readers without the raw permission)
BRANCH code R NORTH, SOUTH or EAST
LOANED_ON date R Day the book left the library
DUE_ON date R Day it is due back
RETURNED_ON date O Day it came back; absent while the loan is open
LATE_FEE amount(USD) O Fee charged for a late return, as supplied
""", links={"BOOK_ID": "book"}, enums={"BRANCH": BRANCH}, ranges={"LATE_FEE": (0, None)}, name="BRANCH",
                  rules=[{"type": "order", "a": "LOANED_ON", "b": "DUE_ON", "text": "a loan is due on or after the day it started"}],
                  see=["book"], bi=["BRANCH", "LOANED_ON", "RETURNED_ON", "LATE_FEE"]),
}

S = {
    "id": "book-library", "domain": "library", "code": "LIB", "title": "Book library", "menu": "library", "icon": "book", "home": "library",
    "about": "Books and loans of a small lending library: what is on the shelf, what is out, what is late",
    "intro": "Books and loans of a lending library, as the library's own system supplies them. A teaching module: it shows how a Drishti module is made, packed, checked and deployed. "
             "**Drishti adds up and compares; it does not decide anything.** A late fee is as supplied, never calculated here.",
    "what": "Two data kinds with a lens, a Home and a BI model: the book list (a dated snapshot) and the loans (one row per loan per business date). "
            "A site binds its library system's export to these kinds. The loan's borrower name is personal and masked by default.",
    "lens_title": "Drishti Library", "lens_about": "Books and loans as the library system supplies them. Nothing is decided here; borrower names are masked",
    "home_about": "Loans by branch, books on loan, late returns: freshness by table and what needs you",
    "placeholder": "LIBBK <book id>, LIBLN <loan id>  then <GO>",
    "optional": {}, "optional_kinds": {},
    "customer_source": "The library's lending system (exports as JSONL)",
    "sources_text": "No public source. A site loads its lending system's books and loans, one JSONL file per table and business date. The module's generator makes the synthetic sample only.",
    "joins": "None. `loan.BOOK_ID` joins to `book` inside the module.",
    "as_supplied": "LATE_FEE is the library system's own figure; the module never calculates it. A figure that is not supplied is shown as missing.",
    "load_note": "BORROWER_NAME is fictitious in the sample and masked for every reader without the `raw` permission.",
    "safety": ["**Fees are as supplied.** The module shows and adds up; it does not charge, waive or decide.",
               "**Borrower names are masked by default** (`mask: redact` in the loan contract) and row rules at the site decide who sees them.",
               "**Synthetic data only** is committed: invented titles and names."],
    "roles": [("library-staff", ["book", "loan"], {}), ("library-manager", ["book", "loan"], {})],
    "use_text": "**Reading a loan.** `LIBLN <loan id>` shows the book, the branch, the day it left, the due day, the return day if any and the late fee as supplied. "
                "The borrower's name is `•••` until your role has `raw`. **Reading a book** (`LIBBK`) shows its author, genre and copies.",
    "troubleshooting": "\"library.loan not found for date ...\": the lake is not bound or has no rows on or before that date: run `book-library verify`, then `build`, and check the module's data binding in Admin. "
                       "A masked field shows `•••`: that is the default for a reader without the `raw` permission.",
    "tutorial_goal": "follow a loan to its book.",
    "scenarios": [
        ("Open a loan", "**UI:** `LIBLN` with a loan id from the search opens the loan: book, branch, dates, late fee as supplied. The borrower's name is `•••` until your role has `raw`.",
         "python tools/drishti.py book-library tally loan --by BRANCH\npython tools/drishti.py book-library lookup loan <loan id> --json"),
        ("From the loan to the book", "From a loan, follow `BOOK_ID` to the book (`LIBBK <book id>`): title, author, genre and copies.",
         "python tools/drishti.py book-library lookup book <book id> --json"),
    ],
    "next_text": "Bind your own lending system's export to the two kinds and load a day of real data in place of the sample.",
    "tally": ("loan", "BRANCH", "LATE_FEE"),
    "rachana_text": "no function of its own; a loan joins to its book: `join loan to library.book on BOOK_ID`.",
    "genui": [("library_loan_view", "a loan with its book and late fee as supplied", ["loan", "book"])],
    "calc": [("library_days_late", "library_days_late(due_date, returned_date)", "unused: the example ships no calc function", "library_days_late(DUE_ON, RETURNED_ON)")],
    "presets": [{"id": "loans-by-branch", "title": "Loans by branch", "word": "LIBBRN", "source": "bi.library_loan", "detail": "Loans and late fees by branch",
                 "rows": ["BRANCH"], "values": ["Loans"]},
                {"id": "books-by-genre", "title": "Books by genre", "word": "LIBGEN", "source": "bi.library_book", "detail": "Titles and copies by genre",
                 "rows": ["GENRE"], "values": ["Titles", "Copies"]}],
    "models": [
        {"name": "lending", "title": "Lending", "description": "Loans by branch with the late fees as supplied.",
         "tables": [("loans", "library_loan", "fact")],
         "measures": [("Loans", "count(loans)", None, "How many loans."), ("Late fees (USD)", "sum(loans.LATE_FEE)", "amount0", "Sum of the fees as supplied.")]},
        {"name": "holdings", "title": "Holdings", "description": "Titles and copies by genre.",
         "tables": [("books", "library_book", "fact")],
         "measures": [("Titles", "count(books)", None, "How many titles."), ("Copies", "sum(books.COPIES)", None, "Copies held.")]}],
    "glossary": [("Loan", "One book lent to one borrower for a period.", [], "LIBLN"),
                 ("Due date", "The day a loaned book is expected back.", ["due"], None),
                 ("Late fee", "A charge for a book returned after its due date, as the library system supplies it.", [], None)],
    "kinds": K_,
}


def fix_install_text() -> None:
    """The generator's documents describe the install of the planned Shell. Today a module is a file in the modules folder and a restart."""
    for rel in ("docs/GUIDE.md", "docs/TUTORIAL.md"):
        p = MODULE / rel
        t = p.read_text(encoding="utf-8")
        t = t.replace('**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `book-library`, Install (nothing restarts).',
                      "Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it.")
        t = t.replace("**UI:** Admin, Modules, Available, `book-library`, Install; then switch it on in your module list.",
                      "Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it, and the module is on unless a setting says otherwise.")
        t = t.replace("python tools/drishti.py module install --file book-library-0.1.0.dmod\n", "cp target/dmod/book-library-0.1.0.dmod <modules folder>/        # then restart the server\n")
        t = t.replace("Administrators entitle roles (Admin, Modules, book-library, Roles); each entitled user switches the module on. The Drishti Library lens and Home then appear.",
                      "The module is on when its package is in the modules folder and `drishti.modules.book-library.enabled` is not false. The Drishti Library lens and Home then appear.")
        p.write_text(t, encoding="utf-8")
    p = MODULE / "module.yaml"
    t = p.read_text(encoding="utf-8")
    t = t.replace("origin: first-party", "origin: third-party").replace("  id: drishti\n  name: Ashutosh Sinha", "  id: example\n  name: Example Publisher")
    p.write_text(t, encoding="utf-8")
    p = MODULE / "README.md"
    t = p.read_text(encoding="utf-8")
    t = t.replace("Installed by administrators from a catalogue release; activated per user.", "Installed by copying `book-library-0.1.0.dmod` into the server's modules folder and restarting.")
    p.write_text(t, encoding="utf-8")


def drop_calc_and_genui() -> None:
    """The module layout (the kernel's module-layout.yaml) has no calc/ or genui/ folder: a module has no calc functions of its own here (functions
    belong to java/ or python/) and its GenUI tool suggestions are the file docs/genui-tools.yaml."""
    import re
    import shutil
    g = MODULE / "genui" / "tools.yaml"
    if g.exists():
        (MODULE / "docs").mkdir(exist_ok=True)
        shutil.move(str(g), str(MODULE / "docs" / "genui-tools.yaml"))
    for d in ("genui", "calc"):
        shutil.rmtree(MODULE / d, ignore_errors=True)
    m = MODULE / "module.yaml"
    t = m.read_text(encoding="utf-8")
    t = re.sub(r"  functions: \[[^\n]*\n", "", t).replace("genui: genui/tools.yaml", "genui: docs/genui-tools.yaml")
    m.write_text(t, encoding="utf-8")
    r = MODULE / "README.md"
    t = "".join(l for l in r.read_text(encoding="utf-8").splitlines(True) if not l.startswith("| Calc functions"))
    r.write_text(t.replace("`genui/tools.yaml`", "`docs/genui-tools.yaml`"), encoding="utf-8")
    g = MODULE / "docs" / "GUIDE.md"
    t = g.read_text(encoding="utf-8")
    t = re.sub(r"\*\*Calc functions\*\*.*?(?=\*\*Rachana)", "", t, flags=re.S).replace("`genui/tools.yaml`", "`docs/genui-tools.yaml`")
    g.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    # The generator takes the calc functions of a module from its Java FunctionProvider and refuses a module with none. This example is a content
    # module with no function, so it hands the generator one placeholder row, and drop_calc_and_genui() removes every trace of it again.
    mf.calcjava.calc_tuples = lambda _id: S["calc"]
    mf.calcjava.scaffold = lambda _id: None          # no java/ part for this module
    mf.calcjava.docs = lambda *a, **k: None
    mf.run(S, MODULE, gen)
    fix_install_text()
    drop_calc_and_genui()
```

## `tools/gen_book_library_sample.py`

```python
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Seeded generator of the book-library example's synthetic test data (JSONL.gz only; no network, no key).

Every book title, author and borrower is invented. Writes ``<out>/library/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz``, one file per
business date: the book list as a dated snapshot on the first and last day, the loans of each day on that day.

    python gen_book_library_sample.py [--out <folder>] [--end YYYY-MM-DD] [--days 7] [--seed 20261206]
"""
from __future__ import annotations

import argparse
import os
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from modgen_fin import Gen  # noqa: E402

DOMAIN = "library"
MODULE = Path(os.environ.get("DRISHTI_MODULE_DIR", Path(__file__).resolve().parent.parent))
GENRES = ["FICTION", "SCIENCE", "HISTORY", "CHILDREN", "REFERENCE"]
BRANCHES = ["NORTH", "SOUTH", "EAST"]
WORDS = ["Lantern", "Harbour", "Orchard", "Compass", "Meadow", "Cinder", "Atlas", "Willow", "Ledger", "Thistle", "Beacon", "Quarry"]
NOUNS = ["Almanac", "Letters", "Garden", "Voyage", "Tides", "Ember", "Archive", "Season", "Bridge", "Fable"]


def generate(out: Path, end: str = "2026-12-06", days: int = 7, seed: int = 20261206) -> dict:
    g = Gen(DOMAIN, out, seed, end, days)
    r = g.rng
    books = []
    for i in range(1, 41):
        books.append({"BOOK_ID": f"BK-{i:05d}", "TITLE": f"The {r.choice(WORDS)} {r.choice(NOUNS)}", "AUTHOR": g.person(),
                      "ISBN": f"978{r.randint(10**9, 10**10 - 1)}" if r.random() < 0.8 else None, "GENRE": g.pick(GENRES, [40, 20, 15, 15, 10]),
                      "PUBLISHED_YEAR": r.randint(1950, 2026), "COPIES": r.randint(1, 5)})
    for d in (g.days[0], g.days[-1]):
        g.write("book", d, books)
    n = 0
    for d in g.days:
        rows = []
        for _ in range(r.randint(8, 15)):
            n += 1
            lent = d
            due = lent + timedelta(days=14)
            returned = lent + timedelta(days=r.randint(3, 21)) if r.random() < 0.6 else None
            if returned is not None and returned > g.days[-1]:
                returned = None
            fee = round(0.25 * (returned - due).days, 2) if returned is not None and returned > due else None
            rows.append({"LOAN_ID": f"LN-{n:06d}", "BOOK_ID": r.choice(books)["BOOK_ID"], "BORROWER_NAME": g.person(), "BRANCH": g.pick(BRANCHES),
                         "LOANED_ON": lent.isoformat(), "DUE_ON": due.isoformat(), "RETURNED_ON": returned.isoformat() if returned else None, "LATE_FEE": fee})
        g.write("loan", d, rows)
    return g.count


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", default=os.environ.get("DRISHTI_BOOK_LIBRARY_OUT", str(MODULE / "data" / "testdata")))
    ap.add_argument("--end", default="2026-12-06")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--seed", type=int, default=20261206)
    a = ap.parse_args()
    for k, n in generate(Path(a.out), a.end, a.days, a.seed).items():
        print(f"{k}: {n} rows")


if __name__ == "__main__":
    main()
```
