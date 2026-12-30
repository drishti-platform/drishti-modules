---
title: Data and the lake
audience: all module developers
summary: "Data and the lake: chapter 08 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 08 Data and the lake · [‹ previous](07-java-modules.md) · [contents](README.md) · [next ›](09-bi-lenses-homes.md)

# Data and the lake

## JSONL standard

All data a module carries or generates is **JSON Lines**: one JSON object per line, UTF-8, gzipped when committed (`.jsonl.gz`). No CSV, no
Parquet, no JSON arrays. Timestamps carry an offset or `Z`. Generating and loading are separate steps:

```
generator or refresh script  ->  JSONL  ->  loader  ->  Delta table  ->  connector  ->  pages
```

Test data is named by its date, because the loader reads the business date from the name:

```
data/testdata/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz
```

A file with no date in its name needs `--as-of` when it is loaded. Each file has fewer than 10,000 rows. The command line of a module checks the
data against its contracts without a server (the group is found through your settings file, see
[02](02-first-module.md#build-a-pack)):

```bash
python tools/drishti.py greet_py verify
```

The loaders also read a `.jsonl` inside a `.zip`, `.tar`, `.tar.gz` or `.tgz` archive: a zip is one table and one date, a tar holds
`<table>/<YYYY-MM-DD>/` folders. A file is refused whole, before a row is written, when an archive has unsafe member names, links, encrypted or
nested archives, or passes a size limit:

| Setting | Default | Limits |
|---|---|---|
| `lake.archive.max-mb` | 102400 | total expanded megabytes |
| `lake.archive.max-ratio` | 200 | expanded to compressed |
| `lake.archive.max-members` | 100000 | files in the archive |
| `lake.archive.max-member-mb` | 20480 | one file's expanded megabytes |

## Samples and cut_samples

Synthetic data comes from a **seeded generator**, `tools/generate_data.py`: fixed seed, same bytes every time, no network. It takes `--out`,
`--seed` and `--as-of`. Keep the sample small enough for a laptop and commit it; make larger sets on demand and do not commit them. Never commit
customer data or real personal data.

```bash
## in <modules>
python modules/<id>/tools/generate_data.py --out modules/<id>/data/testdata
python modules/<id>/tools/build_content.py --check    # lists any generated file that differs; writes nothing
```

Public data is refreshed by one script per source, `tools/refresh_<source>.py`, never one combined script. The script writes the same layout.

A pack's `samples/` folder (`samples/catalog.jsonl` and one `<kind>.jsonl` per kind) holds a few records the designer and pack checks use. Make it
from your own loaded data with **Build → New pack** or `python tools/drishti.py pack make`, or write it by hand.

## Delta, Iceberg and stores (links)

The default store is **Delta Lake**; Apache Iceberg is a full alternative (`format: iceberg`). Other stores (PostgreSQL, Aerospike, DuckDB, files,
in-memory and more) are connector types: see the server's
[data lake guide](https://github.com/drishti-platform/drishti/blob/main/docs/guides/DATA_LAKE_GUIDE.md) and
[store guides](https://github.com/drishti-platform/drishti/tree/main/docs/guides/stores). A module does not choose the store: the site binds
each kind to one, on **Admin → Data bindings**.

The module ships a lake form, `lakes/<domain>.yaml`, which declares tables and never a location, and a pack connector template that reads it:

```yaml
## lakes/library.yaml
lake: library
format: delta
tables:
  library.loan:
    uri: "${lake.root}/library/loan"
    format: delta
    contract: "loan@1"
    id: LOAN_ID
    promote: [LOAN_ID, BOOK_ID, BRANCH, LOANED_ON, DUE_ON, RETURNED_ON, LATE_FEE]
    retention: 400
```

```yaml
## packs/book_library/pack.yaml
connectors:
  book_library_store:
    plugin: delta
    enabled: "${DRISHTI_LAKE_ENABLED:true}"
    kinds: [book, loan]
    settings:
      lake: library
      lake-tables: "library.book,library.loan"
      mode.loan: effective
      layout: {loan: {search: true}}
```

The site says where the lake is, in its settings file: `[lake.library]`, then `root=<folder or object storage URL>`. Load and inspect:

```bash
python tools/drishti.py book_library build --lake <lake folder> --dry-run     # print the loads
python tools/drishti.py book_library build --lake <lake folder>               # one load per kind and date
python tools/drishti.py lake show                                             # lakes and tables as the server reads them
python tools/drishti.py lake check                                            # connectors name known lakes; files match tables
```

**UI**: **Admin → Lakes** shows each table's dates and size; **Admin → Data loads** shows what was loaded and what is late.

<!-- screenshot: Admin → Lakes with the module's tables -->

`--lake` is a folder, or the name of a lake file in the install's `config/lakes/`. A load replaces only the dates in its input when run with
`--mode overwrite-dates`, which the module's `build` uses, so re-running a day is safe.

## Table naming, keys and business date

- A table is `<domain>.<kind>` in `${lake.root}/<domain>/<kind>/`.
- Every kind has a business key and a record id with a fixed prefix (`BK-00001`), declared in its contract (`key:`, `id-pattern:`).
- Column names are UPPER_SNAKE.
- Every table has `business_date` (the partition), `source` (where the row came from) and `loaded_at` (set by the loader). Rows are never updated
  in place.
- **Reference tables** are loaded as dated snapshots, the full set on each refresh date. **Series tables** get new rows for each business day.
- A question about a date gets the table as it stood then: for reference tables the latest snapshot on or before the date. Rows valid over a
  period also carry `VALID_FROM` and `VALID_TO` (empty means open).

A search that reads nothing for the date asked offers the newest date that has data. That offer is never after business today (the configured
`drishti.business-date.today`, else the clock's, rolled back to a business day).

## Contracts per mnemonic

Each kind has one contract in the pack, `contracts/<kind>.contract.yaml`, with `kind`, `mnemonic`, `pack`, `version`, `class`, `status`, `title`,
`description`, `source`, `grain`, `key`, `id-pattern`, `dated-by`, `cadence`, `binding-hint` and `fields`:

```yaml
kind: loan
mnemonic: LIBLN
pack: book_library
version: "1.0"
grain: "One row per loan per business date, keyed by LOAN_ID."
key: [LOAN_ID]
id-pattern: [^LN-]
dated-by: business_date
binding-hint: {lake-table: library.loan, partition: [business_date], test-data: [data/testdata/library/loan]}
fields:
  - {name: BOOK_ID, type: id, presence: required, description: The book lent, example: BK-00003, link: book}
  - {name: BORROWER_NAME, type: text, presence: required, mask: redact, sensitivity: personal, description: Borrower, example: Garland Hartwell}
```

- A field has `name`, `type`, `presence` (`required` or `optional`), `description`, `example`, and where it applies `unit`, `pattern`, `enum`,
  `link`, `mask` and `sensitivity`. Types: `id`, `text`, `code`, `date`, `timestamp`, `amount` (state the unit), `integer`, `flag`, `record`,
  `record list`, `geometry-ref`. Mark an unknown fact `review`; do not invent it.
- `validation:` rules are `required`, `unique`, `pattern`, `enum`, `link` and `range`.
- A contract names no storage: a `storage:` block is refused. `binding-hint` tells the site what it usually binds.
- **Masks**: a personal field gets `mask: redact` (or `last4`, `band`). A reader without the `raw` permission sees `•••`. `audit: every-view`
  records each read in the audit trail. Row rules are the site's: the module names the field.

Every contract file also has a readable page for your data's users: **Help → Data contracts**, or `python tools/drishti.py contract show`.

`data/needs.yaml` lists the kinds the module reads with a contract range:

```yaml
needs:
  - {kind: book, contract: ">=1.0 <2", required: false}
```

A kind the module computes is not a need.

## Lake independent of packs

A lake table is named by its **data** (`<domain>.<kind>`), not by a pack or module. Renaming a pack or moving a kind to another module never
renames or moves a table, and removing a module leaves its data in the lake. Give a module its own domain and keep it.

## Joins across modules

A column that points at another kind is a **link**: `link:` in the contract, holding the other kind's id, never a copy of its attributes. To join to
another module's kind, require it as optional and list the kind as not required:

```yaml
## module.yaml
requires: {optional: {geography: ">=0.1 <1"}}
## data/needs.yaml
needs:
  - {kind: country, contract: ">=1.0 <2", required: false}
```

The module still starts without it, and the feature that needs it says which data was not found. Shared keys: country is ISO 3166-1 alpha-2
(`COUNTRY_ISO2`), admin-1 is ISO 3166-2 (`ADMIN1_ISO`), time zone is the IANA name, currency is ISO 4217. The `geography` module owns the
country, admin-1, city and time-zone kinds. Because one server holds one graph field per name, two modules that link one field name to different
kinds cannot be on together.

## Public versus internal-only data

The `DATA_GUIDE` of a module lists every public source with its licence and terms. The listing is a summary: check each source's current terms
before committing or shipping its data. Data whose terms forbid redistribution is **internal only**: used in local demos, switched off in shipped
bundles, and cleared before any external or client use.

## Loading demo data: lake demo --add-testdata MODULE

`lake demo` builds the demo lakes from the framework's test data. An application or module that ships its own `testdata/testdata.yaml` is added to
the same build, never replacing the framework's data:

```bash
python tools/drishti.py lake demo --add-testdata <module id or folder>      # repeat the option for several
```

Each dataset names its folder, pack, kind, connector, key and files, and the lake it is written into (`lake:`), for example in the Genomics
application:

```yaml
## testdata/testdata.yaml
business-dates: ["2026-11-16"]
datasets:
  - folder: genomics-showcase/study-gene
    pack: genomics-showcase
    kind: study-gene
    connector: genomics-showcase-store
    key: GENE
    snapshot: true
    captured: "2026-11-16"
    documents: 2000
    files: [study-gene.2026-11-16.jsonl.gz]
    lake: genomics-showcase
```

```bash
python tools/drishti.py lake demo --add-testdata genomics
```

Add `--only <prefix>` to build a part. The module's own `<id> build` command (above) is the other way, for the data in `data/testdata/`.

---
Guide › 08 Data and the lake · [‹ previous](07-java-modules.md) · [contents](README.md) · [next ›](09-bi-lenses-homes.md)
