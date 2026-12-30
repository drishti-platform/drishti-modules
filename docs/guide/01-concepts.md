---
title: Concepts and the module contract
audience: all module developers
summary: "Concepts and the module contract: chapter 01 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 01 Concepts and the module contract · [‹ previous](00-start-here.md) · [contents](README.md) · [next ›](02-first-module.md)

# Concepts and the module contract

## Kernel and modules

Drishti is a **kernel** plus **modules**. The kernel is the server and the console: it serves pages, search, pivot and BI, checks who may see
what, reads data through connectors and hosts engines. A **module** adds a domain to it: data kinds and their contracts, pages, command words,
menus, BI models, help and, where needed, code. You install a module as one file and remove it by taking the file away. The kernel does not
change for a module.

The dependency goes one way:

> A module can include and refer to core Drishti. The framework never depends on, reads or names a module.

So a module builds against the framework's published SDK and APIs, is installed into the install's own modules folder, and writes only under the
install's data folder. Paths in module files are anchored to named roots (`${module.dir}`, `${lake.root}`, `${site.dir}`), never to fixed or
relative folders.

A module is content, or content plus code. It aggregates and presents what a customer or a public source supplies. **Drishti is not a valuation or
forecasting engine**: a figure that needs a model is shown as supplied, and a page that has no data says which data and attributes it looked for.
Computation a module does own is done by an **engine**, hosted by the server.

## module.yaml

`module.yaml`, at the top of the module folder, is the manifest: identity, publisher, what the module provides and which parts it has. An unknown
top-level key refuses the whole module, so a typing error never passes silently. A short one:

```yaml
format: 1
id: book_library
version: "0.1.0"
title: Book library
about: "Books and loans of a small lending library"
domain: library
publisher: {id: example, name: Example Publisher}
licence: {feature: book_library}
kernel: ">=1.0 <2.0"                      # version ranges the module was built for
rachana: ">=1.0"
contracts: ">=1.0"
plugin-api: ">=2.0"
elements: ">=5.0 <6"
landing: "home:book_library"              # what opens first for this module
provides:
  kinds: {book_library: [book, loan]}
packs: {folder: packs, list: [book_library]}
data: {needs: data/needs.yaml}
console: {plugin: console/plugin.yaml, pivot-presets: console/pivot-presets.yaml}
functions:
  - {word: LIBBK}
  - {word: LIBLN}
lenses: lenses/book_library.yaml
home: {home: book_library, file: homes/book_library.home.yaml}
docs: {readme: README.md, help: docs/help.yaml, guides: [docs/GUIDE.md], tutorials: [docs/TUTORIAL.md]}
```

The complete file is in [`examples/book_library`](../../examples/book_library/module.yaml). Every key, whether it is required and what it means is
in [R1 module.yaml keys](R1-module-yaml-keys.md). Never set `taint`; the server sets it.

## The .dmod package and DMOD.MF

A module is delivered as `<id>-<version>.dmod`: a zip file with `module.yaml` first, the content folders and code, and `META-INF/DMOD.MF`, which
lists every entry with its SHA-256. An entry that is not listed, or has another hash, refuses the whole module. The server reads the package at start,
checks it and unpacks it under its data folder. The same source gives the same bytes on every build, and the SHA-256 of `DMOD.MF` is the identity two
cluster nodes compare. A package holds no native executable in `python/` or `console/`. Building, checking and signing are in
[14 Packaging and release](14-packaging-release.md).

## Manifest

The word *manifest* is used for two files, both checked at load:

| File | Says | Written by |
|---|---|---|
| `module.yaml` | what the module **is**: identity, kinds, parts, commands, engines, ranges | you |
| `META-INF/DMOD.MF` | what the package **holds**: every file and its hash | the packer |

The server refuses a module whose manifest does not parse, whose ranges exclude this install (for example `kernel: ">=1.2 <2.0"`), or whose hashes
do not match. A refused module is absent: it contributes nothing and the other modules start. The reason is shown on **Admin → Modules** and by
`python tools/drishti.py module list --loaded`.

## Packs and pack resolution

A **pack** is the folder that holds kinds, contracts, Sutra pages, samples and configuration (`packs/<pack>/pack.yaml`). A module brings the
packs its `packs.list` names. The server finds packs in three layers and the first one wins:

1. **the site**: the site's own packs folder. A site pack that takes the name of a shipped pack replaces it only when its `pack.yaml` says
   `replaces: <pack>`; otherwise the clash is reported and the shipped pack is read;
2. **the modules that are on**, each through its `packs.list`;
3. **the kernel's** own packs.

The same name twice in one layer is an error that names both places. A module that is off brings no pack.

## Kinds and mnemonics

A **kind** is a type of record (`book`, `loan`). A module declares the kinds it owns in `provides.kinds`; the lake table of a kind is
`<domain>.<kind>`. A **mnemonic**, or command word, is what a person types in the command line: `LIBLN LN-000001 <GO>` opens loan `LN-000001`,
and `LIBBRN <GO>` opens a pivot. Words are capital letters and digits, unique across every installed module and the kernel. Kernel words
(`PIVOT`, `BI`, `FUNC`, `FORM`, `HELP`, `WHAT`, `DATAMAP`, `EXPORT`, `HEALTH`, `LOADS`, `FEEDS`, `ALERTS`, `APPROVALS`, `MODULES`, `PLAY` and the
others) and kernel paths (`/t`, `/pivot`, `/bi`, `/admin`, `/help`, `/data`, `/m`, `/api` and the others) are reserved. A module that claims a
taken word or path is refused whole; nothing is settled by load order. Prefix your words with a short code of your module (`LIB...`).

## Data contracts

Every kind has one **contract**, `packs/<pack>/contracts/<kind>.contract.yaml`: its key, grain, fields, types, masks and validation rules. A module
never names where data lives: it names the kind, and the site binds the kind to a connector. A module carries no host, user, password or token.
See [08 Data and the lake](08-data-and-lake.md#contracts-per-mnemonic).

## Functions and commands (functions.yaml)

`functions.yaml` at the module's top is the one catalogue of what a person or a tool can ask of the module: command words, pivot words, the command
line group, API reads, calc functions, engines and GenUI tool suggestions. Code is the source of a function or engine row; the catalogue rows and the
README's command tables are generated from it and checked. See [06 Commands, functions, Playground and pages](06-commands-functions-pages.md).

## Lenses and Homes

A **lens** (`lenses/<id>.yaml`) is an edition of the console: its title, menus and command-box hint. A **Home** (`homes/<id>.home.yaml` with
`<id>.measures.yaml`) is the page that opens first for a module or a role. The module's `landing:` names what opens for it. See
[09 BI, lenses and Homes](09-bi-lenses-homes.md).

## Switches: module, mnemonic, engine

An administrator can switch things on and off at run time without editing a file:

| Switch | What it does | Where |
|---|---|---|
| **module** | the module with its lenses, commands and packs: off means its pages answer as absent | Admin → Modules |
| **command** (a mnemonic) | one command word | Admin → Functions |
| **pack** | one pack | Admin → Packs |
| **engine** | one hosted engine, on one node or all | Admin → Engines |

A launch setting such as `drishti.modules.<id>.enabled=false` beats the Admin switch. A person can also keep a module out of their own set
(`MODULE <id> OFF`); that changes only what is listed, never what they may open. The settings are in [10 Settings](10-settings.md#module-switches).

## One Home-id rule for every module id

A module id (`id:`, the folder name, the REST prefix `/m/<id>/`, the Maven artifactId) is lower case letters, digits and `_`, with at least one
letter, up to 64 characters. A Home or lens name follows one rule in the server and the console: it starts with a letter and uses lower case
letters, digits, `_` and `-`, 2 to 64 characters. A role's Home is named with hyphens (`risk-manager`); a module's own Home and lens are named
exactly like the module (`market_data`, `sa_cva_py`). So a module whose id has an underscore has a working Home, View as button, layout and lens.
Naming the rest of a module is in [03 Module layout and naming](03-layout-naming.md#ids-names-and-versions).

## Entry points are declared in module.yaml

A person reaches a module through its **doors**: its landing page, Home, View as button, lens, menu entries, Home cards, command words and
playgrounds. All of them come from declarations, not from code:

```yaml
## module.yaml: what the module is, and which files declare the rest
landing: "home:greet_py"
functions:
  - {word: GREECVAPLAY}
home: {home: greet_py, file: homes/greet_py.home.yaml}
lenses: lenses/greet_py.yaml
console: {plugin: console/plugin.yaml, pivot-presets: console/pivot-presets.yaml}
```

```yaml
## console/plugin.yaml: routes, menus, Home cards; a route opens a word, and a playground names its measure
format: 2
module: greet_py
routes:
  - {id: play, path: /play, page: greet_py_playground.html, function: GREECVAPLAY, title: SA-CVA Playground}
menus:
  - {menu: greet_py, label: SA-CVA Playground, route: play, icon: calculator}
```

The server builds every door from these declarations, so removing a module removes its doors. A `landing:` that names a Home, route or kind the
package does not hold is refused when the module is checked. A door that exists but is not open to a person says so in words: a refused command or
Home answers with the reason, and a live table the person may not read answers that it is not available to them. Every door of every installed module
is opened by `python tools/drishti.py doors`; see [13 Testing](13-testing.md).

## What a module may and may not touch (C-rules)

The conformance checks C1 to C18 hold every package to these rules ([R7](R7-conformance-checks.md) lists each check):

| A module may | A module may not |
|---|---|
| use the public kernel and engine APIs | import kernel internals |
| declare routes, menus and words | register routes from code, or take another module's or the kernel's word |
| draw with Sutras, composed pages and Elements | ship bespoke UI, hard-coded colours, inline script or remote resources |
| name kinds (`from: {kind: ...}`) | name a connector, or carry a host, password or key |
| use executors and state the kernel gives it | start its own threads, or leave anything behind after it is removed |
| keep nothing per person | let one person's data reach another |

## Java, Python or data-only

| Kind of module | Holds | Choose it when |
|---|---|---|
| **Data-only** | YAML, data and documents: pack, lake form, lens, Home, BI, console plugin, help, optional command-line group. No code on the server | the kernel's pages, pivot and BI are enough. Start here |
| **Python** | the above plus a package in `python/` with engine classes named in `engines.python`; the id ends in `_py`; no Java, no Maven | you compute something, and it is natural in Python. See [04](04-python-engines.md) |
| **Java** | the above plus a Maven project in `java/<id>/`: an entry class, engines, REST controllers, providers | you need the Java SPIs, your own API endpoints, or the last of the performance. See [07](07-java-modules.md) and [15](15-performance.md#when-to-use-java-rather-than-python) |

A module is Java or Python, never both. A module can also be a **shell** module (useful alone in an empty Drishti) or an **add-on** that needs
another's data. It declares that with `requires:`: a hard requirement refuses the module when the other is missing, an `optional:` one means "use
it when present".

---
Guide › 01 Concepts and the module contract · [‹ previous](00-start-here.md) · [contents](README.md) · [next ›](02-first-module.md)
