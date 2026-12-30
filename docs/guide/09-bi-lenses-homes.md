---
title: BI, lenses and Homes
audience: module developers
summary: "BI, lenses and Homes: chapter 09 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 09 BI, lenses and Homes · [‹ previous](08-data-and-lake.md) · [contents](README.md) · [next ›](10-settings.md)

# BI, lenses and Homes

## BI definitions

Rūpaka, the business-intelligence layer, reads **tables** built from kinds and **models** over those tables. A module ships them as files:

| File | Holds |
|---|---|
| `tables/<domain>/<name>.table.yaml` | a table built from a kind: columns, types, formats, refresh |
| `tables/<domain>/<name>.model.yaml` | a model: its tables, relationships and measures |
| `console/pivot-presets.yaml` | pivot presets, each with a command word, a source table, rows, columns and values |
| `rupaka/reports/`, `boards/`, `notebooks/`, `themes/` | reports, boards, notebooks and themes, when it has them |

`from:` names a **kind**, never a connector.

```yaml
## tables/library/lending.model.yaml
rachana: 3
model: lending
version: "1.0.0"
title: Lending
tables:
  loans: {table: bi.library_loan, role: fact}
measures:
  Loans: {expr: count(loans), description: How many loans.}
  Late fees (USD): {expr: sum(loans.LATE_FEE), format: amount0, description: Sum of the fees as supplied.}
```

```yaml
## console/pivot-presets.yaml
presets:
  loans-by-branch:
    title: Loans by branch
    word: LIBBRN
    source: bi.library_loan
    view: loans-by-branch-default
    views:
      - {id: loans-by-branch-default, name: Loans by branch, rows: [BRANCH], columns: [], values: [{measure: Loans, as: Loans}]}
```

**UI**: type `LIBBRN <GO>`, or `PIVOT <GO>` and pick the source; reports and boards are under **BI**. **CLI**: `python tools/drishti.py pivot` and
`python tools/drishti.py bi` work with pivots and BI items of a running server, `python tools/drishti.py tables` with tables. A site changes a
shipped item through its override folder ([10](10-settings.md)), never by editing the package.

<!-- screenshot: the module's pivot preset opened by its word -->

## Lenses

A lens changes what the console looks like for one audience: title, menus, the command box's hint and how stale data may be.

```yaml
## lenses/book_library.yaml
edition: book_library
title: Drishti Library
description: Books and loans as the library system supplies them.
menus:
  top: [library, views, bi, admin, help]
  placeholder: "LIBBK <book id>, LIBLN <loan id>  then <GO>"
home:
  home: book_library
quality:
  stale-days: 3
```

A lens named like its module is offered while the module is on, whatever the site's lens list or distribution names, unless the file says
`offered-by-default: false`.

## Module Homes and who is offered them

A Home is the page that opens first. `homes/<id>.home.yaml` names its layout and panels, `homes/<id>.measures.yaml` its figures, exceptions and
linked words:

```yaml
## homes/book_library.home.yaml
home: book_library
title: Book library
description: "Loans by branch, books on loan, late returns"
modules: [book_library]
template: "home@1"
arrange: allow
measures: book_library.measures.yaml
layout: wall
layouts:
  wall:
    columns: [5, 4, 3]
    areas: [watch watch attention, days days health, log visit visit]
    panels:
      watch: [watchlist]
      attention: [exceptions, needs]
      days: [table-days]
      health: [health]
      log: [load-log]
      visit: [activity]
```

```yaml
## homes/book_library.measures.yaml (part)
home: book_library
kpis:
  - {label: Tables behind, engine: platform, measure: KINDS_BEHIND, of: KINDS, fmt: count, open: LOADS}
exceptions:
  - {when: load-failed, severity: high, text: "{subject} failed the load check", open: LOADS}
mnemonics:
  - {mnemonic: LIBLN, about: Loan}
```

```yaml
## module.yaml
landing: "home:book_library"
home: {home: book_library, file: homes/book_library.home.yaml}
```

- The platform's own measures (table freshness, loads, what needs you) work with no code.
- Area names are yours, except `status`, `kpis` and `launch`, which the page draws itself; a Home with such an area is refused and named.
- When a panel has nothing to show, a neighbouring area takes its place, or its cells stay empty; the page still draws.
- A Home named like its module (`book_library`) is **offered to everyone entitled to the module** while the module is on. Each person also has the
  Homes of their roles; an administrator sees every Home.
- `landing: "home:<id>"` opens that Home for `MODULE <id>` and the module switcher, whatever the person's start Home is. A Home that is not offered
  to the person is refused in words, not replaced by another.

**UI**: type `MODULE book_library <GO>`, or choose the module in the switcher; **View as** switches Home; the console address ends in `home/book_library`.
There is no command line for viewing a Home; `python tools/drishti.py doors` opens every Home and View as button and reports any that fails.

<!-- screenshot: the module Home with its panels -->

## Help: help.yaml, contextual help and roles

A module's Help comes from its own `docs/help.yaml`, named by `docs: {help: docs/help.yaml}` in `module.yaml`. Each section becomes a section of the
Help centre and each page is a Markdown file of the module.

```yaml
## docs/help.yaml
sections:
  - id: book_library
    title: Book library
    pages:
      - {title: "Book library: the guide", file: GUIDE.md}
      - {title: "Book library: the tutorial", file: TUTORIAL.md}
      - {title: "Book library: the data guide", file: DATA_GUIDE.md}
contextual: {my-screen: module-book_library-1#commands}  # F1: screen id to page#heading
knowledge: {loan: module-book_library-2}                # "What does this mean?": screen or kind to page
```

| Key | Does |
|---|---|
| `sections[].pages[]` | `title`, `file` (relative to the Help file), `group`, `summary`; `pack:` shows a page only while that pack is on; `engine:` greys it for administrators, and hides it from others, while the engine runs nowhere |
| `contextual` | **F1** on a screen opens that page and heading; pages are `module-<id>-<n>`, the n-th page of the section |
| `knowledge` | the page "What does this mean?" opens for a screen or a kind |
| `hub` | where the module's tiles stand on the Help hub (`position`) and its `most-used` pages |

A module's Help is listed and found by search only for people who have the module; a module added while the server runs brings its Help, and removing
it takes the Help away. `docs/knowledge/<id>.md` and `glossary.yaml` make the Knowledge page and the terms that `WHAT <term> <GO>` answers.

A section or a page of the **product's** Help can also be restricted by roles, with two different effects: a section with `roles:` is **not offered**
to others (not listed, searched or shown in the menu, though a link to one of its pages still opens), and a guide with `roles:` is **secret**: its
address answers 404 to anyone else. A module's pages take their audience from who has the module.

**UI**: **Help**, `HELP <GO>`, `HELP <WORD> <GO>` for a command's page, and **F1** on a screen.

<!-- screenshot: the module's Help section and the F1 panel on one of its screens -->

## Mock-ups first

Before building a new screen (a Home, a composed page, a playground), sketch two or three mock-ups, agree one with the people who will use it, then
build. Changing a picture is cheap; changing a page is not. Keep the chosen mock-up with the module's design notes.

---
Guide › 09 BI, lenses and Homes · [‹ previous](08-data-and-lake.md) · [contents](README.md) · [next ›](10-settings.md)
