---
title: Module Developer Guide
audience: developers who create, check and deploy a Drishti module
summary: "From an empty folder to a module running in a Drishti install: layout, manifest, data, BI, UI, commands, Python, documents, checks C1 to C15, deploy, test, release, troubleshooting, with one worked example"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Module Developer Guide

You read this guide once, then you can **create a module, check it and deploy it** into a Drishti install. Every command and key below was
read from the framework's code or documents (named in each chapter) or was run for this guide. Where something was **run**, it says so;
where it is **verified against a document only**, it says that; where the framework does not do it yet, it says **planned (i9f)**.

> **What was run for this guide (2026-12-06).** The worked example (chapter 16) was created in a scratch folder with this repository's
> generator, the unstaged manifest was refused by the SDK's verifier (the refusal texts in chapter 4 and 15 are real), and the example
> was staged, packed and checked with `mvn verify` against the SDK `2.9.11.i9e` (result in section 16.6). **Not run:** nothing was installed
> into a server and no server was started (a rehearsal was using the machine). The deploy chapter (12) is *verified against the
> framework's deployment, operations and admin guides; to be walked on a server in i9f.*

Contents: 1 What a module is · 2 Prepare your environment · 3 Naming · 4 Create a module · 5 Data · 6 BI · 7 UI · 8 Commands ·
9 Pure-Python modules · 10 Documents every module needs · 11 Build, pack and check · 12 Deploy into an install · 13 Test · 14 Release ·
15 Troubleshooting · 16 Worked example: `book-library` · 17 Gaps found in the framework documents.

Ten-step short form: [QUICKSTART.md](QUICKSTART.md). The files of the example, complete: [EXAMPLE_BOOK_LIBRARY_FILES.md](EXAMPLE_BOOK_LIBRARY_FILES.md) and
`examples/book-library/`.

---

## 1. What a module is

A **module** is a package (`<id>-<version>.dmod`, a zip) that adds a capability to a Drishti install: data kinds and their contracts, pages,
command words, menus, BI models, help, and where needed code. It is installed by putting the file in the install's modules folder and
restarting; it is removed by taking the file out. The framework (the kernel) never changes for a module.

### 1.1 Content module or module with code

| Kind | What it holds | Example here | How its code runs |
|---|---|---|---|
| **Content module** | YAML, data, docs only: pack (kinds, contracts, Sutras), lake form, lens, Home, BI, console plugin, glossary, a CLI group file | `geography`, `energy-markets`, `book-library` | no module code on the server; the kernel draws the pages and the connector reads the data |
| **Module with Java** | the above plus `java/<project>/` (a Maven project): the `DrishtiModule` entry class, REST controllers, engines, `KindProvider`s | the framework's stock `market-data` | its own class loader in the server; manifest section `java:` |
| **Module with Python** | the above plus Python packages the kernel's worker pool runs (`python:` section: vendored pure-Python wheels only) or, today, a worker the operator or a schedule starts | `energy-analytics-py` | see chapter 9 |

Most modules are content modules. Start there: a module with no code can still have its own lens, Home page, BI models, words and help.

### 1.2 Shell module or add-on

Each catalogue row (`catalogue.yaml`) says `use: shell` or `use: add-on`.

- A **shell** module is useful alone in an empty Drishti (the *Drishti Shell*, the framework's empty distribution): `geography`, `energy-markets`, `book-library`.
- An **add-on** needs another module's data: `energy-analytics-py` requires `energy-markets` (`requires:` in `module.yaml`).
  A hard `requires:` means the module is refused when the other is missing; an `optional:` entry means "use it when present": the module starts
  without it and the feature that needs it says which data was not found.

### 1.3 The one-way rule

> Module projects can include and refer to core Drishti, but not the other way round. (Owner, 2026-12-06)

- A module builds against the framework's **published SDK, pinned** in `sdk.pin`; it may link the framework's documents and run its tools.
- The framework never depends on, reads, names or links a module or the modules repository. (A framework test that needs a module uses the
  framework's own neutral fixture module.)
- A module **never writes into the framework or into an application.** It is installed into the app's own module folder, and everything
  it writes at run time goes under the install's data folder.
- Paths in module files are explicit: anchored to named roots (`${module.dir}`, `${lake.root}`, `${site.dir}`), never bare relative paths and never
  fixed folders.

### 1.4 What a module is not

A **capability** (pivot, BI, live tables, quality, compare, alerts) is framework machinery and stays in the framework; a module is *content*
for a domain over those capabilities. A module aggregates and compares what a customer or a public source supplies. **Drishti is not a valuation or
forecasting engine:** a figure that needs a model is shown as supplied, and a missing figure says exactly which data and attributes were not found.
An **engine** (compute) lives in `drishti-engines` or `drishti-risk`; a module may ship a built engine and pin its version.

---

## 2. Prepare your environment

Nothing here is installed for you: the setup tools check and print the command, you run it.

| You need | Detail |
|---|---|
| **JDK 21** | Maven runs the framework's packer and verifier with *the Java that runs Maven*, so run Maven on a JDK 21 (`JAVA_HOME`); the parent compiles with `release 21`. |
| **The Module SDK** | A folder `<Drishti home>/sdk/` made from a framework checkout or release: `python3 tools/drishti.py build sdk` (options `--java-home DIR`, `--offline`, `--dry-run`). It holds `repo/` (a Maven file repository: the kernel API, `drishti-module-parent`, the archetype), `settings.xml` (that repository by absolute path) and `schemas/`. Maven runs `package`, never `install`. |
| **The server jar** | `<Drishti home>/lib/drishti-server-<version>-exec.jar`: the packer and the verifier are its `module` command. Version = the SDK's version. |
| **`sdk.pin`** | One line in this repository (today `2.9.11.i9e`): the framework version every module here builds against. A module's `pom.xml` names `drishti-module-parent` at exactly this version. A module of your own repository pins its own. |
| **Maven** | `mvn` 3.9+. Use **your own Maven repository folder**, never the user default one: `export MAVEN_OPTS="-Dmaven.repo.local=<your own Maven repository folder>"`. The parent's plugins (`exec-maven-plugin`, `flatten-maven-plugin`, `maven-compiler-plugin`, `maven-surefire-plugin`, `maven-jar-plugin`) come from your own repository or mirror, not from the SDK; once they are in it, `mvn -o` works offline. |
| **`drishti.home`** | Only as `-Ddrishti.home=<Drishti home>` on the Maven command line. The parent never reads an environment variable for it, so a build never reads another install. |
| **Python 3** | The interpreter your install names. The generators of this repository need only the standard library. To run a module's CLI group (`drishti.py <group> ...`) the interpreter that runs `tools/drishti.py` needs the **Drishti Lake wheel** (`drishti_lake`, pinned in `lib/lake-wheel.pin`, today 0.9.4). |
| **Lake wheel** | Build it once: `uv build --wheel drishti-lake/python --out-dir <Drishti home>/lib/wheels` from a Lake checkout at the tag the pin names, or take it from a release bundle; `python tools/lake/lakewheel.py` checks it. A pure-Python wheel can sit first on `PYTHONPATH` without being installed. |
| **No auto-install** | `drishti.py setup` checks and prints the pip command; you run it. A module never installs a library: its `check` command prints what is missing and the command (chapter 9). No `.venv` is created for you, no public registry is used for shipped dependencies. |

Check the toolchain (verified against `KERNEL_AND_MODULES.md` section 8.1 and `DEVELOPER_GUIDE.md` section 1.6; the SDK folder and jar of
`2.9.11.i9e` were used in the run for this guide):

```bash
export JAVA_HOME=<JDK 21 folder>
export MAVEN_OPTS="-Dmaven.repo.local=<your own Maven repository folder>"
export DRISHTI_HOME=<Drishti home>          # the folder with lib/ and sdk/
ls $DRISHTI_HOME/lib/drishti-server-*-exec.jar $DRISHTI_HOME/sdk/settings.xml
cat sdk.pin                                  # the version to put in a pom's parent
java -jar $DRISHTI_HOME/lib/drishti-server-*-exec.jar module      # prints the usage of the module tool
```

---

## 3. Naming

### 3.1 The rule today

A module id (`id:` in `module.yaml`, the folder, the class-loader name, the REST prefix `/m/<id>/`, the Maven `artifactId`) is lower case letters, digits and
hyphens: `[a-z][a-z0-9-]{0,63}` (`DmodManifest`, check V1). The verifier says so in words:

```
refused: .../module.yaml: module.yaml: `id` must be lower-case letters, digits and dashes (found Book_Library)
```

(that text was produced by the SDK's verifier for this guide; an underscore is refused today as well).

### 3.2 The owner standard, coming with the next framework release

Owner, 2026-12-06: a module name contains only alphanumerics and underscore, with at least one letter: `^(?=.*[a-z])[a-z0-9_]{1,64}$`,
lower case only (case-insensitive file systems). A pure-Python module ends in `_py`. Today's `energy-analytics-py` becomes `energy_analytics_py`.
It is **planned**: the pinned SDK (`2.9.11.i9e`) still refuses underscores (the rule is one shared validator, `ModuleIds`, in the framework; this repository's README says the rename is applied once a framework release accepts underscores, the stock, Banking and Genomics modules following in i9f). This repository prepares the one-pass rename:

```bash
python3 tools/rename_ids.py --root . --plan            # prints every change, changes nothing (the default)
```

`tools/id-renames.yaml` is the map; `--apply` refuses until the framework accepts underscores. **Name a new module today with a hyphen rule id
(`book-library`)**; the rename script will change it, and every reference to it, in one pass. Do not add hand-made aliases.

### 3.3 Words, prefixes and other names must be unique

| Name | Rule | Check |
|---|---|---|
| Command word (mnemonic), e.g. `LIBBK` | capitals and digits; unique across every installed module **and** the kernel's own words | `check_words` of `tools/modgen_fin.py` reads the other modules of this repository and the framework's contracts before generating; the kernel refuses a clash at load (V6): the newcomer is refused whole, never resolved by order |
| Pivot word, e.g. `LIBBRN` | same | same |
| Record id prefix, e.g. `BK-`, `LN-` | one prefix per kind, unique across modules (the console's graph recognises an id by its prefix) | `check_words` (a clash is real: `PPF-` was taken, so private-markets uses `PMP-`) |
| Route path alias | outside `/m/` only for Drishti-signed modules | V6 |
| Kind name | unique inside its pack; the lake table is `<domain>.<kind>` | contract check C8 |

**Kernel words and paths are reserved**: `PIVOT`, `BI`, `FUNC`, `FORM`, `HELP`, `WHAT`, `DATAMAP`, `EXPORT` and the others in
`KERNEL_AND_MODULES.md` section 9.9, and the paths `/t`, `/pivot`, `/bi`, `/build`, `/admin`, `/help`, `/data`, `/static`, `/m`, `/api`, `/embed`,
`/public`, `/healthz`, `/readyz`. Prefix your words with a short code of the module (`LIB...`).

The **domain** (`domain:`) is separate from the id: `book-library` has domain `library`, so its tables are `library.book` and `library.loan`, in
`${lake.root}/library/<kind>/`.

---

## 4. Create a module

### 4.1 Three ways to start

| Way | For | How |
|---|---|---|
| **This repository's generator** | a content module that is data first (most modules) | write a small specification, `modules/<id>/tools/build_content.py` (kinds as field tables) and a seeded sample-data generator; run `python3 modules/<id>/tools/build_content.py`. `tools/modgen.py` is the core (it reads the field tables of `docs/DATA_GUIDE.md` and writes pack, contracts, Sutras, lake form, needs, console plugin, lens, Home, BI, glossary, help, acceptance file, `module.yaml`, `pom.xml`); `tools/modgen_fin.py` + `tools/docgen_fin.py` wrap it, take the field tables as one compact string per kind, write the sample data and the four documents, the CLI group and the `commands:` block, and check the sample against its own contracts. They were written for the finance batch but the wording is neutral; chapter 16 uses them for a library. |
| **The framework archetype** | a module with a Java part | `mvn -s <home>/sdk/settings.xml archetype:generate -DarchetypeGroupId=com.ash.drishti -DarchetypeArtifactId=drishti-module-archetype -DarchetypeVersion=<sdk.pin> -DarchetypeRepository=file://<home>/sdk/repo -DgroupId=com.example.greet -DartifactId=greet -Dpackage=com.example.greet` (`DEVELOPER_GUIDE.md` section 1.6). It makes the one layout with `java/<artifactId>/`, a sample kind, page, guide and tests; `mvn verify` is green on the first run. |
| **By hand** | when you want full control | make the folders of section 4.2 and write the files; keep `docs/README`-level documents and the layout names exact. |

`tools/modules.py new <id>` (one command to scaffold) is in the plan of this repository and **not built**.

### 4.2 The module layout

> **To be aligned with the module folder standard (in design).** The owner has asked for a module folder standard covering Java, Python and content
> modules. This section follows the kernel's `module-layout.yaml` as it is today and will be revised when the standard is approved.

The one standard layout is the kernel's `module-layout.yaml` (`kernel/drishti-api/.../resolution/module-layout.yaml`): the packer, the overrides view,
`tools/test_module_layout.py` and `drishti.py setup` all read that one file. A name at the top of a module folder is either **content** (packed as it
is), **build** (allowed, never packed) or not part of the module at all (the packer leaves it out and says so).

**Content names** (packed):

| Name | Holds | Required |
|---|---|---|
| `module.yaml` | the manifest (section 4.3) | **yes** |
| `README.md` | what the module is (front matter first) | yes (C7) |
| `docs/` | `help.yaml`, guides, tutorials, `knowledge/` pages and `glossary.yaml`, images; the GenUI tool suggestions `docs/genui-tools.yaml` | yes: Help, one guide, one tutorial (C7) |
| `packs/<pack>/` | the pack: `pack.yaml`, `contracts/`, `sutras/`, `config/about.yaml`, samples, `connectors:` templates | yes when the module owns kinds (C8) |
| `data/` | `needs.yaml` (the kinds it needs), `testdata/<domain>/<kind>/<kind>.<date>.jsonl.gz` | `needs.yaml` when `data.needs` is named |
| `lakes/` | its lake forms: tables only, no location | no |
| `bi/` | `tables/<domain>/*.table.yaml` and `*.model.yaml`; reports, boards, notebooks, themes under `bi/` | no |
| `lenses/` | lens files (menus, Home, Help of a lens) | no |
| `homes/` | `*.home.yaml`, `*.measures.yaml`, `*.panels.yaml` | no |
| `console/` | `plugin.yaml` (format 2), `pivot-presets.yaml`, `templates/`, `pages/`, `static/` (`drishti_*` files), `java/` | when the module has pages or words |
| `cli/` | its command group file(s) for `drishti.py <group>` | no |
| `tests/` | `<id>.acceptance.yaml` and conformance tests (never loaded by the server) | no (recommended) |
| `java/` | the module's jars (only jars directly in it are packed); the Maven projects are `java/<project>/` | only for a Java module |
| `lib/` | third-party jars the module needs (declared `java.lib`) | no |
| `python/` | Python packages for the kernel's worker pool; `wheels/` | only for a Python part |
| `engines/`, `feeds/`, `reports/`, `settings/`, `tokens/`, `i18n/`, `elements/`, `guides/`, `connectors/`, `mappings/`, `blotters/` | engine entries, feed definitions and scripts, report definitions, settings schema and defaults, API token scopes, message bundles, the module's own Elements library, guide files, connector templates, source mappings, blotter declarations | no |
| `functions.yaml`, `dataload.yaml` | words and their APIs; the module's inbox rules | no |
| `NOTICES/` | `LICENSE`, `THIRD-PARTY-NOTICES.md` | no |

**Build names** (allowed at the top, never packed): `pom.xml` (the Maven project), `tools/` (generators and refresh scripts; build-only), `content.yaml`
(read by the packer, then dropped), `target/`.

**Not in the layout:** `calc/` and `genui/` folders do not exist. A module's functions belong in `java/` or `python/`; its GenUI tool suggestions
are one file, `docs/genui-tools.yaml`.

Keep the folder names exact: a `homes/` file in a folder called `home/` is simply not read.

### 4.3 `module.yaml`

The manifest is read by `DmodManifest`: **an unknown top-level key refuses the whole module** (V1). Every key it knows:

| Key | Req. | Meaning | Example |
|---|---|---|---|
| `format` | yes | manifest format | `format: 1` |
| `id`, `version`, `title`, `about`, `domain` | yes | identity (section 3); semver; words for Admin and Help | `id: book-library` |
| `publisher` | yes | `{id, name, contact}` | `publisher: {id: example, name: Example Publisher}` |
| `licence.feature` | yes | the licence feature that unlocks it; `limits:` it understands | `licence: {feature: book-library}` |
| `kernel`, `rachana`, `contracts`, `plugin-api`, `elements` | yes | version ranges it was built for (V3 checks those the host knows) | `kernel: ">=0.2 <1.0"`, `elements: ">=3.6 <4"` |
| `origin` | no | `first-party` or `third-party` (default). First-party is *claimed*, then verified against the install's `first-party.yaml`; a claim that does not verify loads as third-party | `origin: third-party` |
| `requires` | no | other modules with ranges; `optional:` ones used when present | `requires: {geography: ">=0.1 <1", optional: {market-data: ">=1.0 <2"}}` |
| `conflicts` | no | modules it cannot run beside | `conflicts: [old-library]` |
| `provides.kinds` | no | the kinds it owns, by pack | `provides: {kinds: {book-library: [book, loan]}}` |
| `packs` | no | `folder:` and `list:` | `packs: {folder: packs, list: [book-library]}` |
| `data.needs` | no | the kinds it reads, with contract ranges | `data: {needs: data/needs.yaml}` |
| `console` | no | `plugin:`, `pivot-presets:`, `handlers:`, `elements:` | `console: {plugin: console/plugin.yaml, pivot-presets: console/pivot-presets.yaml}` |
| `functions` | no | its command words (`word:`) | `functions: [{word: LIBBK}]` |
| `lenses`, `home` | no | lens file; `home: {home: <id>, file: homes/<id>.home.yaml}` | see the example |
| `docs` | no | `readme`, `help`, `guides`, `tutorials`, `knowledge`, `glossary`, `features` | see the example |
| `cli` | no | list of command-group files for `drishti.py` | `cli: [cli/book_library_cli.py]` |
| `api` | no | `prefix:` (REST namespace), `tokens:` | `api: {prefix: library}` |
| `java` | no | `jars:`, `lib:`, `entry:` (the `DrishtiModule` class), `spring:`, `exports:`, `native:` | `java: {jars: [acme.jar], entry: com.example.Acme}` |
| `python` | no | `version`, `path`, `wheels`, `requires`, `engines`, `pool` (chapter 9) | `python: {version: "3.10", engines: [pkg.mod:Cls]}` |
| `compute`, `feeds`, `bi`, `settings`, `events`, `parts`, `resources`, `health`, `blotters`, `dataload`, `connectors`, `mappings`, `sections`, `kernel-internals`, `kernel-build` | no | engines, feed definitions, BI folders, settings schema and defaults, events, placement parts and resource classes, expected memory (`resources: {memory-mb: 64}`), health checks, ... (`KERNEL_AND_MODULES.md` section 3.3) | |
| `taint` | never | set by the kernel; a manifest that has it is refused | |

**Keys the pinned SDK refuses today: `landing:`, `commands:`, `calc:`, `genui:`.** The owner decided (2026-12-06) that every module declares a
landing page and documents its commands; the framework's manifest parser does not accept those keys yet (**planned (i9f)**: `landing:`, `calc:`,
`genui:` and a commands listing). The refusal, as the SDK's verifier prints it:

```
refused: .../module.yaml: module.yaml: unknown field `landing`
refused: .../module.yaml: module.yaml: unknown field `commands`
```

How this repository handles it, until i9f:

1. The committed `module.yaml` **keeps** `landing: "home:<home>"` (one line, anywhere) and a `commands:` block (the last block of the file) because they are
   the owner's required declarations and the framework will read them.
2. Before `pack` and `verify`, a **staged copy** of the module folder is made with those two removed (command in section 11.1). The package and the
   conformance run use the staged copy; the committed file is never changed.
3. `calc:` and `genui:` are not top-level keys here at all: functions belong to `java/` or `python/`; GenUI tool suggestions are the file
   `docs/genui-tools.yaml`, named inside the `commands:` block.
4. A module that **requires another module** is staged without the hard `requires:` too when the SDK jar in use loads one module at a time;
   the jar of the lane used here installs the required modules from the packages beside the one checked (or `--with`), so the requirement can stay.

Order of keys does not matter; the blank line before `commands:` is only habit. **Never** set `taint`; **never** list a key from a newer framework.

---

## 5. Data

Rules every module's data follows are in [DATA_CONVENTIONS.md](DATA_CONVENTIONS.md) (one home, not repeated here). In short:

### 5.1 Kinds and contracts

A **kind** is a record type (`book`, `loan`). The module declares the kinds it owns in `provides.kinds` and writes **one contract per kind**:
`packs/<pack>/contracts/<kind>.contract.yaml` with `kind`, `mnemonic`, `pack`, `version`, `title`, `description`, `source`, `grain`, `key`, `id-pattern`,
`dated-by`, `cadence`, `binding-hint` (lake table and test-data folder) and `fields` (`name`, `type`, `presence`, `description`, `example`; where it
applies `unit`, `pattern`, `enum`, `link`, `mask`, `sensitivity`), then `validation:` rules (`required`, `unique`, `pattern`, `enum`, `link`, `range`).
Conformance C8 refuses a kind with no contract, a contract with no `binding-hint:`, and one that names `storage:` (a module says what it needs; the site
binds where it lives). Unknown facts are marked `review`, never invented. Beside each contract goes a **Sutra** (`sutras/<kind>.v1.sutra.yaml`), the
record page of the kind.

`data/needs.yaml` lists the kinds the module reads with a contract range (`needs: [{kind: book, contract: ">=1.0 <2", required: false}]`). The module never
says where a kind lives: the site's binding (Admin, Data bindings, `config/bindings.yaml`) does. **A module carries no connector, host, user, password or
token** (C9); only a pack's `connectors:` templates may name a plugin, and every host or secret in them is a `${...}` placeholder. The generator writes a
`delta` connector template into the pack that reads the lake switch (`${DRISHTI_LAKE_ENABLED:true}`).

### 5.2 Test data: JSONL, file naming, the generator

- **JSONL only**: one JSON object per line, UTF-8; no CSV, no Parquet, no JSON array. Timestamps carry an offset or `Z`.
- **Name and place**: `data/testdata/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, one small file per business date. The loader reads the business date from
  the `<YYYY-MM-DD>` in the name (or `--as-of`); a name with no date is refused by `lake build --date-from name` and has to be given `--as-of`.
- **Reference kinds** are dated snapshots (a full set of rows per refresh date; the generator writes the first and last day); **series kinds** are loaded per
  business day. Every row has `business_date` (partition column) and `source`; `loaded_at` is set by the loader. Column names are UPPER_SNAKE.
- **Seeded generator** `tools/gen_<id>_sample.py` writes the files (fixed seed, deterministic, no network, fewer than 10,000 rows per table). Customer data and
  real personal data are never committed. Public data is refreshed by one script per source (`tools/refresh_<source>.py`), never one combined script.

### 5.3 Load into Delta and read through the delta connector

```bash
python3 tools/drishti.py <id> verify                         # keys present and unique, business_date and source set, the contract's rules
python3 tools/drishti.py <id> build --lake <folder> --dry-run    # prints the lake build commands
python3 tools/drishti.py <id> build --lake <folder>          # one `lake build` per kind and date: Delta tables <domain>.<kind>, partitioned by business_date
```

`build` runs the framework's `drishti.py lake build --from <file> --lake <lake> --new-table --domain <domain> --kind <kind> --table <kind> --key <ID> --as-of <date>
--mode overwrite-dates` (`overwrite-dates` replaces only the dates in the input, so re-running a day is safe). `--lake` is a **folder** or the **name of a lake of
`config/lakes/`**; a bare name that no lake file of the install defines is resolved as a name and fails (section 15). The module's own `lakes/<name>.yaml`
declares the tables (`uri: ${lake.root}/<domain>/<kind>`, `format: delta`, `contract`, `id`, `promote`, `retention`). The pack's `delta` connector then reads them.
Iceberg is a parity alternative; nothing is Delta-only.

### 5.4 Masks, sensitivity, as-of, joins

- **Masks.** A personal field gets `R:redact` (or `last4`, `band`) in the field table; the contract carries `mask:` and `sensitivity: personal`. Every reader without the
  `raw` permission sees `•••`. `audit: every-view` on a contract audits each read (financial-crime modules). Row rules at the site limit which rows a reader sees
  (the module names the field, the site writes the rule).
- **As-of.** A query asks for a business date and gets the table as it stood then: the latest snapshot on or before that date for reference kinds. Rows valid over a
  period also carry `VALID_FROM` and `VALID_TO` (null is open).
- **Joins.** A column that points at another kind is a **link** (`links: {BOOK_ID: book}` in the spec; `link:` in the contract) holding that kind's id, never a copy
  of its attributes. Across modules the shared keys are country = ISO 3166-1 alpha-2 (`COUNTRY_ISO2`), admin-1 = ISO 3166-2 (`ADMIN1_ISO`), time zone = IANA name,
  currency = ISO 4217; `geography` owns the country, admin-1, city and time-zone kinds. To join to it, name it in `requires: {optional: {geography: ...}}` and list its
  kinds in `data/needs.yaml` with `required: false`.

---

## 6. BI

BI items live under `bi/` (the layout resource `tables` is `bi/tables/`):

| File | Holds | Key points |
|---|---|---|
| `bi/tables/<domain>/<name>.table.yaml` | a table the BI engine builds from a kind: `rachana: 3`, `table: bi.<name>`, `from: {kind: <kind>}`, `columns:` (path, type, format), `refresh`, `materialize` | **`from:` names a kind, never a connector** (C9 refuses `connector:` anywhere outside a pack's `connectors:`) |
| `bi/tables/<domain>/<name>.model.yaml` | a model: `tables:` (alias, table, role `fact`), `relationships:`, `measures:` (`expr`, `format`, `description`) | measures are `count(...)`, `sum(...)`, `avg(...)` of supplied figures; nothing is a model or forecast |
| `console/pivot-presets.yaml` | pivot presets: each a word, a source table, rows, columns, values | the word is a command word (unique, section 3.3) |
| `bi/reports/`, `boards/`, `notebooks/`, `themes/` | reports, boards, notebooks | optional |

File names inside one layer are unique; a site changes a shipped file through its override folder, not by editing the package.

---

## 7. UI

### 7.1 Three tiers, preferred first

1. **Sutras** (YAML pages in Rachana, `packs/<pack>/sutras/`): strips, tables, charts, linked entities, Explain. First choice; no code.
2. **Composed pages** (`console/templates/`, `console/pages/`): templates built only from Elements macros, when a Sutra cannot say it.
3. **A module's own Elements library** (`elements/<lib>/`): only when the general library lacks a visual.

No bespoke UI at any tier (C2), colours and spacing from theme tokens only (C3), every static file named `drishti_<name>` (C4), no inline script, `on*=`
attribute, `javascript:` URL or remote origin (C5). Vendored libraries are the console's alone.

### 7.2 Lens, Home, landing

- **Lens** (`lenses/<id>.yaml`): `edition`, `title`, `description`, `menus` (top, views, help, footer, `placeholder` shown in the command box), a `home:` block, `quality.stale-days`.
- **Home** (`homes/<home>.home.yaml` and `<home>.measures.yaml`): the page that opens first. The `.home.yaml` names the `layout` (areas and panels such as `health`,
  `exceptions`, `table-days`, `load-log`); the `.measures.yaml` names the KPIs, exceptions and the words the page links to. Home panels built from the platform's own
  measures (table freshness, loads, what needs you) work with no code; domain panels are added later.
- **Landing page.** `landing: "home:<home>"` in `module.yaml` names what opens first for `module <id>` and the module switcher (**planned (i9f)**: the framework reads
  the key from i9f; until then it is staged out, section 4.3). **No Home command word:** the Home opens by landing; a word declared in `functions:` must have a route (section 15, C11).

### 7.3 Console parts: `console/plugin.yaml` (format 2)

Everything the console shows is declared. Format 1 (`routers:`) is refused.

```yaml
format: 2
module: book-library
routes:           # every route: an id, a path inside the module, what draws it (sutra: or page:), the word that opens it
  - {id: libbk, path: "/book-library/book/{id}", sutra: book-library/book, function: LIBBK, title: Book}
menus:            # entries merged into the sitemap's menus
  - {menu: library, label: Book, route: libbk, params: {id: BK-00001}, icon: book, desc: "..."}
home:  {cards: [{title: Book, route: libbk, params: {id: BK-00001}, cmd: "LIBBK BK-00001"}]}
api:   {prefix: views, proxy: ["GET /book/{id}"]}     # only declared endpoints pass the console's API proxy
```

Further contribution points: `in-context:` (where a page opens from), `admin-pages:` (tabs after the kernel's in the Admin strip; id, label, route or href, icon, desc),
`slots`, aliases. Routes live under `/m/<id>/...` and are declared, never registered by code (C6). The browser calls `/m/<id>/api/<path>`; the console forwards a declared
`METHOD /path` to the server's `/api/v1/<prefix>/<path>` as the person.

### 7.4 Knowledge pages and glossary

`docs/knowledge/<id>.md` is the module's Knowledge page (a group in Help); `docs/knowledge/glossary.yaml` has `domains:` and `terms:` (`term`, `domain`, `meaning`,
optional `synonyms`, `command`). Both merge into `WHAT <term>`, its type-ahead and the Home facts' links.

### 7.5 Sutras and fragments

A Sutra is `rachana`, `sutra`, `version`, `libraries`, `doc` (summary, examples, `sample-row`, `see-also`), `match: {kind, priority}`, `title`, `strip`, `panels` (a `kv`
panel of columns and the `source-footer@1` fragment), `keys`. Fragments are reusable panels (`{use: source-footer@1}`). The generator writes one Sutra per kind with a
key-value panel; edit the Sutra by hand for charts, lists and links once the page works.

---

## 8. Commands

Every module **exposes and documents** its commands (owner, 2026-12-06): a module is not done without it.

| Surface | Declared in | Notes |
|---|---|---|
| **Command words** (mnemonics) | `functions: [{word: LIBBK}]` and a route with `function: LIBBK` in `console/plugin.yaml` | type the word, then `<GO>`; with an id it opens the record |
| **Pivot words** | `console/pivot-presets.yaml` | `LIBBRN BY BRANCH` |
| **CLI group** | `cli:` in `module.yaml`; the file `cli/<id>_cli.py` defines `register(groups, srv, ctx)` | `python tools/drishti.py <id> kinds\|lookup\|build\|verify\|tally` |
| **Functions** (Rachana, calc) | in `java/` or `python/` (there is no `calc/` folder) | a content module has none of its own; Rachana joins work on any kind |
| **API proxy** | `api:` in `console/plugin.yaml` | `GET /m/<id>/api/<kind>/{id}` goes to `/api/v1/<prefix>/<kind>/{id}` |
| **GenUI / MCP tools** | suggestions in `docs/genui-tools.yaml` (read only; the reader's own roles, row rules and masks apply); the tools are offered as plugins of the one MCP server (sajhamcpserver) | the generic Rachana tool pack already reads every kind |

**The COMMANDS requirement.** The module's README **and** GUIDE each carry a *Commands* section (words, pivot words, CLI examples, API, GenUI tools, each with an
example), and the manifest's `commands:` block lists the same (words, pivot-words, cli, api, genui). They are discoverable at runtime through help, `module <id> commands`
and the command catalogue (**planned (i9f)** for the runtime listing). The generator writes all three from one specification so they cannot drift.

---

## 9. Pure-Python modules

### 9.1 Today's worker pattern (`energy-analytics-py`)

The module is content plus a Python package, `python/energy_analytics/`, that the operator or a schedule starts: `python -m energy_analytics run|check|explain|kinds`.
It reads the lake tables of the module it requires (`energy-markets`), computes statistics (polars, numpy, pandas, scipy) and writes its own kinds as JSONL then
loads them into Delta with the Lake loader. Beside `module.yaml` it keeps `python/module-python.yaml` (package, entry points, requirement floors, limits, schedule)
in the shape the framework reads from i9f, because the manifest refuses unknown keys. Its libraries are checked, never installed:
`python -m energy_analytics check` prints what is missing and the pip command to run yourself. Tests are pytest under `python/tests`. Naming: id ends `-py`
(`_py` from i9f) and the catalogue row carries `language: python`.

### 9.2 The kernel's existing `python:` section and its limits

The kernel **already** has a `python:` section (`PythonPart`; `KERNEL_AND_MODULES.md` sections 3.3 and 4.6): the module's Python runs in a kernel-supervised worker pool
`m-<id>`.

```yaml
python:
  version: "3.10"                  # the least Python, in quotes
  path: [python]                   # package folders (default python)
  wheels: python/wheels            # vendored wheels (default python/wheels)
  requires: ["tabulate==0.9.0"]    # each needs a wheel in that folder
  engines: [helix_py.variants:VariantEngine]    # module:Class entry points (at least one)
  pool: {workers: {min: 0, max: 2}, mode: auto, timeout: 30s}
```

Limits: no network and no pip at install time; **only vendored pure-Python wheels** (`py3-none-any`); a native or compiled file (`.so .pyd .dll .dylib .exe ...`) in the
Python folders or a wheel is refused (V2, C9); an entry point needs its module and class. Libraries with native code (numpy, pandas, polars, scipy) therefore cannot be
vendored today, which is why `energy-analytics-py` runs as a worker beside the server.

### 9.3 What i9f adds (planned)

`host-requires:` in the `python:` section: libraries the **install's** Python must provide, checked at install, the command printed, never installed. After that
`energy-analytics-py` moves onto the `python:` section as an engine entry point. The Python SDK (API 1.0) gives module code a read-only view of the framework by
construction. None of this exists yet; write a pure-Python module the worker way today.

---

## 10. Documents every module needs

| Document | Holds | Checked |
|---|---|---|
| `README.md` | **front matter** (`module`, `title`, `domain`, `version`, `summary`), the copyright comment, what it is, what it contributes, commands, dependencies, data sources, install, status | C7 |
| `docs/GUIDE.md` | hands on: prepare, install, enable, load, use, screens, troubleshooting, **Commands** | C7 |
| `docs/DATA_GUIDE.md` | the Delta data it needs: per kind a field table (`Column | Type | Presence | Meaning`), keys, partitions, sources and licences, loading, sample data | read by the generator |
| `docs/TUTORIAL.md` | steps, each with UI, CLI and the expected result | C7 |
| **COMMANDS** | a *Commands* section in README and GUIDE (section 8) | review |
| `docs/help.yaml` | the Help section: pages (`file:` names, relative to `docs/`) | C7 |
| `docs/knowledge/`, `glossary.yaml` | the Knowledge page and the terms | |

Rules: **customers read docs**: only the current design, no bugs and no version history in them; **status words are honest** ("built", "planned", "not yet run on a
server"); **one home per fact**; every command shown was run or says it was not. C7 also checks that every Markdown link in `docs/` resolves **inside the package** (a link to a
file outside the module, such as `../../docs/DATA_CONVENTIONS.md`, fails; use plain words or a full URL).

---

## 11. Build, pack and check

### 11.1 Maven: `mvn verify`

The module's `pom.xml` has `drishti-module-parent` (at the version of `sdk.pin`) as parent and `<packaging>pom</packaging>`; a content module sets
`drishti.dmod.source` to its own folder. The parent binds three steps to the server jar's `module` tool, run with the Java that runs Maven:

| Phase | Runs | Does |
|---|---|---|
| `validate` | `module verify <folder> --manifest-only --id <artifactId> --version <version>` | the manifest parses, and the pom's id and version equal the manifest's |
| `package` | `module pack <folder> --out target/dmod` | writes `target/dmod/<id>-<version>.dmod` and its `.sha256`; the same bytes on every run |
| `verify` | `module verify target/dmod/<id>-<version>.dmod --conformance --project <folder>` | the package rules (V1 to V8) and the checks C1 to C15 |

Because the pinned SDK refuses `landing:` and `commands:` (section 4.3), the build runs on a **staged copy**. From the module's parent folder:

```bash
export JAVA_HOME=<JDK 21 folder>  MAVEN_OPTS="-Dmaven.repo.local=<your own Maven repository folder>"
rm -rf stage && mkdir stage && cp -r <module folder> stage/<id>
find stage -name __pycache__ -prune -exec rm -rf {} +
sed -i -e '/^landing:/d' -e '/^commands:/,$d' stage/<id>/module.yaml     # commands: must be the last block of the file
cd stage/<id>
mvn -B -s <Drishti home>/sdk/settings.xml verify -Ddrishti.home=<Drishti home>
# result: target/dmod/<id>-<version>.dmod, then one line per check: "C1 No kernel internals: passed" ... C15
```

Heavy builds in our lanes go through `~/.cache/drishti-lanes/heavy.sh` with one Maven thread (`-T 1`).

### 11.2 Without Maven: `module pack` and `module verify`

The same two commands as the build, from the command line (`drishti.py module ...` runs the server jar's tool; `java -jar` runs it directly):

```bash
java -jar <home>/lib/drishti-server-<version>-exec.jar module pack stage/<id> --out dist
java -jar <home>/lib/drishti-server-<version>-exec.jar module verify dist/<id>-<version>.dmod --conformance --project stage/<id>
java -jar <home>/lib/drishti-server-<version>-exec.jar module inspect dist/<id>-<version>.dmod      # what it is and holds; the hash list's verdict
python3 tools/drishti.py module check dist/<id>-<version>.dmod                                   # = verify --conformance
```

Set `DRISHTI_HOME` for `inspect` (it refuses to run without it). `pack` takes a folder, never a package; `verify` takes a package (a folder only with `--manifest-only`). Exit codes: 0 verified, 1 refused or a check failed, 2 usage.
`--json` prints the verdict. **`--with <file.dmod>`** (repeat it or comma-separate) names more packages to take the modules that this one **requires** from; packages beside the
checked one are always offered too. C11, C13 and C14 load the module into a runtime with its hard requirements installed (`optional:` ones are not), so a module that requires
`geography` is checked with `--with geography-0.1.0.dmod`.

### 11.3 The checks C1 to C15

| Check | What it looks for | Typical fix |
|---|---|---|
| **C1** No kernel internals | no class imports `com.ash.drishti..` outside the public kernel API | use the API; only a verified first-party module may declare `kernel-internals:` |
| **C2** No bespoke UI | templates use only the kernel's layouts and Elements macros; no hand-made `<table>`, `<canvas>`, drawn `<svg>`; JS imports only Elements entry points | use the Elements component or a Sutra panel |
| **C3** Theme tokens only | no hex, rgb or named colours, no `!important` over kernel classes | `var(--...)` tokens |
| **C4** `drishti_` prefix | every file under `console/static/` and `elements/` is named `drishti_<name>`; no vendored library | rename; the console already vendors the libraries |
| **C5** CSP-clean | no inline `<script>`, `on*=`, `javascript:`, `eval`, `new Function`, remote origins | move the script to a `drishti_*.js` file |
| **C6** Routes namespaced | `plugin.yaml` is format 2; each route has its own id and a path inside the module; pages exist in `console/pages/`; no code registers routes | declare routes in the file |
| **C7** Help, guide, tutorial present | README with front matter, `docs.help` file, non-empty `docs.guides` and `docs.tutorials` naming files in the package, every Markdown link in `docs/` resolves inside the package | add the file; remove or rewrite the outside link |
| **C8** Data contracts present | each kind of `provides.kinds` has `packs/<pack>/contracts/<kind>.contract.yaml` with `contract-format: 1` (or the pack's own contract of that kind and version), a `binding-hint`, no `storage:`; each need names a contract range | write the contract |
| **C9** No secrets, no connectors, pure Python | no private key, `AKIA...`, `jdbc:`, and no `plugin`, `connector`, `connectors`, `bootstrap-servers`, `password`, `secret`, `token` or `api-key` key outside a pack's `connectors:` templates (whose hosts and secrets are `${...}` placeholders); Python entry points exist, requirements are vendored pure wheels | name a kind (`from: {kind: ...}`), never a connector |
| **C10** Licence headers | the publisher's copyright comment on every source file | add the header (yaml and py: `#` lines; xml and md: a comment) |
| **C11** Functions answer | every `functions:` word has a route with `function: <WORD>` in `plugin.yaml` and the route answers 200 in a runtime | add the route, or drop the word |
| **C12** Two people at once | no data crosses between two people with different row rules in concurrent requests | keep nothing per person in the module |
| **C13** Off means gone | switched off, every route of the module answers 404 and the module is no longer loaded | declare everything; no code-side registration |
| **C14** Absent everywhere | after unloading nothing the module contributed is left and the class loader is collectable | stop threads and caches in `stop` |
| **C15** No thread of its own | no `Thread`, executor or timer made by the module (Java code only) | take named executors from the kernel's `ModuleExecutors` |

C1, C2 to C5, C12 and C15 look at code and console parts; a content module passes them with nothing to look at. A module with a hard `requires:` that is checked
without the required package beside it fails C11, C13 and C14 with "the module did not load".

---

## 12. Deploy into an install

> **Verified against the deployment guides; to be walked on a server in i9f.** The text of this chapter is checked against `DEPLOYMENT_AND_QA_GUIDE.md`, `ADMIN_GUIDE.md`
> section 22, `OPERATIONS_GUIDE.md`, `CLI_REFERENCE.md` (`module` commands) and the Banking application's `INSTALL.md` and `UPGRADE_FROM_SINGLE_INSTALL.md`. **No server was started
> for this guide**, so none of these steps was executed for the example.

### 12.1 Where the `.dmod` goes (the plug-in slot)

A module is a file and a restart. Today there is one place: the install's **modules folder**, `drishti.modules.home` of the settings file (environment
`DRISHTI_MODULES_HOME`, default `<Drishti home>/modules`), holding one `<id>-<version>.dmod` per module. At start the server verifies each file (hash list, API ranges,
licence, the fourteen-plus checks), unpacks it once under `<data folder>/cache/modules/<id>/<version>-<hash>/` and loads it in its own class loader. A file that fails is
refused in words (Health and Admin, Modules) and the rest start. **Two versions of one module id are refused.**

An application keeps its own pieces beside the framework's: Banking installs its two `.dmod` files into `<framework>/modules` and its engine jars into `lib/engines`
(`INSTALL.md`: `check`, `build`, `pack`, `install`); a `first-party.yaml` beside the packages lists the ids and hashes the framework trusts as its own. Strictly app-owned
folders (list-valued `drishti.modules.home`, so an app never writes into the framework install) are **planned (i9f)**; until then the folder is shared.

```bash
cp target/dmod/book-library-0.1.0.dmod <Drishti home>/modules/        # or: java -jar <home>/lib/drishti-server-<v>-exec.jar module install target/dmod --into <Drishti home>/modules
python3 tools/drishti.py module list                                   # the .dmod files of the modules folder, from files; no server needed
```

`module install DMODS --into MODULES [--only ID,ID]` copies each package through a `.part` file and one replace, removes an older version of the same module and rewrites
`first-party.yaml` of that folder (a third-party file does not belong in that list's hash set: see 12.3).

### 12.2 Enable it in the app's own `.ini`

The settings file (one per machine or environment: absolute paths, forward slashes, no quotes, no trailing comment after a value) names the folders and the product. For an application
named `<app>`:

```ini
# <settings folder>/<app>.ini
[roots]
drishti.home=<install folder>
drishti.data.dir=<install folder>/data
drishti.modules.home=<install folder>/modules

drishti.distribution=<your distribution>            # which modules, brand, lenses and Home are offered (config/distributions/drishti.<name>.yaml)
drishti.modules.book-library.enabled=true            # on by default when the package is there; false switches it off for this run
```

- A module is on when its package is in the folder, it is licensed (none: the development licence, every module), it is enabled (`drishti.modules.<id>.enabled` or
  `DRISHTI_MODULES_<ID>_ENABLED` at launch wins over the default in `config/modules/<id>.yaml` and the Admin switch), and every module it requires is on.
- **A distribution names modules, it never contains them.** To have the module offered in a product, add `- {id: book-library, required: false}` to the `modules:` list
  of the distribution file; `required: true` makes Health degraded when it is refused. A distribution cannot widen the licence.
- Lake roots go in the same file (`[lake.library]`, `root = ${site.dir}/lakes/library`); the module never names a folder.

### 12.3 First-party versus third-party

`origin: first-party` in the manifest is a **claim**. The kernel trusts it only when the install's `first-party.yaml` lists the id with the SHA-256 of the package's
`META-INF/DMOD.MF`. Anything else loads as **third-party**: fine for a content module (it uses no kernel internals); a module that needs a `kernel-internals:` allowance
is refused with the reason. Publisher signing is not built. So for a module of your own: set `origin: third-party` (or leave it out), keep your own publisher id, and do **not**
add it to `first-party.yaml`. Health and `module list --loaded` show the origin.

### 12.4 Restart

Installing, upgrading and removing take effect **at the next start** (`GET /api/v1/admin/modules` says `restartNeeded: true` until then). In a cluster the same file goes into
every node's modules folder, one node restarted after the other. **Dynamic add and remove, per-user activation and the module switcher are planned (i9f).**

### 12.5 Load its data

Bind and load as in section 5.3 (the module's `build` command), then bind the kinds to the lake tables (Admin, Data bindings) if your site does not use the module's
delta connector as shipped. On a running install the load is also Admin, Data loads. A kind that is not bound shows which data was not found; the module still starts.

### 12.6 Verify in the console

1. **Admin, Modules** lists `book-library 0.1.0`, origin, on, loaded (or the refusal and its reason); `python3 tools/drishti.py module list --loaded` says the same.
2. The module's **lens** is offered, and its **landing** Home opens (today through the lens's Home; `module <id>` and the switcher come with i9f).
3. Type a **word**: `LIBBK BK-00001` then `<GO>` opens the record page; `LIBBRN` opens the pivot preset.
4. **Help** has the module's section (guide, tutorial, data guide) and the Knowledge group; `WHAT late fee` finds the glossary term.
5. `python3 tools/drishti.py doctor --acceptance` asks the acceptance checks the loaded modules declare (`tests/<id>.acceptance.yaml`).

### 12.7 Upgrade and remove

- **Upgrade:** put the new `<id>-<newversion>.dmod` in place of the old one (one package per id), restart. A module's own state files are upgraded by its migration; state written
  by the newer version must be readable by the older, for rollback.
- **Rollback:** put the previous file back and restart.
- **Remove:** delete the file and restart: its routes answer 404 (DRS-1025 when merely switched off), and its words, menus, Help, assets and packs are gone. Its **data stays in the lake**
  (nothing deletes tables). Stale leftover folders in `<data folder>/cache/modules/` are listed in Admin as safe to delete.

---

## 13. Test

| Level | What | How |
|---|---|---|
| **Data** | keys present and unique, enums, ranges, links, rules | `drishti.py <id> verify`; the generator checks its own sample against the contracts |
| **Python package** | the worker's numbers by hand, the envelope, one end-to-end run | `python -m pytest` in the module's `python/` folder (pytest.ini: `testpaths = tests`); stdlib plus the libraries the module names |
| **Package and conformance** | manifest, hash list, V1 to V8, C1 to C15 | `mvn verify` (section 11) |
| **Acceptance yaml** | the module is loaded; a word opens; a figure equals a golden figure | `tests/<id>.acceptance.yaml`, asked by `drishti.py doctor --acceptance` on a running install |
| **Dev loop** | the kernel with this module only, on a free port, a data folder of its own | `python3 tools/drishti.py module run dist/<id>-<version>.dmod --port 18600 --dir <folder>` (`--dry-run` prints the command) |

The acceptance file (what this repository's modules ship, which proves only that the module loaded):

```yaml
acceptance:
  checks:
    - {name: book-library is loaded, get: /api/v1/modules/book-library, via: server}
```

A fuller check names a word and a figure: `open: ["/go?q=LIBBK%20BK-00001"]`, `get: <endpoint>`, `expect: [{label: ..., field: ..., equals: ...}]` (the format Banking's acceptance file uses).

**What full testing means** for a module: unit (data and package), conformance C1 to C15, the module installed on an **empty** Shell (and on each distribution that names it), the acceptance file,
a load of every kind into Delta and a read through the connector, the page walk (landing, every word, menus, Help, glossary), the module switched **off** (everything gone: 404) and **removed**
(nothing left), two people with different row rules, and browser tests of its pages. Our modules have, so far, the data checks, the generator checks and C1 to C15; **nothing is yet tested against a
running server** (their READMEs say so).

---

## 14. Release

1. **Version.** Semantic: a kind removed or renamed is a major change. Change it in the one source, `module.yaml` (`version:`), and in the same commit the `pom.xml` `<version>`,
   the README front matter `version:` and the generator's specification; `--manifest-only --version` compares the manifest with the pom and refuses a mismatch.
2. **Build and check:** section 11 on the staged copy; all fifteen checks pass.
3. **Catalogue row** (`catalogue.yaml`): `{id, family, state, version, use: shell|add-on, data: public|customer|synthetic|derived, requires: [...], optional: [...], language: python (only for pure-Python), about}`;
   `state` goes from `planned` through `documents` and `code-written` to `built` (and later released); while the file is hand-kept you edit the row, later it is generated from the released `module.yaml`.
4. **Tag** `<id>/<version>`; the release asset is `<id>-<version>.dmod` with its SHA-256 (the `.sha256` `module pack` wrote). Applications and the Shell pin a **catalogue release** (the set of
   module versions proven together on one framework version, owner-gated) or exact versions in a lock file.
5. **Changelog.** This repository has no `CHANGELOG` file yet: write the change in the commit message and in the tag, and keep the module's README *Status* table current. (Documents
   themselves carry no version history.)
6. **Commit** as the repository owner's identity, with no AI attribution lines; never force-push; no tag or push to `main` without the owner's OK.

---

## 15. Troubleshooting

Messages in `code` are real. Where the text was produced by the SDK's verifier for this guide it says so; the rest are read from the framework's code (`ModuleConformance`, `DmodManifest`)
and from the commits of this repository.

| You see | Cause | Fix |
|---|---|---|
| `refused: ...module.yaml: unknown field `landing`` (also `commands`, `calc`, `genui`, or any key not in section 4.3) (*produced by the verifier for this guide*) | the pinned manifest parser knows no such key | stage a copy without `landing:` and `commands:` (section 11.1); never use `calc:`/`genui:` as top-level keys |
| `` `id` must be lower-case letters, digits and dashes (found book_library) `` (*produced*) | underscore ids are not accepted until i9f | `book-library` today |
| `<file> links to <target>, which is not in the package` (C7) | a Markdown link in `docs/` leads outside the module (a repository-level doc, `../README.md`) | link inside `docs/`, or write the name in words, or use a URL with `://` |
| `<file> has "connector:" outside its connectors: section: a module carries no connector...` (C9) | a BI table (or any yaml) has a key named `connector`, `plugin`, `password`, `token`, ... | `from: {kind: <kind>}`; only a pack's `connectors:` templates may name a plugin |
| `function LIBHM has no route: give one route in plugin.yaml `function: LIBHM`` (C11) | a word in `functions:` (often a Home word) has no route | the Home opens by landing: drop the word, or add the route |
| the Delta load refuses a file, or loads it under today's date | the file name has no `<YYYY-MM-DD>` (`loan.jsonl.gz`, or the date first with no kind) | name files `<kind>.<YYYY-MM-DD>.jsonl.gz`, or pass `--as-of` |
| `lake build ...: no lake named geo in <config/lakes>` | `--lake geo` is resolved as a **lake name of the install's `config/lakes/`**, not as a folder `./geo` | pass a folder (`--lake <folder>`), or declare the lake in the install's lake files |
| Maven: `Non-resolvable parent POM ... drishti-module-parent:2.9.11.i9e` | `-s <home>/sdk/settings.xml` missing, `sdk.pin` and the pom's parent version differ, the SDK of another revision, or Maven offline without that repository | pass `-s`, use the pin's version, run `drishti.py build sdk` for that revision |
| Maven: `The string "--" is not permitted within comments` (a parse error of the pom) | a `--` inside an XML comment of the pom (in a command-line example, for instance) | write the option without the double hyphen in comments (the generator was fixed for this) |
| a check passes or fails on a module you have since changed | a **stale `.dmod`** sits in `target/dmod` beside the one verified: packages beside it are offered as the source of required modules, first match in range wins | `mvn clean` (or delete the folder) before verifying; name the right packages with `--with` |
| C11, C13, C14 "the module did not load" | a hard `requires:` module is not beside the package | `--with <required>.dmod`, or put it in the same folder |
| the module is refused at the API-range check (V3) | `kernel:` or another range of the manifest excludes this install | widen the range to what you tested |
| C10 `has no licence header` on a file you generated | a hand-made file lacks the `# Project Drishti ...` comment | add the header |
| nothing shows after copying the file | the server was not restarted, or the file is refused (Admin, Modules), or `drishti.modules.<id>.enabled=false`, or the distribution does not name the module | restart; read the refusal; check the switch and the distribution |

---

## 16. Worked example: `book-library`

A neutral teaching module: **books** and **loans** of a small lending library. Two kinds, one join (`loan.BOOK_ID` to `book`), one masked field (the borrower), two pivot
presets, a lens and a Home. It uses this repository's generator (section 4.1), so you write two small files and the generator writes the rest. It is stored in
[`examples/book-library/`](../examples/book-library/) (copy it, rename it, change it); every file of it is listed in full in
[EXAMPLE_BOOK_LIBRARY_FILES.md](EXAMPLE_BOOK_LIBRARY_FILES.md). The files below are the ones you write or must understand.

### 16.1 Make the folders

```bash
mkdir -p examples/book-library/tools        # in your own repository: modules/<id>/tools
```

Only `tools/` is needed: `tools/` is a *build* name, never packed. The generator creates every other folder.

### 16.2 The sample-data generator (you write it)

Seeded, standard library plus the repository's `Gen` helper (writes `<out>/library/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, one file per business date). `tools/gen_book_library_sample.py`:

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

### 16.3 The specification (you write it)

`tools/build_content.py` holds the kinds as **field tables** (`NAME type R|O[:mask] meaning`, one line per column) and the words, presets, models and glossary. The last two
functions only correct the install text of the generated documents to today's procedure (section 12) and drop the folders the layout does not have; a new module can skip them.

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

**About the three lines under `__main__`.** The repository's generator (`tools/modgen_fin.py`, since commit `00e948a`) takes a module's functions from a Java `FunctionProvider` under `java/<id>/`, scaffolds that
project and refuses a module with none. `book-library` is a content module with no function, so it gives the generator one placeholder row and switches the scaffold off, and `drop_calc_and_genui()` removes every trace
of the placeholder again. A module of yours **with** functions needs none of this: write the provider in `java/<id>/` and the generator documents it (see `modules/insurance`). The generator is still changing
(the `calc/` and `genui/` folders it writes are being removed); the example's output was checked against the generator as it stood at commit `f9b8aef` and against the one used for the run in 16.6, with identical results.

### 16.4 Run it

```bash
python3 examples/book-library/tools/build_content.py
# book-library: content written, sample checked (159 rows)
```

It first checks that the words and id prefixes clash with no other module of the repository, writes the sample (when `data/testdata/library` is absent; `--regen` rewrites it),
then the documents, then every generated file, then checks the sample against its own contracts (required, enums, ranges, links, the order rule). Run it again after any change to
either file: it rewrites generated files and nothing else. The result:

```
book-library/
  README.md
  bi/
    tables/
      library/
        holdings.model.yaml
        lending.model.yaml
        library_book.table.yaml
        library_loan.table.yaml
  cli/
    book_library_cli.py
  console/
    pivot-presets.yaml
    plugin.yaml
  data/
    needs.yaml
    testdata/
      library/
        book/
        loan/
  docs/
    DATA_GUIDE.md
    GUIDE.md
    TUTORIAL.md
    genui-tools.yaml
    help.yaml
    knowledge/
      book-library.md
      glossary.yaml
  homes/
    library.home.yaml
    library.measures.yaml
  lakes/
    library.yaml
  lenses/
    book-library.yaml
  module.yaml
  packs/
    book-library/
      config/
        about.yaml
      contracts/
        book.contract.yaml
        loan.contract.yaml
      pack.yaml
      sutras/
        book.v1.sutra.yaml
        loan.v1.sutra.yaml
  pom.xml
  tests/
    book-library.acceptance.yaml
  tools/
    build_content.py
    gen_book_library_sample.py
```

(the seven loan files and two book files under `data/testdata/library/` are left out of the listing)

### 16.5 What was generated, file by file

**`module.yaml`**: the manifest (section 4.3). The `landing:` line and the `commands:` block are what the pinned SDK refuses; they are staged out for the build.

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

**`pom.xml`**: parent `drishti-module-parent` at the `sdk.pin` version; the module's own folder is the `.dmod` content; the packer is called without a jar (no `java/` part).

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

**`packs/book-library/contracts/loan.contract.yaml`**: the contract (section 5.1). Note `mask: redact` and `sensitivity: personal` on `BORROWER_NAME`, the `link` to `book`, the
`validation` rules, the `binding-hint`.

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

**`packs/book-library/pack.yaml`**: kinds, mnemonics (`LIBBK`, `LIBLN`), the id-pattern graph (so `BK-00001` is recognised as a book anywhere), the `delta` connector template, lake tables, form
fields for each kind.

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

**`console/plugin.yaml`**: routes, menus, Home cards and the API proxy (section 7.3). Every word of `functions:` has its route here (C11).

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

**`lenses/book-library.yaml`** and **`homes/library.home.yaml`**: the lens (menus, command-box placeholder) and the Home page layout.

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

**`bi/tables/library/library_loan.table.yaml`** and **`lending.model.yaml`**: the BI table reads the kind (`from: {kind: loan}`), the model sums its figures as supplied.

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

**`data/needs.yaml`**, **`lakes/library.yaml`**, **`console/pivot-presets.yaml`**, **`docs/knowledge/glossary.yaml`**, **`docs/help.yaml`**, **`tests/book-library.acceptance.yaml`**
and **`docs/genui-tools.yaml`**:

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

The remaining files (the two Sutras, `about.yaml`, the measures file, the other contract, table and model, the CLI group, the four documents and the knowledge page) are listed in full in
[EXAMPLE_BOOK_LIBRARY_FILES.md](EXAMPLE_BOOK_LIBRARY_FILES.md); the data files are `data/testdata/library/{book,loan}/<kind>.<date>.jsonl.gz`.

### 16.6 Pack and check

**Run on 2026-12-06 12:46, once, through the machine's heavy-job gate with one Maven thread** (the job waited for a running rehearsal, then ran in 3 seconds). JDK 21, the SDK folder
and exec jar of revision `2.9.11.i9e`, a private Maven repository folder, offline. The staged copy of the example (section 11.1) was built with `mvn -o -B -T 1 -s <sdk>/settings.xml verify -Ddrishti.home=<sdk>`:

```
[INFO] --- exec:3.6.3:exec (drishti-validate) @ book-library ---
manifest ok: book-library 0.1.0
[INFO] --- exec:3.6.3:exec (drishti-assemble) @ book-library ---
packed .../stage/book-library/target/dmod/book-library-0.1.0.dmod (37841 bytes; the hash of every file in META-INF/DMOD.MF)
[INFO] --- exec:3.6.3:exec (drishti-conformance) @ book-library ---
verified book-library 0.1.0 (the package rules and API ranges)
  origin: third-party (declared third-party)
C1 No kernel internals: passed
C2 No bespoke UI: passed
C3 Theme tokens only: passed
C4 drishti_ asset prefix: passed
C5 CSP-clean: passed
C6 Routes namespaced: passed
C7 Help, guide, tutorial present: passed
C8 Data contracts present: passed
C9 No secrets, no connectors, pure Python: passed
C10 Licence headers: passed
C11 Functions answer: passed
C12 Two people at once: passed
C13 Off means gone: passed
C14 Absent everywhere: passed
C15 No thread of its own: passed
all 15 conformance checks passed
[INFO] BUILD SUCCESS
```

`module inspect` of the package (run with `DRISHTI_HOME` set; the tool refuses to run without it) says: 37 files, `origin: third-party (declared third-party)`, `every file matches META-INF/DMOD.MF`.
The package holds `module.yaml`, `README.md` and the content folders; **`pom.xml` and `tools/` are not in it** (build names). Run **before** staging, the unstaged example is refused with
`unknown field `landing``, and after removing that line with `unknown field `commands`` (chapter 4).

**Not run:** the Delta load (`book-library build`) and `verify` through `drishti.py` (they need an install with the module's CLI group loaded; the generator checked the sample against its
contracts), any server, console, page or word, and `module run`.


### 16.7 Deploy the example (not run)

*Verified against the deployment guides; to be walked on a server in i9f.*

```bash
cp target/dmod/book-library-0.1.0.dmod <Drishti home>/modules/       # the .dmod beside the other modules
# in <app>.ini:  drishti.modules.book-library.enabled=true  (and name the module in your distribution's modules: list)
python3 tools/drishti.py start server                                # restart; Admin, Modules lists book-library 0.1.0
python3 tools/drishti.py book-library verify                         # the test data against the contracts (needs no server)
python3 tools/drishti.py book-library build --lake <lake folder>     # Delta tables library.book and library.loan
```

Then type `LIBLN LN-000001` then `<GO>` in the console, open `LIBBRN`, and read Help, Book library. The borrower name shows as `•••`.

---

## 17. Gaps found in the framework documents

Found while reading the framework's documents against its code for this guide (each is for the framework lanes to settle; none is fixed here):

1. **C14 versus C15.** `KERNEL_AND_MODULES.md` (8.1, 8.6, 8.7, 8.8), `DEVELOPER_GUIDE.md` (1.6) and `CLI_REFERENCE.md` (`module verify`) say "C1 to C14" or "fourteen checks"; the code
   (`ModuleConformance`, the tool's own usage text) has C15 (no thread of its own). The generated `pom.xml` comments of every module here say C1-C14 too.
2. **Manifest keys.** The documented key table (`KERNEL_AND_MODULES.md` 3.3) and the parser know no `landing:`, `commands:`, `calc:` or `genui:`, though the owner requires a landing page and a documented
   command list in every module. Until i9f every build stages a manifest copy, and **no tool does the staging**: each lane did it by hand (section 11.1 is the first written recipe).
3. **Module layout.** The tree in `KERNEL_AND_MODULES.md` 3.2 omits names the kernel's `module-layout.yaml` holds (`homes/`, `cli/`, `reports/`, `lib/`, `guides/`, `dataload.yaml`) and shows `functions.yaml`
   and `lenses/lenses.yaml` forms that the modules here do not use. The layout is being aligned with a module folder standard (in design); this guide follows `module-layout.yaml` today.
4. **Schemas.** Section 8.1 lists `module.schema.json`, `needs.schema.json`, `plugin.schema.json` and `distribution.schema.json`; the SDK folder ships only `contract.schema.json` (the text
   itself says the others are not written yet). A module author has no schema for `module.yaml` or `plugin.yaml`.
5. **Getting the SDK.** `build sdk` needs a framework checkout or release; the guides do not say how a third party who has only a release bundle gets `<home>/sdk/` and the exec jar, or which Maven
   plugin versions to mirror into a private repository.
6. **The app `.ini`.** The framework guides document `drishti.distribution` and `drishti.modules.<id>.enabled` (ADMIN, OPERATIONS) and the settings file's `[roots]` keys (DEPLOYMENT_AND_QA, IDE), but no
   document shows an application's own settings file with an extra modules folder; the Banking `INSTALL.md` installs into the framework's `modules/` and names only `plugins.dirs`. App-owned module folders are an i9f item.
7. **Third-party install and trust.** Nothing documents the steps for a third-party module (not in `first-party.yaml`) beyond the design text: what `module install` does to the first-party list, and what Health
   shows. Section 12.3 is the reading of the design and the code, not a walked procedure.
8. **Install text of the module documents.** The generated GUIDE and TUTORIAL of the modules in this repository say "Admin, Modules, Available, Install" and `drishti.py module install --file ...`, which are the
   planned Shell model and are not in `CLI_REFERENCE.md`; it documents `module pack|verify|check|inspect|visual|list|run|install DMODS --into` and says nothing deploys to a running server. The example corrects its own text;
   the other modules have not been.
9. **Runtime command listing.** `module <id> commands` and the command catalogue entry for a module's words, CLI group and tools are promised in the owner's rule and not in the framework's documents.
10. **Python modules.** `PythonPart` and `KERNEL_AND_MODULES.md` 4.6 document the vendored-wheel limit, but no document tells a numpy or polars module what to do today; `energy-analytics-py` invented
    the `python/module-python.yaml` sidecar for that (`host-requires:` is an i9f item).
11. **Modules repository.** `tools/modules.py new|build|check|affected|catalogue|release` and a `CHANGELOG` are in the plan and not built; the repository guards (a module's `requires` against the kinds its Sutras use,
    no cycle, a changed hash needs a new version) do not exist yet.
