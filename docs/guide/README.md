---
title: Module Developer's Guide
audience: module developers
summary: "Entry page and contents of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

# Module Developer's Guide

Build, test, package and deploy Drishti modules. Read the chapters in order, or follow a reading path in chapter 00.

## Contents

- [00 Start here](00-start-here.md)
  - Purpose of this guide
  - Who it is for
  - Reading paths
  - Conventions: UI, CLI and YAML blocks
  - Placeholders
- [01 Concepts and the module contract](01-concepts.md)
  - Kernel and modules
  - module.yaml
  - The .dmod package and DMOD.MF
  - Manifest
  - Packs and pack resolution
  - Kinds and mnemonics
  - Data contracts
  - Functions and commands (functions.yaml)
  - Lenses and Homes
  - Switches: module, mnemonic, engine
  - One Home-id rule for every module id
  - Entry points are declared in module.yaml
  - What a module may and may not touch (C-rules)
  - Java, Python or data-only
- [02 Set up and your first module in 15 minutes](02-first-module.md)
  - Prerequisites: JDK 25, Python, no virtual environment created for you, no automatic installs
  - Clone layout
  - Create a module with modgen new
  - Build a pack
  - Install the module
  - See the module in the console
- [03 Module layout and naming](03-layout-naming.md)
  - The module folder tree
  - Ids, names and versions
  - Documentation every module needs
  - The layout guard
  - Java or pure Python
- [04 Python modules: engines](04-python-engines.md)
  - Run model: the worker process
  - The Python package
  - Writing an engine
  - Declaring engines and kinds in module.yaml (no JAR)
  - Descriptor, settings and digest
  - worker-inputs: files or mapped
  - Drishti Math and frames
  - Errors
- [05 Python modules: stores, connectors, feeds and loaders](05-python-stores-feeds.md)
  - Stores of a module
  - Pack connectors: templates with ${...} placeholders
  - Feeds and refresh scripts
  - Loader archive formats and expansion limits
  - Worked case: news and world modules (if merged)
- [06 Commands, functions, Playground and pages](06-commands-functions-pages.md)
  - functions.yaml
  - Command words
  - Python functions in a pack
  - PLAY <measure>: the module Playground
  - Console pages and Elements
  - Elements parts that define their elements when loaded alone
  - Events server for Elements apps
  - apps: and browser.python (if merged)
  - Entry points and their disabled states
- [07 Java modules and engines](07-java-modules.md)
  - The Java model
  - Descriptor
  - Engine class
  - Session
  - Registration
  - Maven project and parent pom
  - Connector plugins with the plugin kit
  - Node limits an engine must obey
  - Rules of a good engine
- [08 Data and the lake](08-data-and-lake.md)
  - JSONL standard
  - Samples and cut_samples
  - Delta, Iceberg and stores (links)
  - Table naming, keys and business date
  - Contracts per mnemonic
  - Lake independent of packs
  - Joins across modules
  - Public versus internal-only data
  - Loading demo data: lake demo --add-testdata MODULE
- [09 BI, lenses and Homes](09-bi-lenses-homes.md)
  - BI definitions
  - Lenses
  - Module Homes and who is offered them
  - Help: help.yaml, contextual help and roles
  - Mock-ups first
- [10 Settings](10-settings.md)
  - Where settings live: layered ini, site files, engine files
  - Module switches
  - Reading settings in Python and Java
  - How the settings reference is generated (R3)
- [11 health() and doctor](11-health-and-doctor.md)
  - health() contract per engine, pack, connector and store
  - The Health page
  - doctor
  - doctor --acceptance rules (R6)
  - Acceptance proofs per kind declared in module.yaml
  - Node readiness gate: doctor --wait
- [12 Security](12-security.md)
  - Roles and entitlement of commands
  - module add and remove with --entitle
  - Four eyes in production
  - Node limits
  - Secrets as placeholders only
  - C9
  - Session isolation
- [13 Testing](13-testing.md)
  - Unit tests without a server
  - Engine kit (TCK) and Python module kit
  - Coverage gate: every option and output has a case
  - Certificates and the engine API version
  - recertify
  - Conformance checks C1 to C18
  - doors_check: every entry point opened for admin, an ordinary role and a person without the module
  - Environment check before module tests: JDK 25, engines home, API home, built server jar
  - Browser tests of pages
- [14 Packaging, signing, vendoring, pins and release](14-packaging-release.md)
  - Pack and verify
  - Signatures
  - Vendored wheels and JavaScript (no CDN, no public registries)
  - sdk.pin and exact framework pins
  - Deploy: module add and distribution modules:
  - Upgrade a module to a new engine API
  - Guide copy and certificates at each module commit
- [15 Performance](15-performance.md)
  - Zero-copy views
  - Mapped inputs
  - Minimal heap and production heap
  - Hybrid memory: resident, mapped and cold
  - Arrow
  - When to use Java rather than Python
- [16 Browser kernels in Rust (WebAssembly)](16-browser-kernels.md)
  - Write a kernel
  - The ABI
  - Check a kernel
  - Packaging and page calls (only if built by the freeze)
- [17 IDE set-up](17-ide-setup.md)
  - IntelliJ: Java module and run configurations
  - PyCharm: interpreter set to DRISHTI_PYTHON, tests
  - VS Code
- [18 Tutorials](18-tutorials.md)
  - T1: data-only module
  - T2: Python engine module (kit cases and certificate)
  - T3: Python store and feed module (news and world, if merged)
  - T4: Java engine module
  - Front matter of every tutorial: track, minutes, level and needs:
- [19 Troubleshooting](19-troubleshooting.md)
  - Build
  - Pack
  - Install
  - Start
  - Kit
  - doctor
- [R1 module.yaml keys](R1-module-yaml-keys.md)
- [R2 Module folder standard](R2-folder-standard.md)
- [R3 Module settings](R3-module-settings.md)
- [R4 Module CLI commands](R4-module-cli-commands.md)
- [R5 Engine descriptor options](R5-engine-descriptor-options.md)
- [R6 Doctor acceptance rules](R6-doctor-acceptance-rules.md)
- [R7 Conformance checks C1 to C18](R7-conformance-checks.md)
- [R8 Versions and compatibility](R8-versions-and-compatibility.md)
- [R9 Example book_library files](R9-book-library-files.md)

Reference pages R1 to R9 are generated from the sources and are linked from the chapters that use them.
