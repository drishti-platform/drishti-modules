<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_markets: guide

> **Version 0.1.0, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic; the
> real-source feeds are planned. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root
in your `.ini`:

```ini
[lake.energy]
root = ${site.dir}/lakes/energy
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `energy_markets`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add energy_markets-0.1.0.dmod --reason "add energy_markets"
python tools/drishti.py module list
```

`geography` and `market_data` are optional: with them installed the hub region joins and the commodity link work; without them those
features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, energy_markets, Roles); each entitled user switches the module on. The Energy lens and Home
then appear.

## 4. Load the data

The module ships 14 days of synthetic data. Load it into the lake as Delta:

```
python tools/drishti.py energy_markets verify
python tools/drishti.py energy_markets build --lake <lake folder>
python tools/drishti.py energy_markets build --lake energy --only power-price --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

Real feeds (EIA key `EIA_API_KEY`, ENTSO-E token `ENTSOE_TOKEN`, kept in the site's `secrets.env`) have **one script per source, written and not yet run against the live sources**:
`tools/refresh_eia.py`, `refresh_entsoe.py`, `refresh_aeso.py`, `refresh_ieso.py`, each writing the same test-data layout.

## 5. Use it

**In the UI.** Switch to the Energy lens or type `module energy_markets`: the Home shows table freshness, loads and what needs you (**built**); the
price-by-hub, load-against-forecast, generation-mix, storage-band and outage panels and the hub map are **planned**. A kind opens as a record
page from its command word. **BI:** models "Power market day", "Gas storage review" and "Outage list" (`bi/tables/energy/`); pivot presets
`ENPRICE`, `ENMIX`, `ENOUT`.

The module shows what operators publish. It does not forecast and it does not price: a day-ahead price or load forecast is data like any
other, and a missing figure says which data and attributes were not found.

## 6. Configure

0.1.0 has no module settings beyond the lake section of your `.ini` and the generator's arguments. A `[module.energy_markets]` section
(sources on or off, areas to load) comes with the real feeds and the framework's module settings schema (**planned**).

## 7. Screens it adds

| Screen | State |
|---|---|
| Energy Home (`home:energy_markets`) | built (platform panels) |
| Record page per kind | built |
| Hub map, price and load time series, mix stack, storage gauge-and-band | planned |

## 8. Troubleshooting

"energy.power-price not found for date ...": the lake is not bound or has no snapshot on or before that date: run `energy_markets verify`,
then `build`, and check the module's data binding in Admin. A negative `PRICE` is valid and is shown as published.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `EHUB <id>` | a hub, zone or area | `EHUB EHUB-ERCOT-HB-NORTH` |
| `PWR <id>` | one hourly power price | `PWR PWR-ERCOT-HB-NORTH-20261206-07-DA` |
| `PLOAD <id>` | one hour of load and forecast | `PLOAD LOAD-ERCOT-20261206-07` |
| `PGEN <id>` | one hour of generation of a fuel | `PGEN GEN-DE-LU-20261206-07-wind` |
| `GASP <id>` | a gas hub's daily price | `GASP GAS-EIA-HENRY-HUB-20261204` |
| `GSTO <id>` | weekly storage of a region | `GSTO GST-Lower48-20261203` |
| `OUTG <id>` | an outage | `OUTG OUT-PJM-20261206-000` |
| `ENPRICE`, `ENMIX`, `ENOUT` | pivot presets | `ENMIX BY AREA_ID, FUEL` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd PWR --filter "HUB_ID=EHUB-ERCOT-HB-NORTH,DELIVERY_DATE=2026-12-06"`,
`cmd PGEN --filter "AREA_ID=CAISO"`, `cmd GSTO --filter "REGION=Lower48"`, `cmd OUTG --filter "AREA_ID=PJM,STATE=ACTIVE"`.

**CLI group `energy_markets`** (`cli:` in `module.yaml`):

```
python tools/drishti.py energy_markets kinds
python tools/drishti.py energy_markets lookup energy-hub EHUB-ERCOT-HB-NORTH --json
python tools/drishti.py energy_markets build --lake <folder>
python tools/drishti.py energy_markets verify --only outage
```

**Rachana:** hubs join to geography when it is installed: `join energy-hub to geography.country on COUNTRY_ISO2`. No Rachana, pivot or calc
function of its own.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/energy_markets/api/energy-hub/{id}      ->  /api/v1/views/energy-hub/{id}
GET /m/energy_markets/api/power-price/{id}     power-load, generation-mix, gas-price, gas-storage, outage likewise
```

**GenUI and MCP tools:** none of its own; a generic kind-reading tool pack reads these kinds by name.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

This module has no calc functions and no engines of its own.

<!-- commands:end -->

## Landing page

`module.yaml` carries `landing: home:energy_markets`. UI: pick `energy_markets` in the module switcher (it lists only modules you are entitled to
and have activated). Command line or command box: `module energy_markets`. If the module is not active for you, or you are not entitled,
the switcher does not list it and `module energy_markets` says why. The framework reads `landing:` and checks it (conformance C17).
