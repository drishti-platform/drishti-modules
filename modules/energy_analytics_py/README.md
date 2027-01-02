---
module: energy_analytics_py
title: Energy analytics
domain: energy
version: 0.3.1
summary: Statistics on the energy_markets tables (profile, volatility, correlation, duration, mix, load fit, storage band), written entirely in Python
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_analytics_py

Statistics on the power and gas data of the `energy_markets` module: price profile, volatility, hub correlation, price duration curve, generation mix
share, load-price fit and the gas storage band. **The first Drishti module written entirely in Python**: the package is content plus a Python worker, and
the framework needs no change to run it today.
The module id is `energy_analytics_py` (the `-py` suffix marks a pure-Python module); the Python package is `energy_analytics`.

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**.

## The worker package

The engines import the contract from `drishti_engine_python.contract` (`Engine`, `Result`, `ComputeError`), the one Python worker package the host
starts; outside a worker (tests, the CLI) the same names are small stand-ins. Each engine returns its rows as a `pyarrow.Table` with explicit
types (`string`, `int64`, `float64`, `bool`), built by `table_of`; pyarrow is required in the worker's interpreter, beside the libraries
`python.host-requires` names.

## The engines on the worker shell

The seven analytics are **engines** of the platform's one engine host, with **no Java**: `module.yaml` names each one with its class (`engines.python`), and the
shell (`engines-worker`) runs the Python classes of `energy_analytics.engines` as they are. The engines are hosted while the module is on; each one's descriptor is
`engines/descriptors/<id>.engine.yaml` and its settings `engines/<id>.yaml` (a site's `config/engines/<id>.yaml` sits above them). Both are written by `python modules/energy_analytics_py/tools/refresh_engines.py` from the Python package and the kind contracts
(`--check` fails when it is stale; a test runs it). The engines hand the host the columns of their contract in order, with the host's carriers (dates as
ISO text). `module kit` runs the engine kit on the module or its package over a real worker (cases in `tests/kit/`): the price-profile engine answers a
hand-worked day of hourly prices 1 to 24 (mean 12.5, on-peak 14.5, off-peak 8.5). The `python:` section of `module.yaml` keeps the version, the package path and
`host-requires`. The module has no pom: the server's own `module pack` packs it, and it needs a server whose
kernel API is 1.1 or later.

## What it is

Every figure is a **statistic of supplied data**: a mean, a percentile, a standard deviation, a correlation, a straight-line fit. It does not price, forecast
or learn, and each row says how it was computed (`METHOD`) and from what (`INPUTS`: the tables, price type, dates and row counts).

## What it contributes

| Part | Content | State |
|---|---|---|
| Python engines | package `python/energy_analytics` (polars, numpy, pandas, scipy), seven engines on the engine host's worker shell; `python -m energy_analytics check\|explain\|kinds` | built |
| Python manifest part | `python:` of `module.yaml`: version, path, `host-requires` (numpy, pandas, polars, scipy); `engines.python` names each engine with its class; `resources.memory-mb` | built |
| Pack and kinds | pack `energy_analytics_py`, domain `energy_analytics_py`: `price-profile`, `price-volatility`, `hub-correlation`, `price-duration`, `mix-share`, `load-price-fit`, `storage-band` | built |
| Contracts and Sutras | one contract and one record page per kind | built |
| Mnemonics | `PPROF`, `PVOL`, `HCORR`, `PDUR`, `MIXSH`, `LPFIT`, `SBAND` | built |
| Lake | the named lake form `lakes/energy_analytics_py.yaml`; the delta connector `energy_analytics_py_store` | built |
| Sample | the module's own output for 2, 3 and 4 December 2026 (`data/testdata/energy_analytics_py/`), made by `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/energy_analytics_py.yaml`; Home `energy_analytics_py` | built (platform panels) |
| BI | seven tables and four models in `tables/energy_analytics_py/`: "Price statistics", "Hub correlation matrix", "Mix and fit", "Storage position" | built |
| Pivot presets | `EAMIX` mix share by area and fuel, `EACORR` hub correlation matrix | built (pivot source names confirmed at install) |
| CLI | command group `energy_analytics_py` (`kinds`, `explain`, `check`, `run`) | built |
| Tests | `tests/` (pytest): hand-worked numbers, envelope, the frames path against the shipped golden | built |
| Charts (duration curve, correlation heat map, storage band) | | **planned** |

## Which library does what

| Library | Used for |
|---|---|
| polars | group-bys and joins: profile, mix share, the load-price join, every daily average |
| numpy | the maths: log changes and standard deviation, percentiles, common-day counts |
| pandas | calendar work: daily calendar, days side by side, ISO weeks |
| scipy | statistics: `scipy.stats.linregress` |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `PPROF`, `PVOL`, `HCORR`, `PDUR`, `MIXSH`, `LPFIT`, `SBAND` |
| Pivot words | `EAMIX`, `EACORR` |
| CLI group | `python tools/drishti.py energy_analytics_py <command>`: `kinds`, `explain`, `check`, `build` |
| API | `GET /m/energy_analytics_py/api/<kind>/{id}` |
| Engines | `PriceProfile`, `PriceVolatility`, `HubCorrelation`, `PriceDuration`, `MixShare`, `LoadPriceFit`, `StorageBand` |

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `PriceProfile` | `PPROF` | `price-profile` | `power-price`, `energy-hub` | Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold. | `PriceProfile('hourly prices 1 to 24 on 2026-12-02') = 12.5` |
| `PriceVolatility` | `PVOL` | `price-volatility` | `power-price` | Per hub: the rolling annualised volatility of the daily log changes of the daily average price. | `PriceVolatility('daily average prices 100, 105, 110.25') = 0.0` |
| `HubCorrelation` | `HCORR` | `hub-correlation` | `power-price` | The pairwise Pearson correlation of the hubs' daily average prices over a window. | `HubCorrelation('hub A daily 10, 12, 11, 15, 14, 18', 'hub C the negatives') = -1.0` |
| `PriceDuration` | `PDUR` | `price-duration` | `power-price` | Per hub and month: the price duration curve at percentiles 0 to 100 and the share of hours at or above each level. | `PriceDuration('hourly prices 0 to 24', 95) = 22.8` |
| `MixShare` | `MIXSH` | `mix-share` | `generation-mix`, `energy-hub` | Per operator area and day: each fuel's share of the generation and the area's low-carbon share. | `MixShare('wind 300, gas 800, storage -200 MWh', 'wind') = 33.3333` |
| `LoadPriceFit` | `LPFIT` | `load-price-fit` | `power-price`, `power-load`, `energy-hub` | Per hub and month: the straight-line fit of the hourly price on the hourly load of the hub's area. | `LoadPriceFit('price = 0.01 * load + 5') = 0.01` |
| `StorageBand` | `SBAND` | `storage-band` | `gas-storage` | The latest weekly gas storage of each region against the min, max and average of earlier years for the same week. | `StorageBand('1000 Bcf against earlier years 900 and 1100') = 'WITHIN'` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements; the engine host (`drishti-engines`) and its Python worker shell, which write the produced kinds.
- **Required module:** `energy_markets` (the five tables it reads: `energy-hub`, `power-price`, `power-load`, `generation-mix`, `gas-storage`).
- **Python libraries:** numpy, pandas, polars, scipy, as `python.host-requires` in `module.yaml`, in the node's own Python. Never installed by the module or the kernel:
  `python -m energy_analytics check` prints what is missing and the command to run yourself.

## Data sources

Nothing is fetched. The worker reads the energy_markets tables of your lake; the module's sample is computed from the synthetic energy_markets sample,
so its figures describe invented prices. Real inputs carry the terms of their sources (see the energy_markets README).

## Changes

| Version | What changed |
|---|---|
| 0.3.2 | The shipped sample is computed from the energy_markets sample that ends on Friday 2026-12-04. |
| 0.3.1 | The sample is dated on the business days 2, 3 and 4 December 2026: records dated on a weekend did not open as of the business day. |
| 0.3.0 | A build command loads the seven outputs from the module's own test data, as the other modules do. |
| 0.2.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. Its public reference tables declare `rows: open`, so a person a row rule limits on the kind still sees them. |
| 0.2.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The engines and their outputs are unchanged (engine version 0.2.0). |
