<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# sa_cva_py: guide (SAMPLE)

> **SAMPLE, version 0.1.0.** Synthetic data; the maths follows OSFI CAR 2027 Chapter 8. Sections say **built** or **waiting**.

## 1. Look at the figures without a server (built)

```
cd modules/sa_cva_py/python
python -m sa_cva kinds
python -m sa_cva capital --day 2026-12-04
python -m sa_cva explain --day 2026-12-04 --class IR
```

`capital` prints the SA-CVA capital with each risk class and the reduced BA-CVA capital of the day, from the module's own test data (or `--data <folder>` laid out as
`<kind>/<kind>.<date>.jsonl.gz`). `explain` prints, for each bucket of a class, the weighted sensitivities (risk weight times CVA minus hedge), the correlation of every pair,
K_b and S_b with the cap marked. It is the same maths the engines run.

## 2. The method (built)

SA-CVA (para 43-54): for every factor, WS = RW x (CVA sensitivity minus hedge sensitivity); per bucket
K_b = sqrt( sum WS^2 + sum over pairs rho x WS x WS + 0.01 x sum (RW x hedge sensitivity)^2 ); S_b = the sum of WS capped to minus K_b and K_b; per risk class and
sensitivity type K = m_CVA x sqrt( sum K_b^2 + sum over bucket pairs gamma x S_b x S_c ), m_CVA = 1; the capital is the sum of the classes.
BA-CVA reduced (para 15-16): SCVA = (1/1.4) x RW x sum( M x EAD x DF ), DF = (1 - e^(-0.05 M)) / (0.05 M); K_reduced = sqrt( (0.5 sum SCVA)^2 + 0.75 sum SCVA^2 );
capital = 0.65 x K_reduced. Every sum is `math.fsum` over rows in a fixed order, so the order of the rows does not change the result.

## 3. Engines on the engine host (built, install waiting)

The engines run as engines of the engine host through the worker shell. `refresh_engines.py` writes the descriptors, the generated classes, the package index and the settings
sample; `mvn -f engines/sa_cva_py/pom.xml verify` builds the JAR and runs the engine kit on it (a hand-worked case: IR delta USD 5Y, sensitivity 1000, capital 7.4). An engine's
options (worker count, timeouts, memory) are the worker-shell options in `config/engines/<id>.yaml`; the request's `parameters-file` option names another parameter file.
Install: the JAR in `lib/engines`, the settings file in `config/engines`. The engine host's own route for a module to ship its JAR is waiting on the platform.

## 4. Reading from the lake (waiting)

The engines read their two input tables as the host hands them over. Reading them from the lake with `drishti_lake.source` waits for the source API over Flight.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `SaCva` | `SACVA` | `sacva-capital` | `cva-sensitivities` | SA-CVA capital (OSFI CAR 2027 Ch.8 para 43-54) of the supplied sensitivities, per risk class, bucket and factor. | `SaCva('IR delta, USD 5Y, sensitivity 1000, risk weight 0.74%') = 7.4` |
| `BaCva` | `BACVA` | `bacva-capital` | `cva-exposures` | Reduced BA-CVA capital (OSFI CAR 2027 Ch.8 para 15-16) of the supplied netting-set exposures. | `BaCva('sovereign IG, EAD 1,000,000, maturity 1 year') = 2264.35` |

<!-- commands:end -->

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `CVASN <id>` | one supplied sensitivity | `CVASN SNS-20261204-00001` |
| `CVAEX <id>` | one netting set's exposure | `CVAEX EXP-20261204-NS-001` |
| `SACVA <id>` | one row of the SA-CVA capital | `SACVA SACVA-20261204-TOTAL` |
| `BACVA <id>` | one row of the BA-CVA capital | `BACVA BACVA-20261204-TOTAL` |
| `SACVB` | the pivot preset: K_b and S_b by risk class and bucket | `SACVB` |

**Command line:** `python tools/drishti.py sa_cva_py kinds|lookup|build|verify` (the kernel's group, see `docs/DATA_GUIDE.md` for the kinds) and `python -m sa_cva kinds|capital|explain`.
