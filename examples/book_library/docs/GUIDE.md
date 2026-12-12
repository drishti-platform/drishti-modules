<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# book_library: guide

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
cp target/dmod/book_library-0.1.0.dmod <modules folder>/        # then restart the server
python tools/drishti.py module list
```



## 3. Enable per user

The module is on when its package is in the modules folder and `drishti.modules.book_library.enabled` is not false. The Drishti Library lens and Home then appear.

## 4. Load the data

The module ships synthetic data (book 80; loan 79). Load it into the lake as Delta:

```
python tools/drishti.py book_library verify
python tools/drishti.py book_library build --lake <lake folder>
python tools/drishti.py book_library build --lake library --only book --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/book_library/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

BORROWER_NAME is fictitious in the sample and masked for every reader without the `raw` permission.

## 5. Use it

**In the UI.** Switch to the Drishti Library lens or type `module book_library`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Lending", "Holdings" (`bi/tables/library/`); pivot presets `LIBBRN`, `LIBGEN`.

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
| Book library Home (`home:book_library`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"library.loan not found for date ...": the lake is not bound or has no rows on or before that date: run `book_library verify`, then `build`, and check the module's data binding in Admin. A masked field shows `•••`: that is the default for a reader without the `raw` permission.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `LIBBK <id>` | book | `LIBBK BK-00001` |
| `LIBLN <id>` | loan | `LIBLN LN-000001` |
| `LIBBRN` | pivot preset: loans by branch | `LIBBRN BY BRANCH` |
| `LIBGEN` | pivot preset: books by genre | `LIBGEN BY GENRE` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd LIBBK --filter "BOOK_ID=BK-00001"`; `python tools/drishti.py cmd LIBLN --filter "LOAN_ID=LN-000001"`.

**CLI group `book_library`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py book_library kinds
python tools/drishti.py book_library lookup book BK-00001 --json
python tools/drishti.py book_library build --lake <folder>
python tools/drishti.py book_library verify --only book
python tools/drishti.py book_library tally loan --by BRANCH --sum LATE_FEE
```

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

**Rachana:** no function of its own; a loan joins to its book: `join loan to library.book on BOOK_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/book_library/api/book/{id}      ->  /api/v1/views/book/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `library_loan_view` | a loan with its book and late fee as supplied | `loan`, `book` |

## Landing page

`module.yaml` carries `landing: home:book_library`. UI: pick `book_library` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module book_library`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module book_library` says why. The framework reads `landing:` and checks it (conformance C17).
