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

## 3. The SA-CVA Playground (built)

`CVAPLAY <GO>` (or **sa_cva_py → SA-CVA Playground**, or the first card of the module's Home) opens the Playground: a small book of 1 to 50 sensitivity rows whose
capital is computed again on the server each time the book changes. It opens with the demo book (25 rows, 8 of them hedges, five netting sets), whose one home is
`python/sa_cva/playground-book.yaml`.

| Part | What it shows |
|---|---|
| Result tiles | the SA-CVA capital, the capital without the hedge rows (and what the hedges save), the buckets capped, m_CVA, the reduced BA-CVA of the same netting sets and the SA-CVA to BA-CVA ratio |
| Positions | the grid of the book: class, type, bucket, factor, name and quality (credit spread), source (CVA or HEDGE), sensitivity; each row comes back with its risk weight and weighted sensitivity. Edit a cell, paste cells copied from Excel over the rows (Ctrl+V), add or remove a row, reset to the demo book, or load one netting set of a business date from the lake |
| Buckets | Σ WS, K_b and S_b of every bucket as bars, and a grid with K_b without the hedge term, the R term and the cap |
| Class capital | each class's waterfall: √ΣK_b², the cross-bucket term (γ), m_CVA, the class capital; and the classes adding up to the SA-CVA capital |
| Hedge | for the bucket picked: the weighted sensitivities of the CVA and of the hedges, the R term, K_b with and without it, the book's capital with and without the hedges. **Without the hedge rows** recomputes the book without them |
| BA-CVA beside it | each netting set's discount factor and weight, each counterparty's stand-alone CVA, K_reduced and the capital; EAD, maturity, sector and quality are editable |
| Parameters | every parameter the book uses, with its value and its OSFI paragraph. m_CVA, R, γ of IR and γ of FX are what-ifs: change one to see its effect; the tile and the parameter's note say a what-if is in force; **Reset the parameters** goes back to the file |
| Explain tab | for the bucket picked: 1. weight each factor, 2. K_b, 3. the cap, 4. the class, 5. the total, each with its formula filled in with the book's numbers, its paragraph and a note in words (cap active, what the hedge term adds), and the factor and pair grids beneath |

**Every number is the server's.** The page sends the book to the module's two engines (outputs `sacva-playground` and `bacva-playground`, through the module's API:
`POST /m/sa_cva_py/api/sa-cva-sacva/output` and `POST /m/sa_cva_py/api/sa-cva-bacva/output`) and draws their answer; it computes nothing itself. **Load from the lake**
asks the same engines for `sacva-book` and `bacva-book`: one netting set's sensitivities and exposure of a business date (the latest when none is given), which then
become the book in the grid. The same answer from
the command line: `python -m sa_cva playground` (the demo book), `python -m sa_cva playground --netting-set NS-003 --day 2026-12-04` (one netting set of the test data)
and `--m-cva 1.25` and the other what-ifs.

**Refusals in words.** A row the maths cannot take is refused naming its row: an unknown factor (`row 7: IR DELTA of USD: the factor '7Y' is not one of ...`), a
source other than CVA or HEDGE, a credit-spread row without its reference name, vega on the counterparty credit spread (para 46), credit-spread bucket 8
(qualified indices) and the classes this release does not compute; more than 50 rows; a what-if outside its range (m_CVA 0 to 10, R and γ 0 to 1). The figures
shown stay those of the last book computed. Credit-spread buckets 1A and 1B are one bucket (Table 7), each with its own weight.

## 4. Engines on the engine host (built)

The engines run as engines of the engine host through the worker shell, with no Java: `module.yaml` names each one with its class (`engines.python`). `refresh_engines.py`
writes the descriptors (`engines/descriptors/`) and the settings; `module kit` runs the engine kit on the module or its package (a hand-worked case: IR delta USD 5Y,
sensitivity 1000, capital 7.4). An engine's
options (worker count, timeouts, memory) are the worker-shell options in `config/engines/<id>.yaml`; the request's `parameters-file` option names another parameter file.
A server hosts the engines the package names, checked against the digest of its Python code, with the settings of `engines/<id>.yaml`; a site's
`config/engines/<id>.yaml` sits above them.

## 5. Reading from the lake

The engines read their input tables as the host hands them over from the lake: each input is read in the session over every date the table holds (`per: []`), the
engine picks the business date, and only the columns the code reads are asked for; the kinds are snapshot mode with those columns promoted. The capital outputs and the book outputs (`sacva-book`, `bacva-book`) need them;
the Playground outputs need none (`book-from` is `demo` or `given`), so a Playground of the demo book or of rows you type needs no data loaded. A netting set of
more than 50 sensitivities is refused by `sacva-book` in words: its capital is the SACVA record's.

Each input is read as the person who asks, so their row rules hold on every way out: a person whose rule shows some counterparties gets the capital, the
Playground's lake book and the pages of those counterparties only, and a record of another is answered as one that does not exist (the page and the
explanation that Ask is handed alike); the raw record, the CSV, JSONL and PDF of a record's view are refused to a limited view; a role that may not open
`cva-sensitivities` is refused on each of them.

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
| `CVAPLAY` | the SA-CVA Playground | `CVAPLAY` |
| `CVASN <id>` | one supplied sensitivity | `CVASN SNS-20261204-00001` |
| `CVAEX <id>` | one netting set's exposure | `CVAEX EXP-20261204-NS-001` |
| `SACVA <id>` | one row of the SA-CVA capital | `SACVA SACVA-20261204-TOTAL` |
| `BACVA <id>` | one row of the BA-CVA capital | `BACVA BACVA-20261204-TOTAL` |
| `SACVB` | the pivot preset: K_b and S_b by risk class and bucket | `SACVB` |

**Command line:** `python tools/drishti.py sa_cva_py kinds|lookup|build|verify` (the kernel's group, see `docs/DATA_GUIDE.md` for the kinds) and `python -m sa_cva kinds|capital|explain|playground`.
