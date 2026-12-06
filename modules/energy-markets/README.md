<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-markets

Power and gas prices, electricity load, generation mix, gas storage and plant outages, from public market operators and agencies.
The first non-finance domain with real public data, and close to the commodity audience.

> **Status: planned (documents only).** Target first version `0.1.0`. Nothing here is built.

## What it is

A set of public energy data kinds with a lens, a home and a BI model, built end to end on the same public-feed pattern as the
stock economics module. It **shows what operators publish**: it does not forecast prices or load and it does not price anything.
Where a market publishes its own forecast (day-ahead load forecast, day-ahead price), that is data like any other.

## What it contributes

| Part | Content |
|---|---|
| Pack and kinds | pack `energy-markets`, domain `energy`: `energy-hub`, `power-price`, `power-load`, `generation-mix`, `gas-price`, `gas-storage`, `outage` |
| Mnemonics (planned) | `EHUB`, `PWR`, `LOAD`, `GEN`, `GAS`, `GST`, `OUT` |
| Lenses and homes | the Energy lens; an Energy home: today's prices by hub, load against the day-ahead forecast, generation mix, storage against the five-year range, outages |
| Feeds | one per source (EIA, ENTSO-E, AESO, IESO) with its refresh script |
| BI models and reports | model "power market day" (price, load, mix by hub and hour); reports: daily market summary, weekly storage review, outage list |
| Engines | none |
| Console parts | hub map (Elements map bound through geography), price/load time-series panels, mix stack, storage gauge-and-band |
| Pivot presets | price by hub by hour; generation by fuel by area; outages by fuel and type |
| Knowledge | glossary (LMP, hub, day-ahead, real-time, load, MW, MWh, MMBtu, Bcf, planned and forced outage) |

## Dependencies

- **Framework:** pinned SDK, delta connector, feeds, Elements (charts, maps), live tables for the latest-hour view.
- **Required modules:** none.
- **Optional modules:** `geography` (maps and region keys: without it the hub map and region joins are off, the rest works);
  `market-data` (a hub's gas price can be shown beside the commodity curve; nothing is computed from it).

## Data sources

| Source | Gives | Terms (to be re-checked in the public-data audit) |
|---|---|---|
| US Energy Information Administration (EIA) Open Data | US hourly demand, generation by fuel, wholesale price series, weekly gas storage, Henry Hub spot | US government work, public domain; free API key (kept outside the repository) |
| ENTSO-E Transparency Platform | European load, generation by type, day-ahead prices, outages | free reuse with attribution under the platform's terms; free security token |
| AESO (Alberta) | pool price, load, generation by fuel | the AESO's published terms of use; to be checked before commit |
| IESO (Ontario) | HOEP/price, demand, generation by fuel | IESO open data licence; to be checked before commit |

All sources are public. Anything whose terms are unclear at audit time is **internal-only** (demo machine, off in shipped bundles).
No customer data. Synthetic test data only fills gaps where a real source needs a secret key (see the DATA_GUIDE).
Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install

Installed by administrators into an application or the Shell from a catalogue release; activated per user. Feeds are off until a
site supplies each source's key in its `secrets.env` (never committed). See [docs/GUIDE.md](docs/GUIDE.md).

## Status

| Item | State |
|---|---|
| README, GUIDE, DATA_GUIDE | written (planned design) |
| Pack, contracts, test data, feeds, lens | not started; second in build order (after `geography`) |

## Landing page (planned; framework support comes in i9f)

`module.yaml` declares a `landing:` entry: the Sutra, route or Home that opens first for this module. Here: `landing: home:energy   # the Energy home`.
`module energy-markets` (command line or the console's command box) and the UI module switcher open it. Both respect per-user activation and
entitlements: a user who has not activated the module, or is not entitled to it, is told so and nothing opens.
