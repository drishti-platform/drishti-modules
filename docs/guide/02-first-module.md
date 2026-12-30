---
title: Set up and your first module in 15 minutes
audience: developers new to Drishti
summary: "Set up and your first module in 15 minutes: chapter 02 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 02 Set up and your first module in 15 minutes · [‹ previous](01-concepts.md) · [contents](README.md) · [next ›](03-layout-naming.md)

# Set up and your first module in 15 minutes

You will create a Python module, check it, pack it and see it in the console. The data-only and Java paths differ only in what you write between
"create" and "pack" (chapters [03](03-layout-naming.md) and [07](07-java-modules.md)).

## Prerequisites: JDK 25, Python, no virtual environment created for you, no automatic installs

| You need | For |
|---|---|
| A Drishti install with `lib/drishti-server-<version>-exec.jar` | packing, checking and running modules |
| JDK 25 | the server and the module tools. Set `drishti.java.home`, `DRISHTI_JAVA_HOME` or `JAVA_HOME` |
| Python 3.11 or later (3.13 recommended), with PyYAML and the libraries of the console and of the Drishti Lake wheel | the command line, the generators and your engine code |
| Your modules checkout | where you write the module |

Nothing is installed for you. `setup` checks and prints each missing piece with the command to run; you run it. No virtual environment is created:
use your own Python, or a virtual environment you made yourself. No public registry is needed for anything Drishti ships.

```bash
## in <drishti>
python tools/drishti.py setup --check
```

The settings file names your folders. `setup` writes a `dev.ini` for you; the lines that matter here are:

```ini
drishti.home=/path/to/drishti
drishti.data.dir=/path/to/drishti-data
drishti.modules.home=/path/to/drishti/modules
drishti.java.home=/path/to/jdk-25
```

For a Java module you also need Maven 3.9 or later and the Module SDK (`python tools/drishti.py build sdk`), see [07](07-java-modules.md).

## Clone layout

Keep the repositories side by side, so tools find each other:

```
<work>/
  drishti/                 the install: tools/, lib/, config/, modules/
  drishti-modules/         your modules: modules/<id>/, examples/, tools/
  drishti-platform-engines/  the Python engine runtime (for tests that run engines)
```

The Python tests of an engine module find the engine runtime beside the modules checkout (`drishti-platform-engines` or `drishti-engines`);
otherwise set `DRISHTI_ENGINES_HOME`.

## Create a module with modgen new

`modgen new` copies a complete sample module written in Python (`sa_cva_py`), renames its id, package, engines and command words, adds the catalogue
row and generates the sample data, pages and engine files. There is no screen for this step.

```bash
## in <modules>
python tools/modgen.py new --id greet_py
```

```
created <modules>/modules/greet_py
next: python tools/test_module_layout.py --report; edit python/greet/maths.py and the parameter file
```

The id ends in `_py`, uses lower case letters, digits and `_`, and must be new. The result is a whole module:

```
modules/greet_py/
  module.yaml  README.md  functions.yaml
  packs/greet_py/  data/  lakes/  tables/  lenses/  homes/
  console/  cli/  docs/  engines/  python/greet/  tests/  tools/
```

Check the layout and run its tests:

```bash
python tools/test_module_layout.py --report
python -m pytest modules/greet_py/tests -q
```

The report has one row for your module with no failing rule (`greet_py ... 0/0`). The tests pass, and skip the ones that need a running server.

To start from a data-only module instead, copy [`examples/book_library`](../../examples/book_library/) to `modules/<id>` and rename the id inside;
it is explained in [R9](R9-book-library-files.md). For a Java module use the Maven archetype ([07](07-java-modules.md)).

## Build a pack

A module's commands come with it: the command line has a group named after each module in the modules folders. To use it before the module is
installed, give the command line a settings file of its own that names your source folder:

```ini
## cli.ini
drishti.home=/path/to/drishti
drishti.data.dir=/path/to/drishti-data
drishti.modules.home=/path/to/drishti-modules/modules
```

```bash
## in <drishti>
python tools/drishti.py --settings /path/to/cli.ini greet_py kinds
```

```
GREECVASN cva-sensitivities key SENS_ID        CVA sensitivities
GREECVAEX cva-exposures  key EXPOSURE_ID    CVA exposures
GREESACVA sacva-capital  key ROW_ID         SA-CVA capital
GREEBACVA bacva-capital  key ROW_ID         BA-CVA capital
```

```bash
python tools/drishti.py --settings /path/to/cli.ini greet_py verify     # keys, dates, sources and the contract rules of the sample data
```

```
cva-sensitivities: 3018 rows checked
cva-exposures: 180 rows checked
sacva-capital: 658 rows checked
bacva-capital: 123 rows checked
```

Run the engine kit, which writes a certificate for each engine, then pack and check:

```bash
## in <modules>
python tools/recertify.py --home <drishti> greet_py        # runs the kit and replaces the shipped certificates

## in <drishti>
python tools/drishti.py module pack <modules>/modules/greet_py --out <modules>/dist
python tools/drishti.py module verify <modules>/dist/greet_py-<version>.dmod --conformance --project <modules>/modules/greet_py
```

`pack` writes `greet_py-<version>.dmod` and its `.sha256`, with `<version>` taken from `module.yaml`. `verify` prints one line for each check from
C1 to C18 and exits 1 if one fails. What the kit and the checks do is in [13 Testing](13-testing.md).

## Install the module

Either of the following. **Add it to a running server** (one node):

- **UI**: **Admin → Modules** lists the packages available in the module folders; press **Add**, give a reason and say who may use it.
- **CLI**:

  ```bash
  python tools/drishti.py module add <modules>/dist/greet_py-<version>.dmod --reason "trying greet" --entitle everyone
  ```

  The path is read on the server's machine. You need an administrator holding `modules:install`; without `--entitle` only administrators see it. On
  a production installation the add waits for a second administrator ([12 Security](12-security.md)).

**Or copy the package into a modules folder and restart** (also the way for a cluster):

```bash
python tools/drishti.py module list                      # the .dmod files the server will read
cp <modules>/dist/greet_py-<version>.dmod <drishti>/modules/
python tools/drishti.py start server
```

Modules are on by default. To switch one off for a run, set `drishti.modules.greet_py.enabled=false`.

<!-- screenshot: Admin → Modules with greet_py added, its version and state -->

Load the sample data into a lake, and tell the server where that lake is:

```ini
## your settings file
[lake.greet_py]
root=/path/to/lakes/greet
```

```bash
python tools/drishti.py --settings /path/to/cli.ini greet_py build --lake /path/to/lakes/greet
```

`build` runs one Delta load for each kind and date of the sample. Add `--dry-run` to print the commands without running them. On a running server you
can also use **Admin → Data loads**. See [08 Data and the lake](08-data-and-lake.md).

## See the module in the console

1. **Admin → Modules** lists the module, loaded, with no refusal. CLI: `python tools/drishti.py module list --loaded`.
2. Open the module switcher and choose it, or type `MODULE greet_py <GO>`. Its Home opens.
3. Type a command word and an id, for example `GREECVASN SNS-20261204-00001 <GO>`. The record page opens. Pick the business date of the sample if the
   page reports no data for today.
4. Type `PLAY <GO>` for the playgrounds, and open **Help** for the module's section.

<!-- screenshot: the module's Home opened from the switcher -->
<!-- screenshot: a record page opened by the command word -->

Then check the whole installation:

```bash
python tools/drishti.py doctor --acceptance
```

It asks each loaded module's checks and opens every door ([11 health() and doctor](11-health-and-doctor.md)). To remove the module, use **Remove** on
its row, or `python tools/drishti.py module remove greet_py --reason "done trying"`. Its data stays in the lake.

---
Guide › 02 Set up and your first module in 15 minutes · [‹ previous](01-concepts.md) · [contents](README.md) · [next ›](03-layout-naming.md)
