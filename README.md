<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# drishti-modules

> Part of **Drishti 2027.1**, limited availability (internal and partner sites): [release page](https://github.com/drishti-platform/drishti-platform/releases) · [known limitations](https://github.com/drishti-platform/drishti/blob/main/docs/KNOWN_LIMITATIONS.md). Every module of this catalogue is a **sample**: sample or public data, no support promise.

**Start here: [Module Developer Guide](docs/MODULE_DEVELOPER_GUIDE.md)** (create, check and deploy a module; [one-page quickstart](docs/QUICKSTART.md); worked example in [examples/book_library](examples/book_library/)).

By language: [Python](docs/PYTHON_MODULE_DEVELOPER_GUIDE.md) · [Java](docs/JAVA_MODULE_DEVELOPER_GUIDE.md) · [Rust](docs/RUST_MODULE_DEVELOPER_GUIDE.md) (planned: the intended design only).

The first-party **modules** (`.dmod`) of the Drishti platform: content for a domain (data kinds and contracts, source mappings,
lenses, homes, BI models and reports, glossary, console parts, and where needed a thin server part) that more than one application,
or the Drishti Shell alone, can use.

Every module has a version of its own (`version:` in its `module.yaml`) and carries data, a function catalogue and its own README; [catalogue.yaml](catalogue.yaml) names each module's family,
state (`built` or `code-written`), dependencies and what it covers. Modules that already live in the framework or in an application are listed there too, with where they are.

## In Drishti s16

For framework 2.9.11.i16, built on Drishti API 1.4.0. Each changed module has a new version ([catalogue.yaml](catalogue.yaml)). A module's scheduled work runs
as a job of the server's one scheduler, visible on the Admin Jobs page; conformance proves that every declared door opens (C19); public and reference
tables declare `rows: open`, so people limited by a row rule still read them.

## Module standard

Every module has the same shape ([full standard](docs/MODULE_STANDARD.md), enforced by [`tools/test_module_layout.py`](tools/test_module_layout.py)):

```
modules/<id>/
  module.yaml  README.md  functions.yaml  pom.xml     manifest, readme, the one command catalogue, the pom (none in a Python module)
  packs/ data/ lakes/ rupaka/ tables/ lenses/ homes/ console/ cli/ docs/ tests/ tools/
  java/<id>/        Java modules only        python/<pkg>/   Python modules only (id ends in _py)
```

- One language per module: `java/` or `python/`, never both; a Python module's id ends in `_py`.
- Ids are `[a-z0-9_]` with at least one letter; module things are named by the id, data things by the domain.
- `functions.yaml` is the one command catalogue; code is its source and the COMMANDS docs are generated from it.
- Tests are in `tests/` (`test_<id>_<topic>.py`); tools are `build_content.py`, `generate_data.py`, `refresh_<source>.py`.
- Poms are templates: one root parent, three-line module poms. A Python module whose engines are named in `module.yaml` (`engines.python`) has **no pom and no
  Java at all**: the server's own `module pack`, `module kit` and `module verify` build and check it ([Python guide](docs/PYTHON_MODULE_DEVELOPER_GUIDE.md)).

## The dependency rule (one way)

> Module projects can include and refer to core Drishti, but not the other way round.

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
  docs/                  MODULE_STANDARD.md  MODULE_DEVELOPER_GUIDE.md  PYTHON_/JAVA_/RUST_MODULE_DEVELOPER_GUIDE.md  QUICKSTART.md  DATA_CONVENTIONS.md  EXAMPLE_BOOK_LIBRARY_FILES.md  bring-your-data/
  tools/                 the generators (modgen*, docgen_fin, calcjava, functions_doc, modlib), the layout guard and the other guards, rename_ids.py
```

## Versioning

- **Each module has its own semantic version** (`module.yaml` is the one source; a kind removed or renamed is a major change).
  Tag `<id>/<version>`; the release asset is `<id>-<version>.dmod` with its SHA-256.
- **No release train.** A **catalogue release** (for example `catalogue-2027.01`) is the set of module versions proven together on
  one framework version. Applications and the Shell pin a catalogue release, or exact versions in a lock file.
- `catalogue.yaml` lists every module.

## How applications and the Shell use it

- **A concrete application** (Banking, Genomics) keeps only its own core modules in its repository and names the modules it pulls
  from here, by version, in its distribution file; its build fetches the `.dmod` files into the application's own module folder.
- **The Shell** is the framework's empty distribution. An administrator installs modules from a catalogue release into the running
  server (no restart); each user then activates the modules they are entitled to. Activating a module activates what it requires.
- Every module declares a `landing:` entry in `module.yaml` (the Sutra, route or Home that opens first); `module <id>` or the UI module
  switcher opens it, respecting per-user activation and entitlements.
- Both kinds use the same `.dmod` and the same install, enable and entitlement model.

## Checking the modules

- `python tools/conformance.py --home <Drishti home with the SDK> [<id> ...]`: validate, pack and conformance (C1 to C18) of each module in a
  staged copy, in dependency order (a module is checked with the packages it `requires:` beside it).
- `python tools/conformance.py --home <home> --doors --settings <kit.ini> --modules-home <kit modules folder> [<id> ...]`: also installs each module that passed
  into the kit's running stack (`--console`, `--server`), restarts it and opens every door (`drishti.py doors`); needs `DRISHTI_TOKEN_SECRET`. Never a live stack.
- `python modules/<id>/tools/build_content.py --check`: read-only; fails and lists the files that differ from the generator's output.
- Rule for ids in poms: the `artifactId` of every pom that packs a module is the module id; a Java module's aggregator `<id>-module` packs nothing.

## Modules in this repository

One folder per module under [modules/](modules/); the list, families and dependencies are in [catalogue.yaml](catalogue.yaml), and each module's README
says what it holds. Examples: [geography](modules/geography/README.md) (the join keys of every map), [energy_markets](modules/energy_markets/README.md),
[it_operations](modules/it_operations/README.md), [retail_sales](modules/retail_sales/README.md).

**Naming rule:** module ids use only lower-case letters, digits and `_`, with at least one letter; a module whose logic is entirely Python has an id ending in `_py`
(e.g. `energy_analytics_py`) and its catalogue row carries `language: python`.

## IDE

There is no Java reactor to import at the root: open the repository root in **PyCharm** (the generators, guards and tests are Python; pick the interpreter you
installed `pyyaml` and `pytest` into, and run `pytest` from the root with the checked-in `pytest.ini`), and open `modules/<id>/java/<id>/pom.xml` in
**IntelliJ IDEA** (JDK 25) for a Java module's code. The Maven build of a module needs the Drishti SDK repository of an install, so build and check
through `tools/conformance.py` (above), not by importing the root pom. VS Code: open the folder; the Python and Java extension packs read the same files.
There are no checked-in run configurations.

## Compatibility

Modules are built against the Drishti API version in [`sdk.pin`](sdk.pin) and declare the framework ranges they need in `module.yaml` (`kernel`, `rachana`, `elements: '>=5.0 <6'`).
The versions that go together are in the index repository's `COMPATIBILITY.md`.
Engines that read through `inputs.columns(..)` need the worker SDK with that reader (Drishti Engines, the release that adds `columns.py`: 0.7.0).
After a change to a module's Python code, `python tools/recertify.py --home <Drishti home>` writes the shipped kit certificates again.
