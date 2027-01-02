---
module: energy_markets
title: energy_markets
domain: energy
version: 0.1.2
summary: Power and gas prices, load, generation mix, storage and outages, as operators and agencies publish them
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_markets

Power and gas prices, electricity load, generation mix, gas storage and plant outages, as market operators and agencies publish them.
The first non-finance domain with real public data, and close to the commodity audience.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## What it is

A set of public-energy data kinds with a lens, a Home and BI models, on the same public-feed pattern as the stock economics module. It
**shows what operators publish**: it does not forecast prices or load and it does not price anything. Where a market publishes its own
forecast (day-ahead load forecast, day-ahead price), that is data like any other.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `energy_markets`, domain `energy`: `energy-hub`, `power-price`, `power-load`, `generation-mix`, `gas-price`, `gas-storage`, `outage` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/energy_markets/contracts/`, `sutras/`) | built |
| Mnemonics | `EHUB`, `PWR`, `PLOAD`, `PGEN`, `GASP`, `GSTO`, `OUTG` | built |
| Lake | the named lake form `lakes/energy.yaml`; the delta connector `energy_markets_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/energy/<kind>/`), seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/energy_markets.yaml`; Home `energy_markets` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the price, load and mix panels are **planned**) |
| BI | tables in `tables/energy/`; models "Power market day", "Gas storage review", "Outage list" | built |
| Pivot presets | `ENPRICE` price by hub by hour, `ENMIX` generation by area and fuel, `ENOUT` outages by fuel and type | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary (LMP, hub, day-ahead, real-time, hour ending, MW, MWh, MMBtu, Bcf, outage) | built |
| CLI | command group `energy_markets` (`cli/energy_markets_cli.py`) | built |
| Refresh scripts for EIA, ENTSO-E, AESO, IESO (`tools/refresh_<source>.py`) | | built, not yet run live; feeds **planned** |
| Hub map, price and load time-series panels, mix stack, storage band (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `EHUB`, `PWR`, `PLOAD`, `PGEN`, `GASP`, `GSTO`, `OUTG` |
| Pivot words | `ENPRICE`, `ENMIX`, `ENOUT` |
| CLI group | `python tools/drishti.py energy_markets <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `GET /m/energy_markets/api/<kind>/{id}` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `geography` (region joins and the hub map: without it they are off and the rest works); `market_data` (a hub's
  gas price beside the commodity curve; nothing is computed from it).

## Data sources

| Source | Gives | Terms (check the source's current terms) |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: look-alike zone names, invented figures, fixed seed | proprietary, part of Drishti |
| US EIA Open Data (`tools/refresh_eia.py`) | US demand, generation, prices, gas storage, Henry Hub | public domain; free API key in `EIA_API_KEY`, never committed |
| ENTSO-E Transparency Platform (`tools/refresh_entsoe.py`) | European load, generation, day-ahead prices, outages | attribution under the platform's terms; token in `ENTSOE_TOKEN`; internal-only until confirmed |
| AESO, IESO (`tools/refresh_aeso.py`, `tools/refresh_ieso.py`) | Alberta and Ontario price, load, generation | terms to be checked; internal-only until confirmed |

No customer data. Committed volumes (all under 10,000 rows per table): 9 hubs; 14 days of hourly prices (4,704 rows), load (2,352) and
generation mix for four areas (8,064); gas price 20; storage 156 (26 weeks, 6 regions); outages 296. Details:
[docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. Real feeds, when built, are off until a site supplies each
source's key in its `secrets.env`. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`;
generated content: `python modules/energy_markets/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Live runs of the refresh scripts, feeds, time-series panels and map | planned |

## Landing page

`module.yaml` declares `landing: home:energy_markets` (the Energy Home). `module energy_markets` (command line or command box) and the UI module
switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
