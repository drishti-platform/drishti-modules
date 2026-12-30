---
title: Start here
audience: all module developers
summary: "Start here: chapter 00 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 00 Start here · ‹ previous · [contents](README.md) · [next ›](01-concepts.md)

# Start here

## Purpose of this guide

This guide takes you from an empty folder to a module that runs in a Drishti install: what a module is, how it is laid out, how to write its
data, code, pages and commands, and how to check, package, deploy and release it. It describes what the current release does.

The engine API, the contract between an engine and the server, is defined in the
[engine API specification](https://github.com/drishti-platform/drishti-api/blob/main/spec/1/SPEC.md). This guide teaches it and links to it; the
specification is the definition.

## Who it is for

Developers who build a module: analysts who describe data and pages, Python and Java developers who add computation, and teams that package and
release modules for an install. You do not need the server's source code. Running the server is covered by the server's own operations and
administration guides.

## Reading paths

Everyone reads [01 Concepts](01-concepts.md) and [02 First module](02-first-module.md) first.

| You build | Read after 01 and 02 |
|---|---|
| **A data-only module** (kinds, pages, BI, no code) | [03](03-layout-naming.md), [08](08-data-and-lake.md), [09](09-bi-lenses-homes.md), [06](06-commands-functions-pages.md), [10](10-settings.md), [13](13-testing.md), [14](14-packaging-release.md) |
| **A Python module** | [03](03-layout-naming.md), [04](04-python-engines.md), [05](05-python-stores-feeds.md), [06](06-commands-functions-pages.md), [08](08-data-and-lake.md), [11](11-health-and-doctor.md), [13](13-testing.md), [14](14-packaging-release.md), [15](15-performance.md) |
| **A Java module** | [03](03-layout-naming.md), [07](07-java-modules.md), [06](06-commands-functions-pages.md), [08](08-data-and-lake.md), [11](11-health-and-doctor.md), [12](12-security.md), [13](13-testing.md), [14](14-packaging-release.md), [15](15-performance.md) |

[17 IDE set-up](17-ide-setup.md) helps you work in IntelliJ, PyCharm or VS Code, [18 Tutorials](18-tutorials.md) builds each kind of module step by
step, and [19 Troubleshooting](19-troubleshooting.md) goes from a symptom to a fix.

## Conventions: UI, CLI and YAML blocks

A task is shown the ways it can be done:

- **UI**: the screen in the console and what you click or type there. `<GO>` means press Enter.
- **CLI**: a command line. Where a step has no screen, or no command, the text says so.
- **YAML**: the file that declares the thing. A module is mostly files, and every screen and command comes from them.

Commands use two folders, so each block says where it runs:

- `python tools/drishti.py ...` is the Drishti command line. Run it in your **Drishti install folder**.
- `python tools/<name>.py ...` with any other name is a tool of the modules repository. Run it in your **modules checkout**.

On Windows the same commands run with `py -3.13` in place of `python`, and backslashes in paths.

## Placeholders

| Written as | Means |
|---|---|
| `<drishti>` | the Drishti install folder (the one with `lib/` and `tools/`) |
| `<modules>` | your modules checkout |
| `<id>` | a module id, for example `book_library` |
| `<kind>` | a record kind, for example `loan` |
| `<lake folder>` | a folder of your choice that holds Delta tables |
| `${NAME}` | a placeholder **inside a settings or YAML file**, filled by Drishti from your settings or environment (see [10 Settings](10-settings.md)) |

Write paths in settings files as absolute paths with forward slashes.

---
Guide › 00 Start here · ‹ previous · [contents](README.md) · [next ›](01-concepts.md)
