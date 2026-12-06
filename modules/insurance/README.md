---
module: insurance
title: Insurance
domain: insurance
version: 0.1.0
summary: Policies, exposures, claims, loss triangles as aggregations of supplied claims, and reinsurance treaties
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# insurance

Policies, exposures, claims, loss triangles as aggregations of supplied claims, and reinsurance treaties. Shell-capable: useful on its own.

> **Status: planned (documents first; code follows).** Version `0.1.0` is the target of the first build.

## What it is

The insurer's book as supplied data: policies and what they cover, claims and their payments and reserves, treaties, and loss triangles built by aggregating the supplied claim movements. **Never actuarial modelling:** no reserving method, no ultimate loss, no pricing. Any figure that needs a model (an IBNR, an ultimate, a modelled loss) is shown as supplied, and a missing one says which data was not found.

**Shell versus add-on:** **Shell-capable** (`use: shell`). It runs in the Drishti Shell with no other module; optional modules only add joins (`geography`).

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `insurance`, domain `insurance`: `policy`, `exposure`, `claim`, `claim-movement`, `treaty`, `loss-triangle` |
| Mnemonics | `INPL`, `INEX`, `INCL`, `INCM`, `INTR`, `INLT` |
| Lenses and homes | lens `Insurance`; home `insurance-book` (premium and claims by line, loss ratio as supplied figures divided, triangle view, treaty list) |
| BI models and reports | model `insurance-book`; reports "Claims by line and year", "Paid and incurred triangle" |
| Pivot presets and live tables | triangle by accident period and development period; `claim-movement-live` for new movements |
| Engines | none |
| Console parts | a browser for the kinds (grid and map, built only from Drishti Elements) |
| Knowledge | glossary; README per kind |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `INPL`, `INEX`, `INCL`, `INCM`, `INTR`, `INLT` |
| Pivot words | `INMOV`, `INTRI` |
| CLI group | `python tools/drishti.py insurance <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/insurance/api/<kind>/{id}` |
| Calc functions | `loss_ratio`, `age_to_age`, `cumulate` |
| GenUI / MCP tools | `insurance_claims`, `insurance_triangle` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `loss_ratio` | `incurred, premium` | supplied incurred over supplied premium, as a fraction (an observed ratio, not a forecast); null when premium is zero or either is missing | `loss_ratio(AMOUNT, GROSS_PREMIUM)` | `loss_ratio(650, 1000) = 0.65` |
| `age_to_age` | `cell, previous_cell` | the observed ratio of a triangle cell to the one before it in the same row; no factor is selected or projected; null when the previous cell is zero or either is missing | `age_to_age(AMOUNT, previous)` | `age_to_age(150, 120) = 1.25` |
| `cumulate` | `amount` | running total of supplied movements along a period: a list of movements gives the list of running totals (a missing movement gives null at its place and adds nothing), a single number is its own total; null when missing | `cumulate(AMOUNT)` | `cumulate([10, 5, -3]) = [10, 15, 12]` |

| Tool | What | Kinds |
|---|---|---|
| `insurance_claims` | claims and movements by line, period or policy |  |
| `insurance_triangle` | a paid or incurred triangle of supplied movements |  |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`kernel`, `rachana`, `contracts`, `elements`); the delta connector; Elements charts and maps (vendored, no CDN).
- **Other modules:** required: none; optional: `geography`. A missing optional kind switches off only the feature that needs it, and that feature says which data was not found.

## Data sources

| Source | Gives | Licence and terms (to be re-checked in the public-data audit) |
|---|---|---|
| Synthetic generator (seeded) | all kinds | generated; the committed sample |
| Customer policy, claims and treaty extracts | all kinds | customer data, never committed; a source module can map a system later |
| Public statistics, optional (for example NAIC and EIOPA aggregate releases) | market aggregates as context | terms differ by release; read in the audit; none shipped |

## Sensitive data

`policy.INSURED_NAME` and `claim.CLAIMANT_REF` are personal in real data and are **masked by default** (redact and hash); the synthetic data uses invented names only. Addresses are at region level (admin-1 and country) unless a customer opts in to postal area. Premium, reserve and treaty terms are **commercial-confidential**: row rule on `LINE_OF_BUSINESS` and `BUSINESS_UNIT`. Health-related claims (`CLAIM_CAUSE`) are coded broadly and masked in the same way.

Details, columns, masks and refresh cadence: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Administrators install `insurance-<version>.dmod` from a catalogue release; users activate it. See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:insurance`. `module insurance` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
