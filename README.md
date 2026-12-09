<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# drishti-modules

**Start here: [Module Developer Guide](docs/MODULE_DEVELOPER_GUIDE.md)** (create, check and deploy a module; [one-page quickstart](docs/QUICKSTART.md); worked example in [examples/book-library](examples/book-library/)).

The first-party **modules** (`.dmod`) of the Drishti platform: content for a domain (data kinds and contracts, source mappings,
lenses, homes, BI models and reports, glossary, console parts, and where needed a thin server part) that more than one application,
or the Drishti Shell alone, can use.

> **Status: first modules built, not yet tested on a server.** `geography` and `energy_markets` (0.1.0) are coded with data; the other
> modules are documents only. Each module's README says what is built and what is planned; statements below about behaviour not built
> in a module are the planned design.

## Module standard

Every module has the same shape ([full standard](docs/MODULE_STANDARD.md), enforced by [`tools/test_module_layout.py`](tools/test_module_layout.py)):

```
modules/<id>/
  module.yaml  README.md  functions.yaml  pom.xml     manifest, readme, the one command catalogue, the pom
  packs/ data/ lakes/ bi/ lenses/ homes/ console/ cli/ docs/ tests/ tools/
  java/<id>/        Java modules only        python/<pkg>/   Python modules only (id ends in _py)
```

- One language per module: `java/` or `python/`, never both; a Python module's id ends in `_py`.
- Ids are `[a-z0-9_]` with at least one letter; module things are named by the id, data things by the domain.
- `functions.yaml` is the one command catalogue; code is its source and the COMMANDS docs are generated from it.
- Tests are in `tests/` (`test_<id>_<topic>.py`); tools are `build_content.py`, `generate_data.py`, `refresh_<source>.py`.
- Poms are templates: one root parent, three-line module poms.

## The dependency rule (one way)

> Module projects can include and refer to core Drishti, but not the other way round. (Owner, 2026-12-06)

- A module depends on the framework's **published SDK artefacts, pinned** (`sdk.pin`), may link the framework's docs and may run its tools.
- The framework never depends on, reads, names or links a module or this repository. A framework test that needs a module uses the
  framework's own neutral fixture module.
- A module never writes into the framework or into an application: it is installed into its own, app-owned module folder.
- Paths in module files are explicit: anchored to named roots (`${module.dir}`, `${lake.root}`, `${site.dir}`), never bare relative
  paths and never fixed folders; locations come from the app's `.ini` or environment variables (`DRISHTI_HOME`, ...).

## What a module is (and is not)

- A **capability** (pivot, BI, live tables, quality, compare, alerts) is framework machinery and stays in the framework.
- A **module** is *content* for a domain over those capabilities. It aggregates and compares data that a customer or a public
  source supplies. **Drishti is not a valuation or forecasting engine:** a figure that needs a model is shown as supplied, and a
  missing figure says exactly which data and attributes were not found.
- An **engine** (compute) lives in `drishti-platform-engines` or `drishti-risk`; a module may ship a built engine and pin its version.

## Layout

```
drishti-modules/
  README.md  LICENSE  catalogue.yaml  sdk.pin  pom.xml  pytest.ini     the index, the pinned SDK version, the root parent pom, the one pytest configuration
  modules/<id>/                                                          one folder per module: the standard tree above, in full in docs/MODULE_STANDARD.md
  examples/book_library/                                                 the worked example of the Module Developer Guide
  docs/                  MODULE_STANDARD.md  MODULE_DEVELOPER_GUIDE.md  QUICKSTART.md  DATA_CONVENTIONS.md
  tools/                 the generators (modgen*, docgen_fin, calcjava, functions_doc, modlib), the layout guard and the other guards, rename_ids.py
```

## Versioning

- **Each module has its own semantic version** (`module.yaml` is the one source; a kind removed or renamed is a major change).
  Tag `<id>/<version>`; the release asset is `<id>-<version>.dmod` with its SHA-256.
- **No release train.** A **catalogue release** (for example `catalogue-2027.01`) is the set of module versions proven together on
  one framework version. Applications and the Shell pin a catalogue release, or exact versions in a lock file.
- `catalogue.yaml` lists every module. It is hand-kept while the repository is documents only and generated from the released
  `module.yaml` files afterwards.

## How applications and the Shell use it

- **A concrete application** (Banking, Genomics) keeps only its own core modules in its repository and names the modules it pulls
  from here, by version, in its distribution file; its build fetches the `.dmod` files into the application's own module folder.
- **The Shell** is the framework's empty distribution. An administrator installs modules from a catalogue release into the running
  server (no restart); each user then activates the modules they are entitled to. Activating a module activates what it requires.
- Every module declares a `landing:` entry in `module.yaml` (the Sutra, route or Home that opens first); `module <id>` or the UI module
  switcher opens it, respecting per-user activation and entitlements (planned; framework support comes in i9f).
- Both kinds use the same `.dmod` and the same install, enable and entitlement model.

## Checking the modules

- `python tools/conformance.py --home <Drishti home with the i9f SDK> [<id> ...]`: validate, pack and conformance (C1 to C17) of each module in a
  staged copy, in dependency order (a module is checked with the packages it `requires:` beside it).
- `python modules/<id>/tools/build_content.py --check`: read-only; fails and lists the files that differ from the generator's output.
- Rule for ids in poms: the `artifactId` of every pom that packs a module is the module id; a Java module's aggregator `<id>-module` packs nothing.

## Modules in this repository

First four ([geography] and [energy_markets] built at 0.1.0, coded and not yet tested on a server; the other two documents only): [geography](modules/geography/README.md), [energy_markets](modules/energy_markets/README.md),
[it_operations](modules/it_operations/README.md) (with `capacity`), [retail_sales](modules/retail_sales/README.md).
**Naming rule:** module ids use only lower-case letters, digits and `_`, with at least one letter; a module whose logic is entirely Python has an id ending in `_py` (e.g. `energy_analytics_py`) and its catalogue row carries `language: python`. Existing ids still carry hyphens until the one-pass rename (`tools/rename_ids.py`).
The full catalogue of planned modules is in [catalogue.yaml](catalogue.yaml). Pace is deliberately slow: one module at a time.
**Ids:** module ids are lower case with only `[a-z0-9_]` (the rename of 2026-12-06 is applied; `tools/rename_ids.py` and `tools/id-renames.yaml` stay for the other repositories).
