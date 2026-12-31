<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
<!-- help
kind: tutorial
track: risk-engines
minutes: 30
level: intermediate
needs:
  modules: [sa_cva_py]
  data: [cva-sensitivities, cva-exposures]
-->
# sa_cva_py: tutorial (SAMPLE)

> Version 0.2.2. About 30 minutes. You load the module's sample data, read a day's SA-CVA capital, open the **SA-CVA Playground**, change its book and
> its parameters and watch the capital move, read the explanation step by step, and get the same figures from the command line. Each step shows what
> you do in the console, the command that does the same, and the file behind it. The data is synthetic; the method is OSFI CAR 2027 Chapter 8.

What you need: a Drishti server with the `sa_cva_py` module on, the console beside it, and a Python with the module's `python` folder on its path for
the command line. Every number below is what the module computes with `python/sa_cva/sacva-parameters.yaml` version 1.

## Step 1. Load the sample data

The module ships seeded test data (the last three dates are 2026-12-04 to 2026-12-06; a release holds its last 10 business days): 40 netting sets, their CVA sensitivities and hedges, and their
exposures. One command loads them into the module's lake and computes the capital of each day:

```bash
python3 tools/drishti.py sa_cva_py build --lake <data folder>/delta/sa_cva_py
```

The folder is the module's lake `sa_cva_py`, which has no `root:` of its own: the server reads it at `<data folder>/delta/sa_cva_py` unless a
`[lake.sa_cva_py]` section of your settings names another `root=`. Load into that same folder, or the engines answer *not found*.

The last lines name the capital written for each day (`sacva-capital 2026-12-04` to `bacva-capital 2026-12-06`). The module's lake and its tables are
declared in `lakes/sa_cva_py.yaml`:

```yaml
lake: sa_cva_py
format: delta
tables:
  sa_cva_py.cva-sensitivities:
    uri: "${lake.root}/sa_cva_py/cva-sensitivities"
    contract: "cva-sensitivities@1"
    id: SENS_ID
  sa_cva_py.cva-exposures:
    uri: "${lake.root}/sa_cva_py/cva-exposures"
    contract: "cva-exposures@1"
    id: EXPOSURE_ID
```

## Step 2. Find the module in the console

Sign in and open the menu of the module (the compass in the top bar). The **SA-CVA Playground** comes first, then a record of each kind; the module's
Home lists the same cards.

![The module's menu: the SA-CVA Playground first, then the records of each kind](img/01-menu.jpg)

Every page is also one command away: type its word in the command bar and press Enter. `CVAPLAY <GO>` opens the Playground, `SACVA <GO>` the SA-CVA
capital, `BACVA <GO>` the BA-CVA capital.

## Step 3. See a day's capital

`SACVA SACVA-20261204-TOTAL <GO>` opens the SA-CVA capital of 4 December 2026, computed over the whole bank's 40 netting sets: 403,777.14.

![The SA-CVA capital of 2026-12-04](img/02-capital.jpg)

The same from the command line, with every class and bucket:

```bash
cd modules/sa_cva_py/python
python -m sa_cva capital --day 2026-12-04
```

A bank-wide figure is the sum of hundreds of rows. To see how a capital figure is made, and how it moves when one row changes, use the Playground.

## Step 4. Open the SA-CVA Playground

`CVAPLAY <GO>` opens the Playground with the demo book: 25 sensitivity rows (8 of them hedges) across IR, FX and the counterparty credit spread (CCS),
and five netting sets. The book is sent to the module's engines on the server; the tiles are their answer:

| Tile | Demo book |
|---|---|
| SA-CVA capital | 59,698.15 |
| Without the hedges | 93,987.46: the hedges save 34,289.31 (36.5 percent) |
| Buckets capped | 4 of 9 |
| m_CVA | 1 |
| BA-CVA (reduced) | 124,201.86: the SA-CVA is 0.48 of it |

![The Playground with the demo book: the tiles and the positions grid](img/03-playground.jpg)

Each grid row comes back from the server with its risk weight (RW) and weighted sensitivity (WS = RW × sensitivity; a hedge counts against the CVA).

The demo book has one home, the pack file `python/sa_cva/playground-book.yaml`. Change it there and the Playground, its tests and its command
line all open with the new book:

```yaml
book: CVA-DEMO
sensitivities:
  # RISK_CLASS, SENS_TYPE, BUCKET, RISK_FACTOR, SENS_SOURCE (CVA or HEDGE), SENSITIVITY, and for CCS: REFERENCE_NAME, CREDIT_QUALITY
  - [IR, DELTA, USD, 5Y, CVA, 120000]
  - [IR, DELTA, USD, 5Y, HEDGE, 70000]
  - [IR, DELTA, CHF, PARALLEL, CVA, 18000]
  - [CCS, DELTA, "2", 5Y, CVA, 25000, BANKA, IG]
exposures:
  # NETTING_SET_ID, COUNTERPARTY_ID, SECTOR, CREDIT_QUALITY, EAD, EFFECTIVE_MATURITY (years)
  - [NS-A1, BANKA, FIN, IG, 1000000, 3.2]
```

The same answer on the command line:

```bash
python -m sa_cva playground
```

```
SA-CVA Playground, demo book CVA-DEMO: 25 rows, parameters version 1
  SA-CVA capital 59,698.15   without the hedges 93,987.46   buckets capped 4 of 9   m_CVA 1
  BA-CVA (reduced) 124,201.86   SA-CVA / BA-CVA 0.48
  ...
  IR  DELTA √ΣK_b²     1,556.44  + cross (γ 0.5)      299.61  + m_CVA      0.00  =     1,856.05
      IR DELTA CHF  Σ WS       284.40  K_b       284.40  S_b       284.40
      IR DELTA EUR  Σ WS       353.00  K_b       336.41  S_b       336.41  capped
      IR DELTA USD  Σ WS     1,621.50  K_b     1,492.80  S_b     1,492.80  capped
```

## Step 5. Read the buckets and the class waterfall

Under the grid, **Buckets** draws Σ WS, K_b and S_b of every bucket, and the grid beside it adds K_b without the hedge term and the hedge term itself.
A bucket is **capped** when its net weighted sensitivity is larger than its K_b: S_b is then held at ±K_b (para 54(3)). In the demo book CCS 2, CCS 3,
IR EUR and IR USD are capped.

**Class capital** is each class's waterfall: the root of the sum of the squared K_b, the cross-bucket term with its γ (para 54(2)), what m_CVA adds
(para 41) and the class capital. For IR delta: 1,556.44 + 299.61 = 1,856.05. The last chart adds the classes up to the SA-CVA capital.

![The buckets of the demo book and the IR delta waterfall](img/04-buckets.jpg)

Click a bucket (its bar or its grid row) to pick it: the class waterfall, the hedge card and the Explain tab follow it.

## Step 6. Edit the book and watch the cap bite

Change the sensitivity of row 10 (IR DELTA CHF PARALLEL) from 18,000 to **400,000**: double-click the cell, type, press Enter. The book goes to the
server again: the capital becomes 65,214.13 and the CHF bucket is not capped yet (one factor: Σ WS = K_b).

Now click **+ Row** and fill the new row 26 with IR, DELTA, CHF, **INFL**, CVA, **300,000**. Two CHF factors with a correlation below one (para 58)
make the bucket's K_b smaller than its Σ WS: 9,293.84 against 11,060.00. The CHF bucket is capped, **5 of 9** buckets are capped and the SA-CVA
capital is **68,148.39**.

![Row 10 at 400,000 and a CHF inflation row: 5 of 9 buckets capped, capital 68,148.39](img/05-edit.jpg)

![The CHF bucket now capped: S_b held at K_b](img/05b-chf-bucket.jpg)

Cells copied from Excel paste over the rows with Ctrl+V. A row the maths cannot take is refused in words naming the row, and the figures shown stay those
of the last book computed. Type `7Y` as the factor of row 26, for example:

```
row 26: IR DELTA of CHF: the factor '7Y' is not one of ['PARALLEL', 'INFL'] (Ch.8 para 58)
```

**Remove row** takes the picked row out; **Reset to the demo book** starts over.

## Step 7. See what the hedges do

Pick the IR USD bucket. The **Hedge** card shows the weighted sensitivities of the CVA rows (2,509.50) and of the hedge rows (888.00), the hedge term
R × Σ(RW × hedge)² of para 54(1) (4,052.24), and K_b with and without it (1,492.80 and 1,491.44): R = 0.01, so the hedge is never free.

![The hedge card of the IR USD bucket](img/06b-hedge-card.jpg)

Tick **Without the hedge rows** and the book is computed again without its 8 hedges: the capital becomes 93,987.46, the figure the second tile showed.

![The book without its hedge rows: 93,987.46](img/06-hedges.jpg)

## Step 8. Try a parameter (what-if)

**Parameters** lists every parameter the book uses, with its value and its OSFI paragraph. Four are what-ifs you can change on the page: m_CVA (0 to
10), the hedging disallowance R, γ of IR and γ of FX (0 to 1). Set m_CVA to **1.25**: every class capital is multiplied by 1.25 (para 41-42) and the
capital becomes **74,622.69**. The m_CVA tile says a what-if is in force; **Reset the parameters** goes back to the file.

![m_CVA at 1.25: the capital is 74,622.69](img/07-what-if.jpg)

![Every parameter in use with its OSFI paragraph; the four what-ifs are editable](img/07b-parameters.jpg)

```bash
python -m sa_cva playground --m-cva 1.25
```

```
SA-CVA Playground, demo book CVA-DEMO: 25 rows, parameters version 1, what-if m-cva 1.25
  SA-CVA capital 74,622.69   without the hedges 117,484.32   buckets capped 4 of 9   m_CVA 1.25
```

A value outside its range is refused in words (`the what-if value of m_cva must be between 0 and 10 (found 11)`). To change a value for good, copy the
parameter file, change it there and pass the copy as the `parameters-file` option. Every entry names its OSFI paragraph:

```yaml
parameters:
  - id: m_cva
    value: 1.0
    osfi: "Ch.8 para 41-42"
```

## Step 9. Read the Explain tab

Open **Explain** and pick a bucket. The ladder walks through five steps, each with its formula filled in with the book's numbers, its OSFI paragraph and
a note in words:

1. **Weight each factor**: WS_k = RW_k × (s_k CVA − s_k hedge).
2. **Bucket capital K_b**: the root of the squared weighted sensitivities, their correlations and the hedge term; the note says what the hedge term adds.
3. **Cap the bucket sum S_b**: Σ WS held within ±K_b; the note says when the cap is active.
4. **Class capital**: m_CVA × √(Σ K_b² + Σ γ S_b S_c).
5. **Total**: the class capitals added up, with what the hedges save.

The factor and pair grids beneath show each factor's sensitivities and weight, and each pair's correlation.

![The Explain tab for the IR USD bucket](img/08-explain.jpg)

The words come from the module's `explain` (`python/sa_cva/explain.py`); the same for a day of the lake:

```bash
python -m sa_cva explain --day 2026-12-04 --class IR
```

## Step 10. Load a netting set from the lake

Type **NS-003** in **Netting set**, pick **4 Dec 2026** and click **Load from the lake**. The engines read that netting set's 23 sensitivities and its
exposure from the data of step 1, and they become the book: capital 9,753.18, 10,084.30 without its hedges, 4 of 7 buckets capped. Edit it as in step 6;
the lake is never changed. A netting set of more than 50 rows is refused: its capital is the SACVA record's.

![Netting set NS-003 of 2026-12-04 loaded from the lake](img/09-lake.jpg)

```bash
python -m sa_cva playground --netting-set NS-003 --day 2026-12-04
```

## Step 11. Ask the engines directly

The page draws what the engines answer, so any client can ask the same. Signed in to the console, post to the module's API:

```http
POST /m/sa_cva_py/api/sa-cva-sacva/output
Content-Type: application/json

{"outputs": ["sacva-playground"],
 "params": {"book-from": "given", "m-cva": 1.25,
            "book": [{"risk-class": "IR", "sens-type": "DELTA", "bucket": "USD", "risk-factor": "5Y", "sens-source": "CVA", "sensitivity": 1000}]}}
```

On the server the same output is `GET /api/v1/engines/sa-cva-sacva/outputs/sacva-playground?book-from=demo`. The answer is one table with a row per
thing the page shows, told apart by `LEVEL`: `ROW`, `FACTOR`, `PAIR`, `BUCKET`, `CLASS`, `TOTAL`, `STEP` (the explain ladder) and `PARAM`; each row is
a list in the order of the table's columns. The BA-CVA beside it is `bacva-playground` of `sa-cva-bacva`; a book of the lake is `sacva-book` and
`bacva-book` with `netting-set` and `as-of`.

## Step 12. Make your own module from this one

```bash
python tools/modgen.py new --from sa_cva_py --id my_capital_py
```

The copy has its own ids, package, engine classes, Playground page and command word, and passes `tools/test_module_layout.py` and
`tools/conformance.py`. Replace the maths in `python/<package>/maths.py` with yours and the demo book in `python/<package>/playground-book.yaml`.
