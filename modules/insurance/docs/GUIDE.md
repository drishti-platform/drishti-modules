<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# insurance: guide

> **Status.** The command words, the CLI group, the calc functions and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, and a lake root declared in your `.ini`:

```ini
[lake.insurance]
root = ${site.dir}/lakes/insurance
```

## 2. Install

**In the UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `insurance`, Install. It is installed for the whole site (and cluster); nothing restarts.

**From the command line:**

```
python tools/drishti.py module install --file insurance-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Administrators entitle roles to the module (Admin, Modules, insurance, Roles). Each entitled user switches it on in their module list. Sensitive columns stay masked until a role is also entitled to unmask them (see the DATA_GUIDE, section "Sensitive fields and masks").

## 4. Configure through the app's `.ini`

```ini
[module.insurance]
enabled   = true
lake      = lake.insurance        # the named lake section above
sample    = true            # load the committed synthetic sample on build (set false for customer data only)
mask-sensitive = true       # personal columns masked by default; never turn off on shared servers
```

Every key is a planned setting and will appear in the generated CONFIGURATION document.

## 5. Load the data

```
python <module-dir>/tools/generate_insurance.py --out <module-dir>/data/testdata --days 3 --seed 1   # synthetic JSONL (seeded, deterministic)
python tools/drishti.py insurance build --lake insurance          # JSONL test data -> Delta (one file per kind and business date, loaded with --as-of)
python tools/drishti.py insurance verify                      # keys, business_date and source
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Open the module (`module insurance` or the module switcher) and switch to the `Insurance` lens. Pivot any kind, open the BI model `insurance`, and read a record with its command word.

The full list of words, CLI commands, functions, endpoints and tools is in section 8.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Insurance home | the landing page: freshness by table, what needs you |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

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

## 9. Troubleshooting

If a screen says "insurance.policy not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (read from i9f)

`module.yaml` carries `landing: home:insurance`.

- **UI:** pick `insurance` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module insurance`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module insurance` answers with the reason instead of opening anything.
