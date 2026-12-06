<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# insurance: guide

> **Planned design.** Commands and screens are the intended shape and will be corrected when the module is coded. Locations come from your app's `.ini` or environment variables, never from fixed folders: the examples use `$DRISHTI_HOME` and a settings file you name on the command line.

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
python tools/drishti.py module data insurance generate --seed 1 --days 30     # synthetic JSONL (seeded, deterministic)
python tools/drishti.py module data insurance build --lake lake.insurance          # JSONL test data -> Delta
python tools/drishti.py module data insurance verify                         # contracts: presence, types, patterns, links
```

Public sources have their own `refresh` step (see the DATA_GUIDE); customer data is loaded from the customer's JSONL with the framework loader, mapped onto the kinds' contracts. The loader names every file by table and business date.

## 6. Use it

**In the UI.** Switch to the `Insurance` lens and open the home (the landing page). Pivot any kind, open the BI model, and use the live tables where listed.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd INPL --filter "business_date=2026-12-01"        # policy
python tools/drishti.py cmd INEX --filter "business_date=2026-12-01"        # exposure
python tools/drishti.py cmd INCL --filter "business_date=2026-12-01"        # claim
```

**From Rachana (planned):**

```
insurance.policy | group by POLICY_NO | count
```

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Insurance home | the landing page: key figures, a map or chart per theme |
| Kind browser | grid of each kind with an as-of date picker; sensitive columns masked |
| Binding map (Admin, shared page) | kind, connector, table path, exists, rows, to confirm the lake is bound |

## 8. Commands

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

## 9. Troubleshooting

If a screen says "insurance.policy not found for date ...", the lake is not bound or no data exists on or before that date: run `verify`, then check the binding map. The module never invents data; a missing figure is reported as missing, with the data and attributes that were not found. Figures that would need a model are shown only as supplied.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:insurance-book   # the Insurance book overview`.

- **UI:** pick `insurance` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module insurance`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module insurance` answers with the reason instead of opening anything.
