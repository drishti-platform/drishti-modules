---
title: Module layout and naming
audience: all module developers
summary: "Module layout and naming: chapter 03 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 03 Module layout and naming · [‹ previous](02-first-module.md) · [contents](README.md) · [next ›](04-python-engines.md)

# Module layout and naming

## The module folder tree

Every module has the same shape; a data-only, Java and Python module differ only in `java/` or `python/`.

```
modules/<id>/
  module.yaml            the manifest; the version lives here
  README.md              what it is, contributes, COMMANDS, dependencies, data sources, install, status
  functions.yaml         the command catalogue
  pom.xml                Maven project (data-only and Java modules; none for a Python engine module)
  packs/<id>/            pack.yaml, contracts/<kind>.contract.yaml, sutras/<kind>.v1.sutra.yaml, config/about.yaml
  data/needs.yaml        the kinds it needs and provides
  data/testdata/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz
  lakes/<domain>.yaml    lake form: tables only, no location
  tables/<domain>/       *.table.yaml, *.model.yaml
  rupaka/                reports, boards, notebooks, themes (when it has them)
  lenses/<id>.yaml       its lens
  homes/<id>.home.yaml, <id>.measures.yaml          (<id>.panels.yaml optional)
  console/plugin.yaml    routes, menus, cards; pivot-presets.yaml, pages/, static/ (files named drishti_<id>_*)
  cli/<id>_cli.py        the one command-line group, named like the module
  docs/                  GUIDE.md DATA_GUIDE.md TUTORIAL.md help.yaml knowledge/<id>.md knowledge/glossary.yaml img/
  tests/                 <id>.acceptance.yaml, test_<id>_<topic>.py, kit/<engine-id>/ cases
  tools/                 build_content.py, generate_data.py, refresh_<source>.py
  java/<id>/             Java modules only
  python/<pkg>/          Python modules only; <pkg> is the id without _py
```

A module that has a part the kernel defines carries the folder of that name: `engines/`, `feeds/`, `reports/`, `blotters/`, `mappings/`,
`elements/`, `settings/`, `tokens/`, `i18n/`, `NOTICES/`, `dataload.yaml`. These are never allowed: `calc/`, `genui/`, `guides/`, `connectors/`,
`content.yaml`, `dmod/`, a committed `lib/`, and any tracked `*.jar`, `__pycache__` or `target/`. A module that provides no kinds may leave out
`packs/`, `data/testdata/`, `lakes/` and `tables/`. Keep folder names exact: a file in a folder with another name is not read.

The exact rules, as the guard reads them, are in [R2 Module folder standard](R2-folder-standard.md).

## Ids, names and versions

The id rule is in [01 Concepts](01-concepts.md#one-home-id-rule-for-every-module-id). A Python module's id ends in `_py`, and no other id does.
Two names run through a module:

| Name | Names | Example (`retail_sales`, domain `retail`) |
|---|---|---|
| **id** | the module and everything of it: pack, lens, Home, CLI group, acceptance file, knowledge page, tests | `packs/retail_sales/`, `homes/retail_sales.home.yaml`, `cli/retail_sales_cli.py` |
| **domain** (`domain:`) | its data: the lake domain, lake file, BI tables, test data folder | `lakes/retail.yaml`, `tables/retail/`, `data/testdata/retail/` |

A second pack is `packs/<id>_<part>/`. Java code is in the package `com.ash.drishtiplatform.modules.<id>`, with `<Camel>` the id in camel case
(`retail_sales` is `RetailSales`).

Names that must be unique across every installed module and the kernel:

| Name | Rule |
|---|---|
| command and pivot words | capital letters and digits |
| record id prefixes (`BK-`, `LN-`) | one per kind; the console recognises an id by its prefix |
| route aliases | not a reserved path or another module's |
| graph link field names | two modules that link one field name to different kinds cannot be on together, so give a shared key the label other modules give it |

**Versions** are semantic. `module.yaml` `version:` is the one source; `pom.xml` (when there is one), the README front matter and the generator's
specification equal it. Removing or renaming a kind is a major change. Release steps are in [14](14-packaging-release.md).

`tools/rename_ids.py --plan` prints what renaming ids would change, and `--apply` changes it, using `tools/id-renames.yaml`.

## Documentation every module needs

| Document | Holds |
|---|---|
| `README.md` | front matter (`module`, `title`, `domain`, `version`, `summary`), what it is, what it contributes, commands, dependencies, data sources, install, status |
| `docs/GUIDE.md` | hands on: prepare, install, enable, load, use, screens, troubleshooting, commands |
| `docs/DATA_GUIDE.md` | per kind a field table (`Column \| Type \| Presence \| Meaning`), keys, partitions, sources and licences, loading, samples |
| `docs/TUTORIAL.md` | steps with UI, CLI and the expected result |
| `docs/help.yaml` | the module's Help section ([09](09-bi-lenses-homes.md#help-helpyaml-contextual-help-and-roles)) |
| `docs/knowledge/` | the Knowledge page and the glossary |

`README.md` and `docs/GUIDE.md` each have a heading exactly `## COMMANDS`, with tables between `<!-- commands:begin ... -->` and
`<!-- commands:end -->` written from `functions.yaml` by `python tools/functions_doc.py <id>`. Write your own text outside the markers.

Documents say what the module does now: no version history, and status words that are true. Links in `docs/` must resolve **inside the package**;
name a file outside it in words, or give a full URL.

## The layout guard

One tool checks every module against the folder standard:

```bash
## in <modules>
python tools/test_module_layout.py --report      # the table: module by rule, with totals
python tools/test_module_layout.py --fix-plan    # the moves and deletes that would fix it; changes nothing
python -m pytest tools/test_module_layout.py     # one test per module and rule
```

```
module                  01 02 03 04 05 06 07 08 09 10 11 12 13 14   fail/allowed
greet_py                .  .  .  .  .  .  .  .  .  .  .  .  .  .    0/0
```

Each column is a rule; `.` means passed. Rules cover the id, the top names, the required files, Java or Python, the poms and versions, documents,
names, test data, tools, `functions.yaml` and that generated files are current. A new module passes with no allowance. There is no screen for this
step.

## Java or pure Python

| | Java module | Python module |
|---|---|---|
| Id | any, not ending in `_py` | ends in `_py` |
| Code | `java/<id>/`, one Maven project; `<Camel>Module` entry class; providers, controllers, engines; `java.jars: [<id>.jar]` | `python/<pkg>/` with `__init__.py`, `engines.py`, `__main__.py` |
| Declared in `module.yaml` | `java:` | `engines: {python: [...]}`, `python:` |
| Build | Maven with the SDK parent; `pom.xml` in the module and in `java/<id>/` | none: no pom, no `.java`, no jar |
| Tests | `java/<id>/src/test/java` | `tests/test_<id>_<topic>.py`, collected by one `pytest` run from the repository root |
| Libraries | your jars in the package | only vendored pure-Python wheels (`py3-none-any`) in `python/wheels/`; libraries with native code (numpy, pandas, polars, scipy) are declared as `python.host-requires` and must already be on the node |

The poms are templates written by the generators: they differ between modules only in id and version, their parent is the SDK's module parent at the
version in `sdk.pin`, and you do not edit them by hand. A module with no provider, controller or engine has no `java/` folder and packs itself.

For a Python module the manifest says what it needs from the node:

```yaml
python:
  version: "3.11"                       # the least Python on the node
  path: [python]
  host-requires: {numpy: ">=2.0", polars: ">=1.0"}
```

The server checks this on every node where the module computes and refuses the module there with the `pip install` command to run when a library is
missing or too old. It never runs it. Engines are in [04](04-python-engines.md); Java in [07](07-java-modules.md).

**Test data** has one naming rule whatever the language: see [08](08-data-and-lake.md#jsonl-standard).

---
Guide › 03 Module layout and naming · [‹ previous](02-first-module.md) · [contents](README.md) · [next ›](04-python-engines.md)
