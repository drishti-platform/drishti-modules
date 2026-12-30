---
title: Troubleshooting
audience: module developers
summary: "Troubleshooting: chapter 19 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 19 Troubleshooting · [‹ previous](18-tutorials.md) · [contents](README.md) · [next ›](R1-module-yaml-keys.md)

# Troubleshooting

Start with two commands, then look up the message here.

```bash
python tools/drishti.py doctor                      # this machine
python tools/drishti.py --profile demo doctor --acceptance --wait 300   # a running installation
```

In the console: Admin → Modules says why a module was refused, Admin → Health and Admin → Engines say why a part is not up.

## Build

| You see | Cause | Fix |
|---|---|---|
| `Non-resolvable parent POM ... drishti-module-parent:<version>` | `-s <home>/sdk/settings.xml` missing, `sdk.pin` and the pom differ, or a different SDK | pass `-s`; use the pinned version; rebuild the SDK for that version |
| `The string "--" is not permitted within comments` | a `--` inside an XML comment of a pom | write the option without the double hyphen |
| wrong class file version | a JDK other than 25 | set `JAVA_HOME` to JDK 25 |
| Python tests fail to import `drishti_engine_python` | the worker SDK is not on the path | set `DRISHTI_ENGINES_HOME`, or keep the engines checkout beside the repository |
| `ModuleNotFoundError` for the module's package in a test | the test does not add `python/` to `sys.path` | add it as the sample tests do |
| server tests are skipped | `DRISHTI_HOME` or `DRISHTI_PYTHON` unset, or the server jar not built | set them and build the jar (`python tools/drishti.py build jar`) |
| the generated-file check fails | a generated file differs from what the generator writes | run the generator and keep what it writes |

## Pack

| You see | Cause | Fix |
|---|---|---|
| `module.yaml: unknown field ...` | a key the manifest does not have | remove or rename it ([R1](R1-module-yaml-keys.md)); commands are in `functions.yaml` |
| C7: a file links outside the package | a Markdown link in `docs/` leaves the module | link inside `docs/`, or use a full URL |
| C9: `"connector:" outside its connectors: section` | a YAML key named `connector`, `plugin`, `password`, `token` | name a kind (`from: {kind: ...}`) |
| C9 or V2: a native file or wheel | only pure Python travels in a module | name libraries in `python.host-requires` |
| C10: no licence header | a hand-made file lacks the copyright comment | add it |
| C11: a word has no route | a word in `functions:` without a `plugin.yaml` route | add the route or drop the word |
| C11, C13, C14: the module did not load | a required module is not beside the package | `--with <required>.dmod` or `--modules-path` |
| C17: no such Home | `landing:` names something the package does not ship | name a Home, route or kind of this module |
| `engines.python` refused | a row without descriptor or settings, a wrong `entry` | fix the file the message names |

## Install

| You see | Cause | Fix |
|---|---|---|
| nothing appears after copying the `.dmod` | no restart, a refusal, the module switch off, or the distribution does not name it | restart; read Admin → Modules |
| refused at the API-range check (V3) | `kernel:` or another range excludes this install | widen the range to what you tested, or install on a newer server |
| two modules named, engine blocked | both ship the same engine id | turn one off |
| `409 DRS-1033` from `module add` | the server is part of a cluster | copy the file to every node and restart them one at a time |
| the add waits | production four eyes | a second administrator approves it ([chapter 12](12-security.md)) |
| a stale package is used as a required module | old `.dmod` files in `target/dmod` | `mvn clean`, then name the right packages |

## Start

| You see | Cause | Fix |
|---|---|---|
| `doctor`: ready fails, waiting for connectors | connectors still starting | use `--wait`; check Admin → Health |
| a connector is `DOWN ... (reconnecting)` | the store is not reachable, or a `${...}` value is not set | set the environment value; check the store |
| data not found for a kind | the kind is not bound, or the lake has no file for the date | load the data ([chapter 8](08-data-and-lake.md)); Admin → Data bindings |
| engine refused with a library named | the node's Python lacks a `python.host-requires` library | run the `pip install` command the message prints |
| engine blocked from a module folder | a folder runs Python engines only on a developer node | pack and install the `.dmod` |
| everyone sees every node | security is off | switch it on ([chapter 12](12-security.md#node-limits)) |

## Kit

| You see | Cause | Fix |
|---|---|---|
| every case fails with `ENG-7004` | the kit's workers find no Python | `export DRISHTI_PYTHON=<the server's Python>` |
| the descriptor does not match the class | the id differs from `super(ID)`, or the file is misplaced | make them equal; `META-INF/drishti-engine/<id>.engine.yaml` |
| the engine is not found | not listed in `META-INF/services`, or no public constructor | list it |
| the kit refuses the `api` | manifest `Engine-Api` and descriptor `api` differ | set both from one property |
| a law fails on repeat or order | a non-deterministic sum or shared mutable state | fix the order; remove the state |
| the certificate is not used | code or engine API changed since the kit ran | run the kit again and ship the new certificate ([chapter 13](13-testing.md)) |
| a coverage gap is reported | an option or output has no case | add a case ([chapter 13](13-testing.md)) |

## doctor

| You see | Cause | Fix |
|---|---|---|
| `demo profile` fails | the development administrator signs in only under the demo profile | add `--profile demo`, or set `DRISHTI_SEED_USERNAME` and `DRISHTI_SEED_PASSWORD` |
| `application check` skipped | `DRISHTI_TOKEN_SECRET` not set | set it to the server's token secret |
| `proofs <module>` warning | the module declares no acceptance proofs | declare one per kind ([chapter 11](11-health-and-doctor.md)) |
| `proof <kind>` fails | no record on the latest day | load the data, then run again |
| `door ...` fails | a button, menu entry, word or playground does nothing, or refuses a person it is for | `python tools/drishti.py doors --json doors.json`, then fix the declaration or page it names |
| `connector ...` fails | a connector of the module is down | read its words in Admin → Health |
| `the server does not answer` | not started, or another port | `python tools/drishti.py status`; pass `--server` |

---
Guide › 19 Troubleshooting · [‹ previous](18-tutorials.md) · [contents](README.md) · [next ›](R1-module-yaml-keys.md)
