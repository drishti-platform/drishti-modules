<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# climate_and_emissions: guide

> **Status.** The command words, the CLI group and the data tools are built and run against the module's test data; screens and settings marked planned below are not built yet.
> Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server and a lake section:

```ini
[lake.climate]
root = ${site.dir}/lakes/climate
```

## 2. Install

**UI:** Admin, Modules, Available, `climate_and_emissions`, Install (`geography` is installed with it). **CLI:**

```
python tools/drishti.py module add climate_and_emissions-0.1.0.dmod --reason "add climate_and_emissions"
python tools/drishti.py module list
```

## 3. Enable per user

Entitle roles (Admin, Modules, climate_and_emissions, Roles); each entitled user activates it. Financed and corporate emissions are
customer data: give them to a narrower role than the public inventories (row rules by portfolio are planned).

## 4. Configure through the app's `.ini`

```ini
[module.climate_and_emissions]
enabled        = true
lake           = lake.climate
public-years   = 2000-2024          # years of country and sector inventories to load
asset-sectors  = power,steel,cement,oil-gas   # Climate TRACE sectors to load (asset data is large)
gwp-basis      = supplied           # only 'supplied': CO2e is taken as given, never converted
```

## 5. Load the data

```
python tools/drishti.py climate_and_emissions verify                                  # keys present and unique, business_date and source set, against the contracts
python tools/drishti.py climate_and_emissions build --lake <name or folder>           # the module's test data -> Delta tables climate.<kind>
python tools/drishti.py climate_and_emissions build --lake <name or folder> --as-of 2026-12-01   # the date when a file name carries none
```

The test data is JSONL under `data/testdata/climate/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`, written by `tools/generate_data.py` (seeded; the same seed gives the same files).
`build` writes the Delta tables partitioned by `business_date`. Your own data goes in the same layout (one JSONL file per kind and date). The lake is the
one you name (declared in your `.ini`, or a folder); the module names no folder.

## 6. Use it

**UI.** Open the Climate home: choose a gas, sector and year; the map colours countries (or admin-1 regions) by the supplied total;
click a country for its sector split. The hazard map shows the supplied rating per peril and scenario. The financed-emissions table
groups by sector, asset class and portfolio and sums what was supplied; the data-quality score is shown beside the sum.

**CLI:**

```
python tools/drishti.py cmd CLEC --filter "COUNTRY_ISO2=CA,GAS=CO2E,YEAR=2023"
python tools/drishti.py cmd CLHZ --filter "COUNTRY_ISO2=US,PERIL=flood"
python tools/drishti.py cmd CLFE --filter "PORTFOLIO_ID=CORP-BOOK" --pivot SECTOR
```

**Rachana (planned):** `join financed-emission to geography.country on COUNTRY_ISO2`.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Climate home (landing) | emissions map, top sectors, hazard map, financed-emissions table |
| Emissions explorer | pivot of country, sector and asset emissions with as-of year |
| Financed emissions | portfolio view by sector and asset class, with coverage (share of exposure that has a supplied figure) |

## 8. Troubleshooting

"No supplied value" means the row, year or attribute was not in the data: the message names what was not found (for example
`corporate-emission SCOPE3_CATEGORY 11 for PARTY_ID ...`). Drishti does not fill gaps. If `climate.hazard-zone` is not found, run
`verify` and check the binding map. The module never estimates, converts or extrapolates.

## COMMANDS

Everything the module exposes. The module has no server part, so it adds no REST endpoints, no Rachana functions and no MCP tools of its own in `0.1.0`; the words, the CLI group and the BI measures below are declared in `module.yaml` and `console/plugin.yaml`.

### Command-bar words

Type the word in the console's command box, then `<GO>`; with an id it opens that record, with `where` it filters.

| Word | Kind | Opens |
|---|---|---|
| `CLEC` | `emission-country` | Country emissions: Emissions of one country, sector, gas and year as published by an inventory. |
| `CLEA` | `emission-asset` | Facility emissions: Emissions of one facility, month and gas as estimated by the source; shown as supplied. |
| `CLHZ` | `hazard-zone` | Hazard zone: A hazard rating of a country or region for one peril, scenario and horizon, as published by an index. |
| `CLCO` | `corporate-emission` | Corporate emissions: Emissions a company reports for one year and scope, as supplied. |
| `CLFE` | `financed-emission` | Financed emissions: Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here. |
| `CLM` | pack | the pack overview |

Examples: `CLEC`, `CLEA where SECTOR = ...`.

### Command line (`cli:` in `module.yaml`)

```
python tools/drishti.py climate_and_emissions kinds
python tools/drishti.py climate_and_emissions lookup emission-country <id>
python tools/drishti.py climate_and_emissions verify
python tools/drishti.py climate_and_emissions build --lake <name or folder>
```

`kinds` lists the words (no server needed); `lookup` reads one record from a running server; `verify` checks the module's test data against its contracts; `build` loads the test data into a Delta lake (`--as-of` sets the date when a file name carries none).

### Rachana, pivot and calc functions

- Rachana: no function of its own. The kinds join to others by their link columns, for example `join emission-country to climate.emission-asset on EC_ID` where a link exists.
- Pivot: the BI model `climate_and_emissions` (`bi/tables/climate/`) gives sums and counts such as `Country emissions · Emissions kt`, `Facility emissions · Facility emissions t`, `Hazard zone · Max rating`, `Corporate emissions · Reported tCO2e`, `Financed emissions · Financed tCO2e`; pivot any column of its tables.
- Calc: none; the module only sums, counts and compares supplied figures.

### API

No endpoint of its own (`api.proxy` is empty in `console/plugin.yaml`; `api.prefix` is `climate_and_emissions`). Its data is read through the framework's `GET /api/v1/search?q=CLEC` and `GET /api/v1/views/emission-country/{id}`.

### GenUI and MCP tools

None specific to this module in `0.1.0`. Once installed, its kinds are reachable by the framework's generic Rachana tool pack like any kind; module-specific tools are planned only if a need appears.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page (planned; framework support comes in i9f)

`landing: home:climate_and_emissions`. UI: pick the module in the switcher. Command line: `module climate_and_emissions`. If it is not
installed, not entitled or not activated for you, you are told which, and nothing opens.
