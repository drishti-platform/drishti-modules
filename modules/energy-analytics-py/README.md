---
module: energy-analytics-py
title: Energy analytics
domain: energy
version: 0.1.0
summary: Statistics on the energy-markets tables (profile, volatility, correlation, duration, mix, load fit, storage band), written entirely in Python
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-analytics-py

Statistics on the power and gas data of the `energy-markets` module: price profile, volatility, hub correlation, price duration curve, generation mix
share, load-price fit and the gas storage band. **The first Drishti module written entirely in Python**: the package is content plus a Python worker, and
the framework needs no change to run it today.
The module id is `energy-analytics-py` (the `-py` suffix marks a pure-Python module); the Python package is `energy_analytics`.

> **Status: built, first version `0.1.0` (coding and unit tests done; not yet run on a server).** **Built** means the file exists in this folder, parses
> and its tests pass; **planned** means designed and not built. The shipped data is computed from the **synthetic** energy-markets sample.

## What it is

Every figure is a **statistic of supplied data**: a mean, a percentile, a standard deviation, a correlation, a straight-line fit. It does not price, forecast
or learn, and each row says how it was computed (`METHOD`) and from what (`INPUTS`: the tables, price type, dates and row counts).

## What it contributes

| Part | Content | State |
|---|---|---|
| Python worker | package `python/energy_analytics` (polars, numpy, pandas, scipy); `python -m energy_analytics run\|check\|explain\|kinds` | built |
| Python manifest part | `python/module-python.yaml` (package, entry points, requirement floors, limits, schedule), `python/requirements.txt`; read by the framework from i9f | built (declared; the framework reads it from i9f) |
| Pack and kinds | pack `energy-analytics-py`, domain `energy-analytics-py`: `price-profile`, `price-volatility`, `hub-correlation`, `price-duration`, `mix-share`, `load-price-fit`, `storage-band` | built |
| Contracts and Sutras | one contract and one record page per kind | built |
| Mnemonics | `PPROF`, `PVOL`, `HCORR`, `PDUR`, `MIXSH`, `LPFIT`, `SBAND` | built |
| Lake | the named lake form `lakes/energy-analytics-py.yaml`; the delta connector `energy-analytics-py-store` | built |
| Sample | the module's own output for 4, 5 and 6 December 2026 (`data/testdata/energy-analytics-py/`), made by `tools/make_sample.py` | built |
| Lens and Home | lens `lenses/energy-analytics-py.yaml`; Home `energy-analytics-py` | built (platform panels) |
| BI | seven tables and four models in `bi/tables/energy-analytics-py/`: "Price statistics", "Hub correlation matrix", "Mix and fit", "Storage position" | built |
| Pivot presets | `EAMIX` mix share by area and fuel, `EACORR` hub correlation matrix | built (pivot source names confirmed at install) |
| CLI | command group `energy-analytics-py` (`kinds`, `explain`, `check`, `run`) | built |
| Tests | `python/tests` (pytest): hand-worked numbers, envelope, JSONL, one end-to-end run | built |
| Charts (duration curve, correlation heat map, storage band) | | **planned** |

## Which library does what

| Library | Used for |
|---|---|
| polars | group-bys and joins: profile, mix share, the load-price join, every daily average |
| numpy | the maths: log changes and standard deviation, percentiles, common-day counts |
| pandas | calendar work: daily calendar, days side by side, ISO weeks |
| scipy | statistics: `scipy.stats.linregress` |

## Commands and functions

| Surface | What | Example |
|---|---|---|
| Command-bar words | `PPROF`, `PVOL`, `HCORR`, `PDUR`, `MIXSH`, `LPFIT`, `SBAND` | `SBAND SBD-Lower48-20261203` |
| Pivot words | `EAMIX`, `EACORR` | `EACORR` |
| CLI group (`cli:` in `module.yaml`) | `energy-analytics-py kinds`, `explain`, `check`, `run` | `python tools/drishti.py energy-analytics-py run --lake <lake root> --as-of 2026-12-06` |
| Python entry points | `python -m energy_analytics run\|check\|explain\|kinds` | `python -m energy_analytics check` |
| Rachana | no function of its own | |
| API (console proxy) | `GET /m/energy-analytics-py/api/<kind>/{id}` to `/api/v1/views/<kind>/{id}`; no server part | `/m/energy-analytics-py/api/price-volatility/PVL-ERCOT-HB-NORTH-20261206-DAY_AHEAD` |
| GenUI / MCP tools | none of its own; the generic record tools read these kinds | |

Details and examples are in [docs/GUIDE.md](docs/GUIDE.md), section 9.

<!-- engines:begin (generated from the module's python/<package>/engines.py by tools/functions_doc.py; do not edit by hand) -->

| Engine | Word | Kind it writes | Reads (energy-markets tables) | What it does |
|---|---|---|---|---|
| `PriceProfile` | `PPROF` | `price-profile` | `power-price`, `energy-hub` | Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold. |
| `PriceVolatility` | `PVOL` | `price-volatility` | `power-price` | Per hub: the rolling annualised volatility of the daily log changes of the daily average price. |
| `HubCorrelation` | `HCORR` | `hub-correlation` | `power-price` | The pairwise Pearson correlation of the hubs' daily average prices over a window. |
| `PriceDuration` | `PDUR` | `price-duration` | `power-price` | Per hub and month: the price duration curve at percentiles 0 to 100 and the share of hours at or above each level. |
| `MixShare` | `MIXSH` | `mix-share` | `generation-mix`, `energy-hub` | Per operator area and day: each fuel's share of the generation and the area's low-carbon share. |
| `LoadPriceFit` | `LPFIT` | `load-price-fit` | `power-price`, `power-load`, `energy-hub` | Per hub and month: the straight-line fit of the hourly price on the hourly load of the hub's area. |
| `StorageBand` | `SBAND` | `storage-band` | `gas-storage` | The latest weekly gas storage of each region against the min, max and average of earlier years for the same week. |

<!-- engines:end -->

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements; the Drishti Lake Python loader (wheel 0.9.4 or later) to write the Delta tables.
- **Required module:** `energy-markets` (the five tables it reads: `energy-hub`, `power-price`, `power-load`, `generation-mix`, `gas-storage`).
- **Python libraries:** numpy, pandas, polars, pyarrow, deltalake, scipy, as floors in `python/requirements.txt`. Never installed by the module:
  `python -m energy_analytics check` prints what is missing and the command to run yourself.

## Data sources

Nothing is fetched. The worker reads the energy-markets tables of your lake; the module's sample is computed from the synthetic energy-markets sample,
so its figures describe invented prices. Real inputs carry the terms of their sources (see the energy-markets README).
