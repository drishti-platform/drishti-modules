<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_analytics_py: guide

> Sections say **built** or **planned**. The shipped data is computed from the synthetic
> energy_markets sample. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

- A Drishti install (`DRISHTI_HOME`) and the Python interpreter your install names (`drishti.python`). **This module installs nothing into it.**
- The module `energy_markets` installed and its data loaded: the engines read its tables through the engine host, and row rules apply to what a reader sees of the results.
- The libraries the module declares as `python.host-requires` in `module.yaml` (numpy, pandas, polars, scipy) in **that node's** Python, on every node where the
  module's `compute` part is placed. The kernel checks this when it starts the module and refuses it on a node that lacks one, with the exact `pip` command printed
  (never run). Check them yourself; the check changes nothing:

```
python -m energy_analytics check
```

It lists each library with its floor and what is installed, and when something is missing prints the install command for you to run yourself.

- A lake root in your `.ini` (the energy_markets lake works, the module writes its own folder beside it):

```ini
[lake.energy]
root = ${site.dir}/lakes/energy
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, select `energy_analytics_py`, Install (`energy_markets` first, it is required; nothing restarts).

**Command line:**

```
python tools/drishti.py module add energy_markets-0.1.1.dmod --reason "add energy_markets"
python tools/drishti.py module add energy_analytics_py-0.3.2.dmod --reason "add energy_analytics_py"
python tools/drishti.py module list
```

The package carries its Python code in `python/`; installing it does not run anything.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, energy_analytics_py, Roles); each entitled user switches the module on. The Energy analytics lens and Home then appear.

## 4. Run it

There is no command to run. The seven outputs are **engines** of the platform's engine host, running as Python classes on its worker shell: a Rachana word or a record page
that asks for `price-volatility` for a business date computes it from the energy_markets frames the host hands the engine, and the host writes the produced
kind when the engine succeeds. Each engine also refreshes when the data version of its inputs changes, and the manifest's `feeds.refresh` recomputes all seven kinds daily at 06:30. The request names the business date (`as-of`) and may set the constants (`price-type`, `threshold`, `vol-window` and the other
fields of `Params`, with hyphens). Native-library threads in the worker are capped, so one numpy call never takes every core of the node.

A request that cannot be answered is refused in words: an input the module needs was not handed over (`energy.power-load: the request has no input
'power-load'`), or the day is below the minimum number of observations (`explain <kind>` states it).

**Rolling figures.** Volatility, correlation, and the month to date of duration and fit are rolling because the engines run every business day: each day adds
a row set. A backfill is one run per past day.

**Without a lake of your own.** To look at the output without computing anything, the module ships its sample (`data/testdata/energy_analytics_py/<kind>/<kind>.<date>.jsonl.gz`).
To rebuild the sample (build-time, from a checkout of this repository, in a Python that has the host libraries):

```
python modules/energy_analytics_py/tools/generate_data.py
```

## 5. Use it

**In the UI.** Switch to the Energy analytics lens or type `module energy_analytics_py`: the Home shows table freshness, loads and what needs you. A kind opens as a
record page from its command word; every record page shows `METHOD` and `INPUTS` among its fields, so a figure explains itself. **BI:** models "Price statistics",
"Hub correlation matrix", "Mix and fit" and "Storage position"; pivot presets `EAMIX` and `EACORR`.

**Reading a figure.** Volatility is a ratio (1.5 = 150 percent a year) of daily log changes of the *daily average* price, so a synthetic sample with swinging
daily prices shows very high values. Correlation is of price *levels*. A load-price fit says how price and load moved together, not why. Storage `POSITION`
compares with the lake's own earlier years; `AGENCY_POSITION` compares with the agency's published five-year band. With less than one earlier year in the lake
the own band is empty (`NO_BAND`): the module never invents a band.

The module shows statistics on supplied data. It does not price, forecast or learn; a figure it cannot compute says which table or minimum was missing.

## 6. Configure

The constants of the maths are options of `run` and one dataclass in the package (`Params`): price type (`DAY_AHEAD`), threshold (100), on-peak hours (ending 7 to 22,
Monday to Friday, no holiday calendar), window of volatility and correlation (30 days), minimum observations (5; 24 hours for the fit), annualisation (365),
percentile step (5), band years (5), low-carbon fuels (nuclear, hydro, wind, solar). Each constant used is written into the `METHOD` of the rows it shapes.
A `[module.energy_analytics_py]` settings section arrives with the framework's module settings schema (**planned**).

The worker's memory is `resources.memory-mb` of `module.yaml`; each engine's own settings (inputs, triggers, output table, visibility) are `engines/<id>.yaml`, and a site overrides them in `config/engines/<id>.yaml` (section "How a pure-Python module works", below).

## 7. Screens it adds

| Screen | State |
|---|---|
| Energy analytics Home (`home:energy_analytics_py`) | built (platform panels) |
| Record page per kind | built |
| Price duration curve, correlation heat map, storage band chart | planned |

## 8. Troubleshooting

- `energy_analytics_py 0.2.0: this node's Python (...) lacks scipy >=1.13 ... Run: ... -m pip install ...`: the check `PY`; run the printed command yourself, then add the module again.
- `energy.power-price: the request has no input 'power-price'`: energy_markets is not loaded or not entitled to the caller; load it first.
- An output is `empty`: not enough input for the day (fewer than 5 daily changes for volatility, fewer than 24 joined hours for a fit). `explain <kind>` states the minimum.
- Two outputs repeat an id across days (`PDC-`, `LPF-` carry the month): the as-of rule applies, a query for a business date gets the latest rows on or before it.
- Hub reference loaded after the day: a hub snapshot dated after the run's day is used when no earlier one exists, and `INPUTS` shows its date.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `PPROF <id>` | a hub's price profile for a day | `PPROF PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD` |
| `PVOL <id>` | a hub's rolling volatility | `PVOL PVL-ERCOT-HB-NORTH-20261204-DAY_AHEAD` |
| `HCORR <id>` | one cell of the correlation matrix | `HCORR HCR-ERCOT-HB-NORTH-PJM-WEST-20261204` |
| `PDUR <id>` | one percentile of a duration curve | `PDUR PDC-ERCOT-HB-NORTH-202612-050` |
| `MIXSH <id>` | one fuel's share of an area's day | `MIXSH MXS-ERCOT-20261204-wind` |
| `LPFIT <id>` | a hub's load-price fit | `LPFIT LPF-ERCOT-HB-NORTH-202612-DAY_AHEAD` |
| `SBAND <id>` | a region's storage against its band | `SBAND SBD-Lower48-20261203` |
| `EAMIX`, `EACORR` | pivot presets | `EACORR` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd HCORR --filter "HUB_A=EHUB-ERCOT-HB-NORTH"`,
`cmd MIXSH --filter "AREA_ID=CAISO,DELIVERY_DATE=2026-12-04"`, `cmd SBAND --filter "POSITION=NO_BAND"`.

**CLI group `energy_analytics_py`** (`cli:` in `module.yaml`):

```
python tools/drishti.py energy_analytics_py kinds
python tools/drishti.py energy_analytics_py explain price-volatility
python tools/drishti.py energy_analytics_py check
python tools/drishti.py energy_analytics_py build --lake <lake folder>   # loads the seven outputs of the module's test data
```

**Python entry points** (the package `energy_analytics`, in `python/`; each engine class is named in `engines.python` of `module.yaml`):

```
python -m energy_analytics check
python -m energy_analytics explain <kind>
python -m energy_analytics kinds
```

From code: `from energy_analytics.run import compute_all; compute_all(frames, date(2026, 12, 6))` returns one result per kind from a dict of polars frames; each
analytic is also a pure function (`volatility.compute(prices, as_of, Params())`) on a polars frame, which is how the tests drive them.

**Rachana:** hubs join to the outputs by `HUB_ID`: `join price-volatility to energy-hub on HUB_ID`. No function of its own.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/energy_analytics_py/api/price-volatility/{id}   ->  /api/v1/views/price-volatility/{id}
GET /m/energy_analytics_py/api/<kind>/{id}             price-profile, hub-correlation, price-duration, mix-share, load-price-fit, storage-band likewise
```

**GenUI and MCP tools:** none of its own; a generic kind-reading tool pack reads these kinds by name.

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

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

## How a pure-Python module works

The module is a normal `.dmod` (packs, contracts, Sutras, BI, lens, Home, glossary, presets, CLI) plus a Python package in `python/` and **no Java**: `engines.python` of
`module.yaml` names each of the seven engines with its class. The manifest's `python:` section keeps `version` (the least Python), `path` and `host-requires`.

1. The engine host starts the seven engines while the module is on, after checking the package's Python code against its digest. Each runs in a worker of the engine shell, in the node's one Python. The worker sees the
   SDK, the module's package and the node's own site-packages (after them), with no network, a Landlock file limit and the audit hook.
2. A request, a change of the inputs' data version or the daily refresh names an engine and a business date. The host reads the energy_markets inputs (the engine's
   visibility is `row-rules`) and hands them over as Arrow frames; the engine computes (polars group-bys and joins, numpy maths, pandas calendars, scipy statistics) and
   returns the rows of its kind in the order of its contract.
3. The host writes the produced kind into the module's lake folder, only when the engine succeeded. The module opens no lake and writes no file of its own.
4. The module's delta connector `energy_analytics_py_store` serves the written tables; contracts, Sutras, BI tables, command words and the API proxy read them like any other kind.

Before it starts on a node the kernel runs one short probe of that node's Python and compares it with `python.version` and `python.host-requires`. A node that lacks
a library refuses the module (check `PY`) with the `pip install` command printed and never run; each node's digest carries the versions found, and
`drishti.py doctor` and `setup` show them per module. Dependencies stay as before: no automatic install, no virtual environment, no public registry for shipped dependencies.

## Landing page

`module.yaml` carries `landing: home:energy_analytics_py`. UI: pick `energy_analytics_py` in the module switcher (it lists only modules you are entitled to and have
activated). Command line or command box: `module energy_analytics_py`. If the module is not active for you, or you are not entitled, the switcher does not list it
and `module energy_analytics_py` says why. The framework reads `landing:` and checks it (conformance C17).
