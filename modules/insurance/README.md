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

Every word, group, function and endpoint the module exposes (all planned; declared in `module.yaml`, `console/plugin.yaml` and `cli/insurance_cli.py`).

**Command-bar words (mnemonics).** Type the word, then an id or a filter, then `<GO>`.

| Word | Opens | Example |
|---|---|---|
| `INSBOOK` | the landing page (the module's home) | `INSBOOK` |
| `INPL` | the `policy` kind | `INPL --filter "LINE_OF_BUSINESS=PROPERTY"` |
| `INEX` | the `exposure` kind | `INEX --filter "business_date=2026-12-01"` |
| `INCL` | the `claim` kind | `INCL --filter "business_date=2026-12-01"` |
| `INCM` | the `claim-movement` kind | `INCM --filter "business_date=2026-12-01"` |
| `INTR` | the `treaty` kind | `INTR --filter "business_date=2026-12-01"` |
| `INLT` | the `loss-triangle` kind | `INLT --filter "business_date=2026-12-01"` |

**Command line** (the `insurance` group, loaded from the installed module's `cli/`):

```
python tools/drishti.py insurance generate --seed 1 --days 30   # synthetic JSONL (seeded)
python tools/drishti.py insurance build --lake lake.insurance          # JSONL -> Delta
python tools/drishti.py insurance verify                         # contracts
python tools/drishti.py insurance open                           # the landing page URL
python tools/drishti.py cmd INPL --filter "LINE_OF_BUSINESS=PROPERTY"
```

**Rachana, pivot and calc functions.** Calc functions are plain arithmetic on supplied figures; none is a model.

| Function | Signature | Does | Example |
|---|---|---|---|
| `loss_ratio` | `loss_ratio(incurred, premium)` | supplied incurred over supplied premium, as a fraction (an observed ratio, not a forecast) | `loss_ratio(AMOUNT, GROSS_PREMIUM)` |
| `age_to_age` | `age_to_age(cell, previous_cell)` | the observed ratio of a triangle cell to the one before it in the same row; no factor is selected or projected | `age_to_age(AMOUNT, previous)` |
| `cumulate` | `cumulate(amount)` | running total of supplied movements along a period | `cumulate(AMOUNT)` |

Rachana example: `loss-triangle | filter BASIS = "PAID" | pivot ACCIDENT_PERIOD by DEVELOPMENT_PERIOD sum AMOUNT`

Pivot presets: triangle by ACCIDENT_PERIOD and DEVELOPMENT_PERIOD; claims by LINE_OF_BUSINESS and STATUS. BI measures:

| Measure | Expression |
|---|---|
| Policies | `count(policy)` |
| Gross premium | `sum(policy.GROSS_PREMIUM)` |
| Sum insured | `sum(exposure.INSURED_VALUE)` |
| Claims | `count(claim)` |
| Paid | `sum(claim-movement.AMOUNT where MOVEMENT_TYPE in ("PAID_INDEMNITY","PAID_EXPENSE"))` |
| Triangle amount | `sum(loss-triangle.AMOUNT)` |

**API endpoints** (`/m/insurance/api/...`, forwarded as the person to `/api/v1/insurance/...`; read only):

| Method and path | Returns |
|---|---|
| `GET /summary` | the landing page's figures |
| `GET /kind/{kind}` | rows of a kind for a business date (`?date=`, `?filter=`); sensitive columns masked unless entitled |
| `GET /kind/{kind}/{id}` | one record |

Example: `curl -H "Authorization: Bearer $TOKEN" "$SERVER/api/v1/insurance/kind/policy?date=2026-12-01"`

**GenUI and MCP tools** (read only, declared in `genui/tools.yaml`; offered as sajhamcpserver plugin tools, personal fields stay masked):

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

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:insurance-book   # the Insurance book overview`. `module insurance` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
