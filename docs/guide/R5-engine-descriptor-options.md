---
title: R5 Engine descriptor options
audience: module developers
summary: "The top-level keys of the engine descriptor, from the API's descriptor schema (generated)"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R5 Engine descriptor options · [‹ previous](R4-module-cli-commands.md) · [contents](README.md) · [next ›](R6-doctor-acceptance-rules.md)

# R5 Engine descriptor options

Generated from the descriptor schema of the engine API. The normative text is the API specification; this page lists the keys.

## Top-level keys

| Key | Type | Required | Meaning |
| --- | --- | --- | --- |
| `engine` | any | yes |  |
| `id` | ref name | yes |  |
| `version` | string | yes |  |
| `title` | string | yes |  |
| `about` | string | yes |  |
| `publisher` | object | yes |  |
| `product` | ref name | yes |  |
| `api` | string | yes |  |
| `platform` | object | no |  |
| `worker` | string | no |  |
| `codes` | string | no |  |
| `licence` | object | no |  |
| `snapshot` | object | no |  |
| `inputs` | object | yes |  |
| `options` | object | no |  |
| `params` | object | no |  |
| `outputs` | object | yes |  |
| `capabilities` | array | no |  |
| `partition` | object | no |  |
| `uses` | object | no |  |
| `limits` | object | no |  |
| `aliases` | object | no |  |
| `ui` | object | no |  |


---

Guide › R5 Engine descriptor options · [‹ previous](R4-module-cli-commands.md) · [contents](README.md) · [next ›](R6-doctor-acceptance-rules.md)
