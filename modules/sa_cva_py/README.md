---
module: sa_cva_py
title: SA-CVA sample
domain: sa_cva_py
version: 0.1.1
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

> **Status: SAMPLE, version `0.1.1`.** Built: the maths (standard library only), the parameter table with an OSFI paragraph on every value, two engines, four kinds with
> contracts and Sutras, the SA-CVA Playground, the seeded sample data, the command line, the engine JAR build and its kit run. On a server the module's engine JAR
> is hosted from the module's `engines/` folder and the engines read `cva-sensitivities` and `cva-exposures` from the module's lake.

## What it computes

| Engine | Kind it writes | Reads | Method |
|---|---|---|---|
| `SaCva` | `sacva-capital` | `cva-sensitivities` | weighted sensitivities, bucket capital K_b and S_b, cross-bucket aggregation, the sum of the risk classes (para 43-54) |
| `BaCva` | `bacva-capital` | `cva-exposures` | stand-alone CVA of each counterparty and the reduced capital (para 15-16) |

**The SA-CVA Playground** (`CVAPLAY`): edit a book of 1 to 50 sensitivities and hedges and see its SA-CVA capital computed again on the server, bucket by
bucket, with the cap, the hedge term, each class's waterfall, every parameter with its OSFI paragraph, four what-if parameters, the reduced BA-CVA beside it and an
Explain tab that walks one bucket through the five steps. It opens with the demo book (`packs/sa_cva_py/config/playground-book.yaml`); the engines' outputs
`sacva-playground` and `bacva-playground` compute it. See `docs/GUIDE.md` section 3 and `docs/TUTORIAL.md`.

Risk classes in the sample: interest rate (delta, vega), FX (delta, vega) and counterparty credit spread (delta). The ones left out, and why, are listed at the foot of
`packs/sa_cva_py/config/sacva-parameters.yaml`. Every parameter there cites its OSFI paragraph; where OSFI differs from the Basel text OSFI is followed (the multiplier
m_CVA is 1). Nothing is priced here: the sensitivities and exposures are supplied.

## The worker package

The engines import `ComputeError`, `Engine` and `Result` from `drishti_engine_python.contract`, the one Python worker package the host lays beside your code; outside
the worker (the tests, the command line) the module falls back to plain stand-ins, so `python -m sa_cva capital --day 2026-12-04` needs nothing installed.

## How it ships

`engines/sa_cva_py/` builds **one engine JAR** (`sa_cva_py-engines`; `module.yaml` names it in `engines: {jars: [sa_cva_py.jar]}`, the build copies it to `engines/sa_cva_py.jar` for a run from source): two descriptors, two generated one-line classes (`class SaCvaEngine extends WorkerEngine`), the package
`sa_cva` under `engine-code/` and the parameter file and the Playground's demo book beside it. `python modules/sa_cva_py/tools/refresh_engines.py` writes everything under `engines/` and `engines/sa_cva_py/` except the Maven files
and the kit cases from the package and the contracts (`--check` fails when it is stale). `mvn -f modules/sa_cva_py/engines/sa_cva_py/pom.xml verify` runs the engine kit on the packaged JAR
over a real worker. Install on a server: the `.dmod` alone (`java -jar lib/drishti-server-*-exec.jar module install <folder of the .dmod> --into <modules folder>`, then a
restart; on an application, also its id in the distribution's `modules:`). The package carries the engine JAR and each engine's settings (`engines/<id>.yaml`), so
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
a public guideline, each cited by paragraph in `packs/sa_cva_py/config/sacva-parameters.yaml`.
