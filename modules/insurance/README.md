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

## Commands

Every word, group, function and endpoint the module exposes (the words, CLI group, presets and endpoints are declared in `module.yaml`, `console/plugin.yaml`, `console/pivot-presets.yaml`, `docs/calc-functions.yaml` (the same names as the Java provider), `docs/genui-tools.yaml` and `cli/insurance_cli.py`; the calc functions are implemented by the module's Java `FunctionProvider` in `java/insurance/`; the pinned manifest has no field for GenUI tools yet, so those travel as a document in `docs/`).

**Command-bar words (mnemonics).** Type the word, then an id, then `<GO>`. The landing page has no word of its own: open it with `module insurance` or the module switcher.

| Word | Opens | Example |
|---|---|---|
| `INPL` | the `policy` record page | `INPL INS-P-P1000000` |
| `INEX` | the `exposure` record page | `INEX INS-X-P1000000-01` |
| `INCL` | the `claim` record page | `INCL INS-C-C2000000` |
| `INCM` | the `claim-movement` record page | `INCM INS-M-C2000000-01` |
| `INTR` | the `treaty` record page | `INTR INS-T-T01` |
| `INLT` | the `loss-triangle` record page | `INLT INS-L-HEALTH-2023Q1-0-INCURRED` |
| `INMOV` | pivot preset: Claim movements by line | `INMOV` |
| `INTRI` | pivot preset: Loss triangle | `INTRI` |

**Command line** (the `insurance` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py insurance kinds                       # the kinds, their words and keys
python tools/drishti.py insurance lookup policy INS-P-P1000000
python tools/drishti.py insurance build --lake insurance --dry-run   # JSONL test data -> Delta (a lake declared in your .ini)
python tools/drishti.py insurance verify                      # keys, business_date and source
python <module-dir>/tools/generate_insurance.py --out <module-dir>/data/testdata --days 3 --seed 1   # seeded synthetic JSONL (a build-time tool, not a CLI command)
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model. They are implemented by the module's Java `FunctionProvider` (`java/insurance/`); a missing argument or a zero denominator gives null. The table is generated from the provider by `tools/calcjava.py`.

<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `loss_ratio` | `incurred, premium` | supplied incurred over supplied premium, as a fraction (an observed ratio, not a forecast); null when premium is zero or either is missing | `loss_ratio(AMOUNT, GROSS_PREMIUM)` | `loss_ratio(650, 1000) = 0.65` |
| `age_to_age` | `cell, previous_cell` | the observed ratio of a triangle cell to the one before it in the same row; no factor is selected or projected; null when the previous cell is zero or either is missing | `age_to_age(AMOUNT, previous)` | `age_to_age(150, 120) = 1.25` |
| `cumulate` | `amount` | running total of supplied movements along a period: a list of movements gives the list of running totals (a missing movement gives null at its place and adds nothing), a single number is its own total; null when missing | `cumulate(AMOUNT)` | `cumulate([10, 5, -3]) = [10, 15, 12]` |

<!-- calc-functions:end -->

Rachana example: `loss-triangle | filter BASIS = "PAID" | pivot ACCIDENT_PERIOD by DEVELOPMENT_PERIOD sum AMOUNT`

Pivot presets: triangle by ACCIDENT_PERIOD and DEVELOPMENT_PERIOD; claims by LINE_OF_BUSINESS and STATUS. BI measures (model `insurance`):

| Measure | Expression |
|---|---|
| Policies | `count(policy)` |
| Gross premium | `sum(policy.GROSS_PREMIUM)` |
| Sum insured | `sum(exposure.INSURED_VALUE)` |
| Claims | `count(claim)` |
| Movement amount | `sum(claim_movement.AMOUNT)` |
| Triangle amount | `sum(loss_triangle.AMOUNT)` |

**API endpoints** (`/m/insurance/api/...`, forwarded as the person to `/api/v1/views/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /policy/{id}` | one `policy` record (sensitive columns masked unless entitled) |
| `GET /exposure/{id}` | one `exposure` record (sensitive columns masked unless entitled) |
| `GET /claim/{id}` | one `claim` record (sensitive columns masked unless entitled) |
| `GET /claim-movement/{id}` | one `claim-movement` record (sensitive columns masked unless entitled) |
| `GET /treaty/{id}` | one `treaty` record (sensitive columns masked unless entitled) |
| `GET /loss-triangle/{id}` | one `loss-triangle` record (sensitive columns masked unless entitled) |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/views/policy/INS-P-P1000000"`

**GenUI and MCP tools** (read only, suggestions in `docs/genui-tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

| Tool | Purpose |
|---|---|
| `insurance_claims` | claims and movements by line, period or policy |
| `insurance_triangle` | a paid or incurred triangle of supplied movements |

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
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Manifest, pack, contracts, lake file, BI, lens, home, console parts, CLI, calc functions, GenUI tools, glossary, seeded generator and sample | written; compile-checked only, not run on a server |

## Landing page (read from i9f)

`module.yaml` declares `landing: home:insurance`. `module insurance` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements. The pinned SDK does not read `landing:` yet; the framework reads it from i9f.
