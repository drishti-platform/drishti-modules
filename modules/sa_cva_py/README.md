---
module: sa_cva_py
title: SA-CVA sample
domain: sa_cva_py
version: 0.2.4
summary: "SAMPLE: SA-CVA and reduced BA-CVA capital under OSFI CAR 2027 Chapter 8, written entirely in Python and the template for new ones"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# sa_cva_py (SAMPLE)

**SAMPLE module.** SA-CVA and reduced BA-CVA capital under OSFI CAR 2027 Chapter 8, written entirely in Python on the platform's worker shell. It is built to be
**copied**: `python tools/modgen.py new --from sa_cva_py --id <your_module>` makes a new module with its own ids, engine and package that passes the layout and
conformance checks on the first run. The data is synthetic and the module is not advice; a bank's own sensitivities, exposure model and OSFI approval are what a
real figure needs. The module id is `sa_cva_py` (the `-py` suffix marks a pure-Python module); the Python package is `sa_cva`.

> **Status: SAMPLE, version `0.2.4`.** Built: the maths (standard library only), the parameter table with an OSFI paragraph on every value, two engines, four kinds with
> contracts and Sutras, the SA-CVA Playground, the seeded sample data, the command line and the engine kit run. The module has no Java: on a server its two engines are named in
> `module.yaml` (`engines.python`) and hosted from the package, and they read `cva-sensitivities` and `cva-exposures` from the module's lake.
> The engines read their inputs through the worker SDK's `inputs.columns(..)`; a hot date is read in place when the caller sees every row and field.

## What it computes

| Engine | Kind it writes | Reads | Method |
|---|---|---|---|
| `SaCva` | `sacva-capital` | `cva-sensitivities` | weighted sensitivities, bucket capital K_b and S_b, cross-bucket aggregation, the sum of the risk classes (para 43-54) |
| `BaCva` | `bacva-capital` | `cva-exposures` | stand-alone CVA of each counterparty and the reduced capital (para 15-16) |

**The SA-CVA Playground** (`CVAPLAY`): edit a book of 1 to 50 sensitivities and hedges and see its SA-CVA capital computed again on the server, bucket by
bucket, with the cap, the hedge term, each class's waterfall, every parameter with its OSFI paragraph, four what-if parameters, the reduced BA-CVA beside it and an
Explain tab that walks one bucket through the five steps. It opens with the demo book (`python/sa_cva/playground-book.yaml`); the engines' outputs
`sacva-playground` and `bacva-playground` compute it. See `docs/GUIDE.md` section 3 and `docs/TUTORIAL.md`.

Risk classes in the sample: interest rate (delta, vega), FX (delta, vega) and counterparty credit spread (delta). The ones left out, and why, are listed at the foot of
`python/sa_cva/sacva-parameters.yaml`. Every parameter there cites its OSFI paragraph; where OSFI differs from the Basel text OSFI is followed (the multiplier
m_CVA is 1). Nothing is priced here: the sensitivities and exposures are supplied.

## The worker package

The engines import `ComputeError`, `Engine` and `Result` from `drishti_engine_python.contract`, the one Python worker package the host lays beside your code; outside
the worker (the tests, the command line) the module falls back to plain stand-ins, so `python -m sa_cva capital --day 2026-12-04` needs nothing installed.

## How it ships

**No Java, no pom, no Maven step.** `module.yaml` names each engine with its class (`engines: {python: [{id: sa-cva-sacva, entry: "sa_cva.engines:SaCva"}, {id: sa-cva-bacva, entry: "sa_cva.engines:BaCva"}]}`);
the package `sa_cva` carries the parameter file and the Playground's demo book. `python modules/sa_cva_py/tools/refresh_engines.py` writes each engine's descriptor
(`engines/descriptors/<id>.engine.yaml`) and settings (`engines/<id>.yaml`) from the package and the contracts (`--check` fails when it is stale).
`java -jar lib/drishti-server-*-exec.jar module pack modules/sa_cva_py --out dist` packs it, and `module kit dist/sa_cva_py-0.2.4.dmod --cases modules/sa_cva_py/tests/kit`
runs the engine kit on the package over a real worker. The module needs a server whose kernel API is 1.2 or later (`kernel: ">=1.2 <2.0"`). Install on a server: the `.dmod` alone (`java -jar lib/drishti-server-*-exec.jar module install <folder of the .dmod> --into <modules folder>`, then a
restart; on an application, also its id in the distribution's `modules:`). The package carries the Python package and each engine's descriptor and settings (`engines/<id>.yaml`), so
nothing goes to `lib/engines` and no site file is needed; a site that wants other settings puts its own `config/engines/sa-cva-sacva.yaml` or
`config/engines/sa-cva-bacva.yaml` above them. The sample data goes to the module's lake, by default `<data folder>/delta/sa_cva_py` (no `[lake.sa_cva_py]` section):
`python tools/drishti.py sa_cva_py build --lake <data folder>/delta/sa_cva_py`, then the engines compute each day's capital.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `CVAPLAY`, `CVASN`, `CVAEX`, `SACVA`, `BACVA` |
| Pivot words | `SACVB` |
| CLI group | `python tools/drishti.py sa_cva_py <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `POST /m/sa_cva_py/api/sa-cva-sacva/output` |
| API | `POST /m/sa_cva_py/api/sa-cva-bacva/output` |
| API | `GET /m/sa_cva_py/api/sa-cva-sacva/outputs/{output}` |
| API | `GET /m/sa_cva_py/api/sa-cva-bacva/outputs/{output}` |
| Engines | `SaCva`, `BaCva` |

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `SaCva` | `SACVA` | `sacva-capital` | `cva-sensitivities` | SA-CVA capital (OSFI CAR 2027 Ch.8 para 43-54) of the supplied sensitivities, per risk class, bucket and factor. | `SaCva('IR delta, USD 5Y, sensitivity 1000, risk weight 0.74%') = 7.4` |
| `BaCva` | `BACVA` | `bacva-capital` | `cva-exposures` | Reduced BA-CVA capital (OSFI CAR 2027 Ch.8 para 15-16) of the supplied netting-set exposures. | `BaCva('sovereign IG, EAD 1,000,000, maturity 1 year') = 2264.35` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section. Without a server: `python -m sa_cva kinds|capital|explain`, run from
`modules/sa_cva_py/python`.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements, and the engine host with the worker shell (`drishti-engines`, module `engines-worker`).
- **Required modules:** none; the two input kinds are supplied by the site.
- **Python libraries:** none beyond the standard library; the parameter file is read with PyYAML and the tables with pyarrow, both of which the worker package already needs.

## Data sources

The committed test data is synthetic (`tools/generate_data.py`, seed 12). The parameters are those of OSFI Capital Adequacy Requirements Guideline, Chapter 8, 2027 edition,
a public guideline, each cited by paragraph in `python/sa_cva/sacva-parameters.yaml`.

## Changes

| Version | What changed |
|---|---|
| 0.2.4 | The sample is dated on the business days 2, 3 and 4 December 2026: records dated on a weekend did not open as of the business day. |
| 0.2.3 | The server proof loads the sample with the promoted columns. |
| 0.2.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The playground declares the measures it explains. A release holds the sample data for its last 10 business days. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.2.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The module loads beside other modules again: `BACVA` no longer links `COUNTERPARTY_ID` to the exposures (a field another module also links); and the command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.2.0 | Engines named in `module.yaml` and written in Python only: no Java, no pom. |
