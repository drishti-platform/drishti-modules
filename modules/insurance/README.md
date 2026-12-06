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
| Pack, contracts, test data, generator | planned in the code step of this batch |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares `landing: home:insurance-book   # the Insurance book overview`. `module insurance` (command line or the console's command box) and the UI module switcher open it, respecting per-user activation and entitlements.
