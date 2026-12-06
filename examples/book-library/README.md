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
