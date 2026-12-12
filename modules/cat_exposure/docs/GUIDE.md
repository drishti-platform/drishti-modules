<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# cat_exposure: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.cat]
root = ${site.dir}/lakes/cat
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `cat_exposure`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add cat_exposure-0.1.0.dmod --reason "add cat_exposure"
python tools/drishti.py module list
```

`climate_and_emissions` is optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, cat_exposure, Roles); each entitled user switches the module on. The Drishti Cat exposure lens and Home then appear.

## 4. Load the data

The module ships synthetic data (cat-location 320; cat-peril-zone 114; cat-location-zone 600; cat-accumulation 114; cat-model-loss 20; cat-event 6). Load it into the lake as Delta:

```
python tools/drishti.py cat_exposure verify
python tools/drishti.py cat_exposure build --lake <lake folder>
python tools/drishti.py cat_exposure build --lake cat --only cat-location --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/cat_exposure/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```



## 5. Use it

**In the UI.** Switch to the Drishti Cat exposure lens or type `module cat_exposure`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "Location schedule", "Zone accumulation", "Model loss review" (`bi/tables/cat/`); pivot presets `CATACP`, `CATLCP`, `CATMLP`.

**From location to zone.** `CATLC <id>` shows a location with its coordinates and insured value; `CATLZ <id>` the zone it was assigned to for a peril and how precisely it was geocoded; `CATZN <id>` the zone with its hazard class and boundary reference; `CATAC <id>` the zone's accumulation against capacity; `CATML <id>` a model loss as supplied; `CATEV <id>` an event.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|

No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default.

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    # no redact entries: no personal field
    roles:
      cat-viewer:
        kinds: [cat-location, cat-peril-zone, cat-location-zone, cat-accumulation, cat-model-loss, cat-event]
      cat-underwriter:
        kinds: [cat-location, cat-peril-zone, cat-location-zone, cat-accumulation, cat-model-loss, cat-event]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

## 7. Screens it adds

| Screen | State |
|---|---|
| Catastrophe exposure Home (`home:cat_exposure`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"cat.cat-location not found for date ...": the lake is not bound or has no snapshot on or before that date: run `cat_exposure verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `CATLC <id>` | insured location | `CATLC CLC-00001` |
| `CATZN <id>` | peril zone | `CATZN CZN-0001` |
| `CATLZ <id>` | location zone | `CATLZ CLZ-00001` |
| `CATAC <id>` | zone accumulation | `CATAC CAC-0001-20261123` |
| `CATML <id>` | model loss | `CATML CML-00001` |
| `CATEV <id>` | catastrophe event | `CATEV CEV-0001` |
| `CATACP` | pivot preset: accumulation by peril | `CATACP BY PERIL` |
| `CATLCP` | pivot preset: locations by region and occupancy | `CATLCP BY ADMIN1_ISO` |
| `CATMLP` | pivot preset: model loss by peril and return period | `CATMLP BY PERIL` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd CATLC --filter "LOCATION_ID=CLC-00001"`; `python tools/drishti.py cmd CATZN --filter "ZONE_ID=CZN-0001"`; `python tools/drishti.py cmd CATLZ --filter "ASSIGNMENT_ID=CLZ-00001"`.

**CLI group `cat_exposure`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py cat_exposure kinds
python tools/drishti.py cat_exposure lookup cat-location CLC-00001 --json
python tools/drishti.py cat_exposure build --lake <folder>
python tools/drishti.py cat_exposure verify --only cat-location
python tools/drishti.py cat_exposure tally cat-location --by COUNTRY_ISO2 --sum TIV_USD
```

**Calc functions** (the module's Java `FunctionProvider`, `java/cat_exposure/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `cat_utilisation` | `accumulation, capacity` | accumulation over capacity, in percent; null when capacity is zero or either is missing | `cat_utilisation(TIV_USD, CAPACITY_USD)` | `cat_utilisation(750, 1000) = 75` |
| `cat_tiv_share` | `zone_tiv, total_tiv` | a zone's share of the total insured value, in percent; null when the total is zero or either is missing | `cat_tiv_share(TIV_USD, TOTAL_TIV_USD)` | `cat_tiv_share(250, 1000) = 25` |
| `cat_headroom` | `capacity, accumulation` | capacity minus accumulation (negative when over); null when either is missing | `cat_headroom(CAPACITY_USD, TIV_USD)` | `cat_headroom(1000, 750) = 250` |

<!-- commands:end -->

**Rachana:** locations join to geography and insurance: `join cat-location to geography.admin1 on ADMIN1_ISO`; `join cat-location to insurance.policy on POLICY_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/cat_exposure/api/cat-location/{id}      ->  /api/v1/views/cat-location/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `cat_location_view` | a location with its zone assignments | `cat-location`, `cat-location-zone`, `cat-peril-zone` |
| `cat_accumulation` | accumulation against capacity by zone | `cat-accumulation`, `cat-peril-zone` |
| `cat_model_losses` | model losses as supplied | `cat-model-loss`, `cat-event` |

## Landing page

`module.yaml` carries `landing: home:cat_exposure`. UI: pick `cat_exposure` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module cat_exposure`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module cat_exposure` says why. The framework reads `landing:` and checks it (conformance C17).
