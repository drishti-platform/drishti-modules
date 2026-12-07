<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy_analytics_py: guide

> **Version 0.1.0, coded and unit-tested, not yet run on a server.** Sections say **built** or **planned**. The shipped data is computed from the synthetic
> energy_markets sample. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

- A Drishti install (`DRISHTI_HOME`) and the Python interpreter your install names. **This module installs nothing into it.**
- The module `energy_markets` installed and its data loaded into a lake: the worker reads `<lake root>/energy/<kind>`.
- The Python libraries of `python/requirements.txt` (numpy, pandas, polars, pyarrow, deltalake, scipy) and the Drishti Lake Python loader (`drishti_lake`,
  wheel 0.9.4 or later). Check them; the check changes nothing:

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
python tools/drishti.py module install --file energy_markets-0.1.0.dmod
python tools/drishti.py module install --file energy_analytics_py-0.1.0.dmod
python tools/drishti.py module list
```

The package carries its Python code in `python/`; installing it does not run anything.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, energy_analytics_py, Roles); each entitled user switches the module on. The Energy analytics lens and Home then appear.

## 4. Run it

The module's work is one command, run for one business date after the energy_markets load of that day:

```
python -m energy_analytics run --lake <lake root> --as-of 2026-12-06
python tools/drishti.py energy_analytics_py run --lake <lake root> --as-of 2026-12-06      # the same, through the CLI group
```

What it does, in order: read the energy_markets tables, compute each output, write `<kind>.2026-12-06.jsonl.gz` per kind (default folder
`<lake root>/energy_analytics_py_results/<kind>/`, or `--out`), and load each file into `<lake root>/energy_analytics_py/<kind>` with the Lake Python loader. A rerun
of a day replaces that day's rows. The lake is always an absolute folder: a bare name is refused.

Useful options: `--no-load` (JSONL only), `--only price-volatility` (repeatable), `--price-type REAL_TIME`, `--threshold 150`. Exit code 0 when every output
was written, 2 when some were skipped or empty (the table or the minimum number of observations was not there; the line says which), 1 on a failure.

**Rolling figures.** Volatility, correlation, and the month to date of duration and fit are rolling because the worker runs every business day: each day adds
a row set. A backfill is one run per past day.

**Without a lake of your own.** To look at the output without loading anything, the module ships its sample (`data/testdata/energy_analytics_py/<kind>/<kind>.<date>.jsonl.gz`);
load it into a scratch lake the way the energy_markets sample is loaded. To rebuild the sample (build-time, from a checkout of this repository):

```
python tools/generate_data.py --scratch <absolute scratch folder>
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

The limits and schedule the framework will apply are declared in `python/module-python.yaml` (section "How a pure-Python module works", below).

## 7. Screens it adds

| Screen | State |
|---|---|
| Energy analytics Home (`home:energy_analytics_py`) | built (platform panels) |
| Record page per kind | built |
| Price duration curve, correlation heat map, storage band chart | planned |

## 8. Troubleshooting

- `energy.power-price: no Delta table at <path>`: the lake root is wrong or energy_markets is not loaded there; the line names the path it looked at.
- `the Drishti Lake loader is not importable`: put the `drishti_lake` wheel on `PYTHONPATH`, or run with `--no-load` and load the JSONL later. `check` says which.
- An output is `empty`: not enough input for the day (fewer than 5 daily changes for volatility, fewer than 24 joined hours for a fit). `explain <kind>` states the minimum.
- Two outputs repeat an id across days (`PDC-`, `LPF-` carry the month): the as-of rule applies, a query for a business date gets the latest rows on or before it.
- Hub reference loaded after the day: a hub snapshot dated after the run's day is used when no earlier one exists, and `INPUTS` shows its date.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `PPROF <id>` | a hub's price profile for a day | `PPROF PPF-ERCOT-HB-NORTH-20261204-DAY_AHEAD` |
| `PVOL <id>` | a hub's rolling volatility | `PVOL PVL-ERCOT-HB-NORTH-20261206-DAY_AHEAD` |
| `HCORR <id>` | one cell of the correlation matrix | `HCORR HCR-ERCOT-HB-NORTH-PJM-WEST-20261206` |
| `PDUR <id>` | one percentile of a duration curve | `PDUR PDC-ERCOT-HB-NORTH-202612-050` |
| `MIXSH <id>` | one fuel's share of an area's day | `MIXSH MXS-ERCOT-20261206-wind` |
| `LPFIT <id>` | a hub's load-price fit | `LPFIT LPF-ERCOT-HB-NORTH-202612-DAY_AHEAD` |
| `SBAND <id>` | a region's storage against its band | `SBAND SBD-Lower48-20261203` |
| `EAMIX`, `EACORR` | pivot presets | `EACORR` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd HCORR --filter "HUB_A=EHUB-ERCOT-HB-NORTH"`,
`cmd MIXSH --filter "AREA_ID=CAISO,DELIVERY_DATE=2026-12-06"`, `cmd SBAND --filter "POSITION=NO_BAND"`.

**CLI group `energy_analytics_py`** (`cli:` in `module.yaml`):

```
python tools/drishti.py energy_analytics_py kinds
python tools/drishti.py energy_analytics_py explain price-volatility
python tools/drishti.py energy_analytics_py check
python tools/drishti.py energy_analytics_py run --lake <lake root> --as-of 2026-12-06 --only mix-share --no-load
```

**Python entry points** (the package `energy_analytics`, declared in `python/module-python.yaml`):

```
python -m energy_analytics run --lake <lake root> --as-of YYYY-MM-DD [--out DIR] [--no-load] [--only KIND] [--price-type T] [--threshold X] [--json]
python -m energy_analytics check
python -m energy_analytics explain <kind>
python -m energy_analytics kinds
```

From code: `from energy_analytics.run import run; run(lake, date(2026, 12, 6))` returns one result per kind; each analytic is also a pure function
(`volatility.compute(prices, as_of, Params())`) on a polars frame, which is how the tests drive them.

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

## How a pure-Python module works, today and from i9f

The module is a normal content-only `.dmod` (packs, contracts, Sutras, BI, lens, Home, glossary, presets, CLI) plus a Python package in `python/`. The
framework neither loads nor runs that package today: the package is a worker that an operator or a schedule starts, and everything it produces comes back
through the ordinary data path (JSONL, Lake loader, Delta, connector).

**Today, with no framework change** (diagram in words):

1. An operator, a cron entry or the CLI group starts `python -m energy_analytics run --lake <root> --as-of D`: a separate process, in the install's interpreter.
2. The worker **reads** the energy_markets Delta tables under `<root>/energy/` (polars, deltalake; read-only).
3. It **computes** (polars group-bys and joins, numpy maths, pandas calendars, scipy statistics) and writes **JSONL**: `<kind>.D.jsonl.gz`, one file per kind.
4. It **loads** each file into `<root>/energy_analytics_py/<kind>` through the Drishti Lake Python loader (replace-date).
5. The module's delta connector `energy_analytics_py_store` serves those tables; contracts, Sutras, BI tables, command words and the API proxy read them like any other kind.

The worker writes only its own tables and its own JSONL folder, never a framework file and never an energy_markets table (a test checks this).

**From i9f, when the kernel supervises a Python worker pool.** `python/module-python.yaml` declares the part the pinned `module.yaml` cannot carry (the pinned
manifest refuses unknown keys, so it lives beside it): the package, the entry points (`run`, `check`, `explain`, `kinds`), the requirement floors, the limits
(memory, time-out, workers, threads) and the schedule. The framework reads it from i9f. Then: the kernel starts and stops the worker, runs it on the declared
schedule (after the energy_markets load), enforces the limits, shows its state in Admin, and passes the lake root and business date itself; data larger than
JSONL is practical for moves as Arrow (Flight for small, mapped Arrow files for large); the module's code uses the Python SDK (API 1.0), read-only to the
framework by construction. The module's files do not change: the same package, now supervised. Dependencies stay as now: the setup check prints the
command, nothing installs automatically, no public registry for shipped dependencies.

## Landing page

`module.yaml` carries `landing: home:energy_analytics_py`. UI: pick `energy_analytics_py` in the module switcher (it lists only modules you are entitled to and have
activated). Command line or command box: `module energy_analytics_py`. If the module is not active for you, or you are not entitled, the switcher does not list it
and `module energy_analytics_py` says why. The framework reads `landing:` from i9f.
