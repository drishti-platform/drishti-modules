---
module: sa_ccr_py
title: SA-CCR
domain: sa_ccr_py
version: 0.1.2
summary: "SA-CCR exposure at default per netting set under OSFI CAR Chapter 7, written entirely in Python; also the supervisory scale of Banking's exposure what-if and pre-deal proxy"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# SA-CCR (`sa_ccr_py`)

The standardised approach for counterparty credit risk under OSFI's Capital Adequacy Requirements Guideline, Chapter 7, with the Basel
Framework CRE52 as reference. For each derivative netting set, the module computes:

```
EAD = 1.4 × (RC + PFE)
```

It covers:

- the replacement cost, margined and unmargined, with threshold, MTA and NICA;
- the PFE multiplier;
- the add-ons for interest rate, FX, credit, equity and commodity, with the supervisory factors, correlations, option volatilities,
  supervisory delta and maturity factor;
- the margined set's cap at its unmargined EAD.

The module is written entirely in Python, with no Java. Its engine `sa-ccr` runs on the engine host through the Python worker shell. The
module id is `sa_ccr_py` and the Python package is `sa_ccr`. Nothing is priced here: the trades' mark-to-market, the collateral and the
classification are supplied.

> **Version `0.1.2`.** Built and included:
>
> - the maths (standard library only) and the parameter file, with an OSFI paragraph on every value;
> - the engine with six outputs;
> - the three kinds with contracts and Sutras, and the bank's own supplied SA-CCR figures (`sa-ccr`) beside the module's;
> - the page (Capital, Playground, Explain, Files);
> - the seeded sample data, the command line, and the guide, data guide and tutorial;
> - the scale behind Banking's exposure what-if and pre-deal proxy.

## What it computes

| Engine | Kind it writes | Reads | Method |
|---|---|---|---|
| `SaCcr` (`sa-ccr`) | `saccr-ead` | `saccr-trades`, `saccr-netting-sets` | RC, the add-ons by asset class and hedging set, the multiplier, PFE and EAD of every netting set (Ch.7 para 93-162) |

The engine's other outputs are:

- `saccr-explain`: one netting set step by step;
- `saccr-book`, `saccr-demo-book` and `saccr-playground`: the Playground (the rows to edit, and their figures);
- `saccr-proxy`: the supervisory scale `SF × d × |δ|` of a candidate trade, which Banking's exposure what-if and pre-deal check ask by
  engine id.

`docs/GUIDE.md` sets out every step with its formula, parameter and paragraph, with a worked example per asset class, unmargined and margined.

## Data structures

Two input kinds are supplied by the site. One kind is written by the engine. A fourth, optional, holds the bank's own SA-CCR figures when a
site supplies them. Every field, its type, unit and validation, and the refusal code of each problem are in `docs/DATA_GUIDE.md`.

| Kind | Word | Key | Grain | Main fields |
|---|---|---|---|---|
| `saccr-netting-sets` | `CCRNS` | `NETTING_SET_ID` | one netting set a day | `COUNTERPARTY_ID`, `MARGINED`, `CLEARED`, `THRESHOLD`, `MTA`, `NICA`, `VM_HELD`, `MPOR_DAYS`, `MARGIN_FREQUENCY_DAYS`, `DISPUTES`, `ILLIQUID_COLLATERAL` |
| `saccr-trades` | `CCRTR` | `TRADE_ID` | one trade a day | `NETTING_SET_ID`, `COUNTERPARTY_ID`, `ASSET_CLASS`, `HEDGING_SET`, `SUBCLASS`, `REFERENCE`, `IS_INDEX`, `TRANSACTION_TYPE`, `DIRECTION`, `NOTIONAL`, `START_YEARS`, `END_YEARS`, `MATURITY_YEARS`, `EXERCISE_YEARS`, `OPTION_TYPE`, `BOUGHT_SOLD`, `STRIKE`, `UNDERLYING_PRICE`, `SHIFT`, `ATTACHMENT`, `DETACHMENT`, `MTM` |
| `saccr-ead` | `SACCR` | `ROW_ID` | one row per level a day | `LEVEL` (TOTAL, ASSET_CLASS, COUNTERPARTY, NETTING_SET, HEDGING_SET), `RC`, `ADDON`, `MULTIPLIER`, `PFE`, `EAD`, `EAD_UNMARGINED`, `CAPPED`, `MPOR`, `PARAMS_VERSION` |
| `sa-ccr` | `CCRSUP` | `CALC_ID` | one supplied calculation of a netting set a day | `NETTING_SET`, `REPLACEMENT_COST`, `ADD_ON`, `MULTIPLIER`, `EAD`, `RWA`, `ADD_ONS`, `HEDGING_SETS`, `ALPHA` |

Amounts are in the reporting currency; times are in years from the business date. The BI table `saccr_ead`, with the pivot preset `SACCRB`,
reads the output.

`SACCR` is this module's word alone: the SA-CCR page of a netting set shows the module's figure and, when the bank supplies its own figure
for that netting set, the supplied one and the difference. The supplied figures (`sa-ccr`) were Banking's kind; they moved here with their
contract. Their table is unchanged, `credit.sa-ccr` of the lake `demo` (`<data folder>/delta/demo/credit/sa-ccr`), so a site's figures load
the same way and read the same; `CCRSUP <id>` opens one.

## The page

`CCRPLAY` (menu SA-CCR, route `/m/sa_ccr_py/capital`) opens the page. It is built for a phone first and has four tabs:

- **Capital:** the day's EAD with RC, PFE and the number of netting sets; the add-ons by asset class; the largest netting sets.
- **Explain:** one netting set step by step, each formula with its paragraph; its interest rate hedging sets.
- **Playground:** 1 to 50 trades computed again on the server, with three what-if parameters.
- **Files:** the records with their CSV, JSON Lines and PDF.

`docs/TUTORIAL.md` walks through it with the UI, the command line and the YAML at each step.

## Install

The module ships as one package, `sa_ccr_py-0.1.2.dmod`. It holds the Python package, the engine's descriptor and settings, the contracts, the
Sutras, the page and the sample data. It needs no Java, no pom and no Maven step, and nothing goes into `lib/engines`.

1. **Make the package** (from a Drishti install or checkout, with the modules folder beside it):
   `java -jar lib/drishti-server-*-exec.jar module pack <modules>/sa_ccr_py --out dist`
2. **Install it:**
   `java -jar lib/drishti-server-*-exec.jar module install dist --into <modules folder>`, then restart the server. On an application, also add
   `sa_ccr_py` to the distribution's `modules:`.
3. **Switch it on.** An administrator switches the module on under Admin, Modules. When it is off, its page, kinds and engine are not
   served, and Banking's `addon` what-if and pre-deal proxy say in words that the module is needed.
4. **Load the sample data** (optional) into the module's lake (by default `<data folder>/delta/sa_ccr_py`):
   `python tools/drishti.py sa_ccr_py build --lake <data folder>/delta/sa_ccr_py`. From a drishti-modules checkout beside the framework, the
   command group is found through the modules folder, named with the settings:
   ```
   printf "drishti.home=$PWD\n" > modules-here.ini
   DRISHTI_MODULES_HOME=<drishti-modules>/modules python tools/drishti.py --settings modules-here.ini sa_ccr_py verify
   ```
   `DRISHTI_MODULES_HOME` names the folder that holds the modules (`<drishti-modules>/modules`, not the repository root), and a folder
   outside the framework is read only when a settings file is named.
   Your own data goes in the same two input kinds (the data guide). The sample's supplied figures load into the lake `demo`, where a site's
   own have always gone: `python tools/drishti.py sa_ccr_py build --lake <data folder>/delta/demo --only sa-ccr`.

**Reading inputs.** The engines read their inputs through the worker SDK's `inputs.columns(..)`, the one reader of the platform.

**Pins and certificate.** The module needs a server whose kernel API is 1.2 or later and below 2 (`kernel: ">=1.2 <2.0"` in
`module.yaml`). It is built against the SDK named in `sdk.pin`. The server hosts the engine the package names, checked against the digest of
its Python code. `java -jar lib/drishti-server-*-exec.jar module kit dist/sa_ccr_py-0.1.2.dmod --cases modules/sa_ccr_py/tests/kit` runs the
engine kit on the package over a real worker; a site that requires certified engines keeps that run's certificate beside the package.

**Settings.** The engine's settings are in `engines/sa-ccr.yaml`; a site's `config/engines/sa-ccr.yaml` sits above them. A request's
`parameters-file` option names another parameter file in the same form as `python/sa_ccr/saccr-parameters.yaml`.

## Access rules

The engine reads its inputs as the person who asks, so row rules and column masks hold on every way out:

- the page;
- the JSON API;
- the CSV, JSON Lines and PDF files;
- the explanation handed to Ask.

A role whose rule shows some counterparties sees their netting sets, trades and EAD only. A record of another counterparty is answered as
one that does not exist. A role that may not open `saccr-trades` is refused. The module's server test (`tests/test_sa_ccr_py_server.py`)
proves each cell of the access grid for SA-CCR.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CCRPLAY`, `CCRNS`, `CCRTR`, `SACCR`, `CCRSUP` |
| Pivot words | `SACCRB` |
| CLI group | `python tools/drishti.py sa_ccr_py <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `POST /m/sa_ccr_py/api/sa-ccr/output` |
| API | `GET /m/sa_ccr_py/api/sa-ccr/outputs/{output}` |
| Engines | `SaCcr` |

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `SaCcr` | `SACCR` | `saccr-ead` | `saccr-trades`, `saccr-netting-sets` | SA-CCR exposure at default (OSFI CAR Ch.7 para 93-162) of the supplied trades and margin terms, per netting set, asset class and hedging set. | `SaCcr('FX forward EURUSD 10,000,000, 1 year, unmargined, MTM 0') = 560000` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md). Without a server, run from `modules/sa_ccr_py/python`:
`python -m sa_ccr kinds|ead|explain|playground|proxy`.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), the delta connector, Elements, and the engine host with the Python worker shell.
- **Required modules:** none; the two input kinds are supplied by the site. Banking's exposure what-if and pre-deal proxy use this module
  when it is present; Banking does not need it to build or start.
- **Python libraries:** the standard library. The parameter file is read with PyYAML and the tables with pyarrow, both of which the worker
  already has.

## Data sources

The parameters are those of OSFI Capital Adequacy Requirements Guideline, Chapter 7 (a public guideline), each cited by paragraph, with the
Basel Framework CRE52 beside them. The tests also check the Basel Committee's worked examples (BCBS 279, Annex 4).

The committed test data is synthetic (`tools/generate_data.py`, seed 13): 300 netting sets of 120 counterparties and about 3,000 trades a
day, for 2026-12-16 to 2026-12-18.

## Known limitations

- Securities financing transactions and the central-counterparty default fund are outside the module.
- Collateral is supplied after haircuts; the supervisory haircuts are not applied.
- The trades' SA-CCR classification is supplied, not mapped from product types.
- The EAD is the answer; risk weights and RWA belong to the bank's capital engine.
- The supplied figures are compared on EAD, replacement cost and add-on for the same netting set id only; the module does not map another
  system's netting set ids to its own.
- Supplied ids must begin `SACCR-` and a letter: an id with a digit after `SACCR-` is taken for one of the module's computed rows.
- The Playground holds at most 50 trades.
- Each input table must hold every column of its kind; an optional column may be empty on a row (the data guide).

## Documents

- [docs/GUIDE.md](docs/GUIDE.md): the method step by step, worked examples, the page, the engine.
- [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md): every field and refusal code.
- [docs/TUTORIAL.md](docs/TUTORIAL.md): step by step with the UI, the command line and the YAML.

## Changes

| Version | What changed |
|---|---|
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The playground declares the measures it explains. A release holds the sample data for its last 10 business days. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version: the EAD of every netting set under OSFI CAR Chapter 7 (RC margined and unmargined, the multiplier, the add-ons of the five asset classes, the cap at the unmargined EAD); the parameter file with every paragraph; the page (Capital, Playground, Explain, Files); the engine `sa-ccr` with no Java; the command line; the sample data; the scale behind Banking's exposure what-if and pre-deal proxy. The word `SACCR` and the supplied figures (`sa-ccr`, its contract, word `CCRSUP`) are this module's: the SA-CCR page sets a supplied figure beside the module's, with the difference. |
