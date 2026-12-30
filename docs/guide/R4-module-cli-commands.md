---
title: R4 Module CLI commands
audience: module developers
summary: "The module commands of the operator command line, read from the command's own definitions (generated)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R4 Module CLI commands · [‹ previous](R3-module-settings.md) · [contents](README.md) · [next ›](R5-engine-descriptor-options.md)

# R4 Module CLI commands

Generated from the module command definitions. Run `python tools/drishti.py module <command> --help` for the same text.

## `module list`



| Option | Meaning |
| --- | --- |
| `--modules-dir` | the modules folder (default: $DRISHTI_MODULES_HOME, else <Drishti folder>/modules) |
| `--loaded` | ask the server (an administrator) what it booted and whether each module is loaded or on |
| `--available` | ask the server (an administrator) for the packages in its module folders that the module set does not name |

## `module add`



| Option | Meaning |
| --- | --- |
| `ID|FILE` | the id of an available package (module list --available), or the path of a .dmod on the machine the server runs on |
| `--reason` | why (required; kept in the audit log) |
| `--entitle` | who may use it at once: admins (default), everyone, or roles separated by commas |
| `--go-without` | a node the cluster rollout need not wait for (repeatable) |

## `module remove`



| Option | Meaning |
| --- | --- |
| `ID` | the module's id |
| `--reason` | why (required; kept in the audit log) |

## `module status`



| Option | Meaning |
| --- | --- |
| `ID` | one module (default: all) |

## `module run`



| Option | Meaning |
| --- | --- |
| `file` | the .dmod |
| `--port` | the port (default: a free one, never 18480) |
| `--dir` | keep the run's data here (default: a temporary folder removed on exit) |
| `--jar` | the server jar (default: DRISHTI_KERNEL_JAR, then the one in <home>/lib) |
| `--java` | the java binary (default: drishti.java.home of --settings, DRISHTI_JAVA_HOME, then JAVA_HOME, then java on the PATH; Java 25) |
| `--dry-run` | lay out the run folder and print the command, without starting |


---

Guide › R4 Module CLI commands · [‹ previous](R3-module-settings.md) · [contents](README.md) · [next ›](R5-engine-descriptor-options.md)
