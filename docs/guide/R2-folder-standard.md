---
title: R2 Module folder standard
audience: module developers
summary: "The folder tree, naming rules, required files and layout guard of a Drishti module (generated from the module standard)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R2 Module folder standard · [‹ previous](R1-module-yaml-keys.md) · [contents](README.md) · [next ›](R3-module-settings.md)

# R2 Module folder standard

This page is generated from `tools/module-standard.yaml`, the rules file of the layout guard. Edit the rules file, then run `python tools/guide_reference.py`.

Rules file format: 1.

## `ids`

| Rule | Value |
| --- | --- |
| `underscores-only` | `True` |
| `pattern` | `^(?=.*[a-z])[a-z0-9_]{1,64}$` |
| `pattern-until-rename` | `^(?=.*[a-z])[a-z0-9_-]{1,64}$` |
| `python-suffix` | `_py` |

## `top`

| Rule | Value |
| --- | --- |
| `always` | `module.yaml`, `README.md`, `functions.yaml`, `pom.xml`, `packs`, `data`, `docs`, `lenses`, `homes`, `lakes`, `rupaka`, `tables`, `console`, `cli`, `tests`, `tools` |
| `java` | `java` |
| `python` | `python` |
| `when-it-has-the-part` | `engines`, `feeds`, `reports`, `blotters`, `mappings`, `elements`, `settings`, `tokens`, `i18n`, `NOTICES`, `dataload.yaml` |
| `forbidden` | `calc`, `genui`, `guides`, `connectors`, `content.yaml`, `dmod`, `lib` |
| `forbidden-tracked` | `*.jar`, `__pycache__`, `target` |

## `required`

| Rule | Value |
| --- | --- |
| `files` | `module.yaml`, `README.md`, `functions.yaml`, `pom.xml`, `data/needs.yaml`, `console/plugin.yaml`, `docs/GUIDE.md`, `docs/DATA_GUIDE.md`, `docs/TUTORIAL.md`, `docs/help.yaml`, `docs/knowledge/glossary.yaml` |
| `per-id` | `packs/{id}/pack.yaml`, `packs/{id}/config/about.yaml`, `lenses/{id}.yaml`, `homes/{id}.home.yaml`, `homes/{id}.measures.yaml`, `cli/{code}_cli.py`, `tests/{id}.acceptance.yaml`, `docs/knowledge/{id}.md` |
| `per-domain` | `lakes/{domain}.yaml` |

## `docs`

| Rule | Value |
| --- | --- |
| `allowed` | `GUIDE.md`, `DATA_GUIDE.md`, `TUTORIAL.md`, `help.yaml`, `knowledge`, `img` |
| `commands-heading` | `## COMMANDS` |
| `begin` | `<!-- commands:begin` |
| `end` | `<!-- commands:end -->` |

## `names`

| Rule | Value |
| --- | --- |
| `testdata` | `^(?P<kind>[a-z0-9-]+)\.(?P<date>\d{4}-\d{2}-\d{2})\.jsonl\.gz$` |
| `max-rows` | `10000` |
| `pytest` | `^(test_{code}_[a-z0-9_]+\.py|conftest\.py|{id}\.acceptance\.yaml)$` |
| `tools` | `^build_content\.py$`, `^generate_data\.py$`, `^refresh_[a-z0-9_]+\.py$` |

## `java`

| Rule | Value |
| --- | --- |
| `jar` | `{id}.jar` |
| `package` | `com.ash.drishtiplatform.modules.{code}` |
| `classes` | `{camel}Module`, `ModuleConfig` |
| `tests` | `{camel}ModuleTest`, `{camel}FunctionsDocsTest` |

## `python`

| Rule | Value |
| --- | --- |
| `required` | `__init__.py`, `__main__.py`, `engines.py` |
| `forbidden` | `tests`, `pytest.ini`, `module-python.yaml`, `requirements.txt` |

---

Guide › R2 Module folder standard · [‹ previous](R1-module-yaml-keys.md) · [contents](README.md) · [next ›](R3-module-settings.md)
