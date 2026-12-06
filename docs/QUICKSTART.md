---
title: Module quickstart
audience: developers who want the short path
summary: "Create, check and deploy a Drishti module in ten steps, each linking to its chapter of the Module Developer Guide"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Module quickstart

Ten steps from nothing to a module in an install. The reasons, the options and the errors are in the [Module Developer Guide](MODULE_DEVELOPER_GUIDE.md).
Steps 1 to 7 were run for the example `book-library` (see guide section 16.6); steps 8 to 10 are verified against the framework's guides and are to be walked on a server in i9f.

1. **Prepare** JDK 21, Maven with your own repository folder, the SDK folder `<Drishti home>/sdk` and `lib/drishti-server-<version>-exec.jar`, and the version in `sdk.pin`.
   `export JAVA_HOME=<JDK 21>  MAVEN_OPTS="-Dmaven.repo.local=<your Maven repository>"` ([chapter 2](MODULE_DEVELOPER_GUIDE.md#2-prepare-your-environment)).
2. **Name it**: lower case, digits and hyphens today (`book-library`); unique words and id prefixes ([chapter 3](MODULE_DEVELOPER_GUIDE.md#3-naming)).
3. **Copy the example**: `cp -r examples/book-library modules/<your-id>`, or start from the archetype, or by hand ([chapter 4](MODULE_DEVELOPER_GUIDE.md#4-create-a-module)).
4. **Describe your data**: edit `tools/build_content.py` (kinds as field tables, words, presets, models, glossary) and `tools/gen_<id>_sample.py` ([chapters 5 to 8](MODULE_DEVELOPER_GUIDE.md#5-data)).
5. **Generate**: `python3 modules/<id>/tools/build_content.py` writes the pack, contracts, Sutras, lens, Home, BI, console plugin, CLI group, documents and sample data, and checks the sample.
6. **Check the data**: `python3 tools/drishti.py <id> verify` ([chapter 5](MODULE_DEVELOPER_GUIDE.md#53-load-into-delta-and-read-through-the-delta-connector)).
7. **Build and check the package** on a staged copy without `landing:` and `commands:`, then `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`: pack plus C1 to C15
   ([chapter 11](MODULE_DEVELOPER_GUIDE.md#11-build-pack-and-check); fixes in [chapter 15](MODULE_DEVELOPER_GUIDE.md#15-troubleshooting)).
8. **Deploy**: `cp target/dmod/<id>-<version>.dmod <Drishti home>/modules/`; in your `<app>.ini` set `drishti.modules.<id>.enabled=true` and name the module in your distribution; restart
   ([chapter 12](MODULE_DEVELOPER_GUIDE.md#12-deploy-into-an-install)).
9. **Load the data**: `python3 tools/drishti.py <id> build --lake <lake folder>`, then check Admin, Modules, the landing Home, a word (`<WORD> <id> <GO>`), Help
   ([12.5 and 12.6](MODULE_DEVELOPER_GUIDE.md#125-load-its-data)).
10. **Release**: bump the version in `module.yaml`, `pom.xml` and the README front matter, update the catalogue row, tag `<id>/<version>`
    ([chapters 13 and 14](MODULE_DEVELOPER_GUIDE.md#14-release)). To upgrade or remove an installed module: replace or delete the file and restart ([12.7](MODULE_DEVELOPER_GUIDE.md#127-upgrade-and-remove)).
