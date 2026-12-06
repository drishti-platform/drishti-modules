---
module: energy-markets
title: energy-markets
domain: energy
version: 0.1.0
summary: Power and gas prices, load, generation mix, storage and outages, as operators and agencies publish them
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-markets

Power and gas prices, electricity load, generation mix, gas storage and plant outages, as market operators and agencies publish them.
The first non-finance domain with real public data, and close to the commodity audience.

> **Status: built, first version `0.1.0` (coding done; full testing comes later).** **Built** means the file exists in this folder,
> parses and the data loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is
> **synthetic**. The four refresh scripts for real sources (EIA, ENTSO-E, AESO, IESO) are **planned**.

## What it is

A set of public-energy data kinds with a lens, a Home and BI models, on the same public-feed pattern as the stock economics module. It
**shows what operators publish**: it does not forecast prices or load and it does not price anything. Where a market publishes its own
forecast (day-ahead load forecast, day-ahead price), that is data like any other.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `energy-markets`, domain `energy`: `energy-hub`, `power-price`, `power-load`, `generation-mix`, `gas-price`, `gas-storage`, `outage` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/energy-markets/contracts/`, `sutras/`) | built |
| Mnemonics | `EHUB`, `PWR`, `PLOAD`, `PGEN`, `GASP`, `GSTO`, `OUTG` | built |
| Lake | the named lake form `lakes/energy.yaml`; the delta connector `energy-markets-store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/energy/<kind>/`), seeded generator `tools/gen_energy_sample.py` | built |
| Lens and Home | lens `lenses/energy-markets.yaml`; Home `energy` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the price, load and mix panels are **planned**) |
| BI | tables in `bi/tables/energy/`; models "Power market day", "Gas storage review", "Outage list" | built |
| Pivot presets | `ENPRICE` price by hub by hour, `ENMIX` generation by area and fuel, `ENOUT` outages by fuel and type | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary (LMP, hub, day-ahead, real-time, hour ending, MW, MWh, MMBtu, Bcf, outage) | built |
| CLI | command group `energy-markets` (`cli/energy_markets_cli.py`) | built |
| Feeds and refresh scripts for EIA, ENTSO-E, AESO, IESO | | **planned** |
| Hub map, price and load time-series panels, mix stack, storage band (Elements) | | **planned** |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `EHUB`, `PWR`, `PLOAD`, `PGEN`, `GASP`, `GSTO`, `OUTG` | `EHUB EHUB-ERCOT-HB-NORTH`, `GSTO GST-Lower48-20261203` |
| Pivot words | `ENPRICE`, `ENMIX`, `ENOUT` | `ENPRICE BY HUB_ID, HOUR_ENDING` |
| CLI group (`cli:` in `module.yaml`) | `energy-markets kinds`, `lookup`, `build`, `verify` | `python tools/drishti.py energy-markets verify` |
| Rachana | no function of its own; hubs join to geography when installed | `join energy-hub to geography.country on COUNTRY_ISO2` |
| API (console proxy) | `GET /m/energy-markets/api/<kind>/{id}` to the framework's `/api/v1/views/<kind>/{id}`; no server part | `/m/energy-markets/api/energy-hub/EHUB-ERCOT-HB-NORTH` |
| GenUI / MCP tools | none of its own; the framework's generic record tools read these kinds | |

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `geography` (region joins and the hub map: without it they are off and the rest works); `market-data` (a hub's
  gas price beside the commodity curve; nothing is computed from it).

## Data sources

| Source | Gives | Terms (to be re-checked in the public-data audit) |
|---|---|---|
| Synthetic generator (`tools/gen_energy_sample.py`) | every committed test row: look-alike zone names, invented figures, fixed seed | proprietary, part of Drishti |
| US EIA Open Data (planned script) | US demand, generation, prices, gas storage, Henry Hub | public domain; free API key in `EIA_API_KEY`, never committed |
| ENTSO-E Transparency Platform (planned script) | European load, generation, day-ahead prices, outages | attribution under the platform's terms; token in `ENTSOE_TOKEN`; internal-only until confirmed |
| AESO, IESO (planned scripts) | Alberta and Ontario price, load, generation | terms to be checked; internal-only until confirmed |

No customer data. Committed volumes (all under 10,000 rows per table): 9 hubs; 14 days of hourly prices (4,704 rows), load (2,352) and
generation mix for four areas (8,064); gas price 20; storage 156 (26 weeks, 6 regions); outages 296. Details:
[docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. Real feeds, when built, are off until a site supplies each
source's key in its `secrets.env`. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`;
generated content: `python modules/energy-markets/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written, kept in step with the build |
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Real-source refresh scripts and feeds, time-series panels and map | planned |
| Conformance C1 to C14, install and run on a server, browser tests | not yet run (testing phase) |

## Landing page

`module.yaml` declares `landing: home:energy` (the Energy Home). `module energy-markets` (command line or command box) and the UI module
switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned
to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it.
