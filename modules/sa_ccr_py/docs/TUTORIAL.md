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
  modules: [sa_ccr_py]
  data: [saccr-netting-sets, saccr-trades]
-->
# SA-CCR: the tutorial

> About 30 minutes. In this tutorial you:
>
> - install the module and load its sample data;
> - read a day's exposure at default and its add-ons by asset class;
> - open one netting set and follow its EAD step by step to the OSFI paragraphs;
> - take the set into the Playground, change a trade and a parameter, and watch the EAD move;
> - download the figures;
> - ask the engine directly;
> - see the scale Banking's exposure what-if takes from the module.
>
> Each step shows what you do in the console, the command that does the same, and the file behind it. The data is synthetic; the method is
> OSFI CAR Chapter 7.

What you need:

- a Drishti server with the console beside it;
- the module's package `sa_ccr_py-0.1.2.dmod`, or its folder;
- for the command line, a Python 3.11 or later with PyYAML and pyarrow.

Every figure below is what the module computes with `python/sa_ccr/saccr-parameters.yaml` version 1.

## Step 1. Install the module

**Console.** Under Admin, Modules, the module appears as SA-CCR once its package is in the server's modules folder. An administrator
switches it on there. Its menu entry SA-CCR and the word `CCRPLAY` then open the page.

**Command line.** From the Drishti folder, with the modules folder beside it:

```bash
java -jar lib/drishti-server-*-exec.jar module pack ../drishti-modules/modules/sa_ccr_py --out dist
java -jar lib/drishti-server-*-exec.jar module install dist --into <modules folder>
```

Restart the server after the install. `module list --loaded` then shows `sa_ccr_py 0.1.2`.

**YAML.** The package says what it needs in its `module.yaml`. The engine is Python, named by its class, with no Java:

```yaml
id: sa_ccr_py
version: "0.1.2"
kernel: ">=1.2 <2.0"
engines:
  python:
    - {id: sa-ccr, entry: "sa_ccr.engines:SaCcr"}
```

On an application, also put `sa_ccr_py` in the distribution's `modules:` list.

## Step 2. Load the sample data

The module ships seeded data; its last three dates are 2026-12-16 to 2026-12-18 (a release holds its last 10 business days). Each day has 300 netting sets of 120 counterparties and
about 3,000 trades.

**Command line.**

```bash
python tools/drishti.py sa_ccr_py verify
python tools/drishti.py sa_ccr_py build --lake <data folder>/delta/sa_ccr_py
```

`verify` checks every record's key within its day and its `business_date` and `source`. It prints, for example,
`saccr-trades: 8904 rows checked`. `build` loads both input kinds into the module's lake.

**YAML.** Your own data goes in the same two kinds, one JSON object per line. A netting set and one of its trades (every field is in the
data guide):

```json
{"NETTING_SET_ID": "NS-0007", "COUNTERPARTY_ID": "CP-007", "MARGINED": true, "CLEARED": false, "THRESHOLD": 1000000.0, "MTA": 500000.0, "NICA": 0.0, "VM_HELD": 2521040.23, "MPOR_DAYS": 15.0, "MARGIN_FREQUENCY_DAYS": 1.0, "DISPUTES": 0, "ILLIQUID_COLLATERAL": false, "REPORTING_CCY": "CAD", "business_date": "2026-12-18", "source": "sa_ccr_py synthetic sample (seed 13)"}
{"TRADE_ID": "TRD-00053", "NETTING_SET_ID": "NS-0007", "COUNTERPARTY_ID": "CP-007", "ASSET_CLASS": "FX", "HEDGING_SET": "USDJPY", "IS_INDEX": false, "TRANSACTION_TYPE": "LINEAR", "DIRECTION": "SHORT", "NOTIONAL": 11490000.0, "MATURITY_YEARS": 0.760421, "MTM": -214286.29, "REPORTING_CCY": "CAD", "business_date": "2026-12-18", "source": "sa_ccr_py synthetic sample (seed 13)"}
```

The lake form `lakes/sa_ccr_py.yaml` names the two tables and the columns they promote.

## Step 3. Read the day's EAD

**Console.** Open SA-CCR from the menu, or type `CCRPLAY`. The Capital tab opens on the latest day.

![The Capital tab on a phone: total EAD, RC, PFE, netting sets, the add-ons by asset class and the largest netting sets](img/01-capital.jpg)

On 2026-12-18 the page shows:

- EAD 4,810,537,727, replacement cost 142,065,026, PFE 3,297,147,557 and 300 netting sets;
- the rule EAD = 1.4 × (RC + PFE), linked to paragraph 93 of the guide;
- the add-ons by asset class: equity is the largest (1,519,732,838), then commodity, interest rate, FX and credit;
- the ten largest netting sets, NS-0232 first, with EAD 146,650,041.

The date field above the list picks another day. On a wider screen the three cards sit side by side:

![The Capital tab on a wide screen](img/07-capital-wide.jpg)

**Command line.** The same figures without a server, from `modules/sa_ccr_py/python`:

```bash
python -m sa_ccr ead --day 2026-12-18 --top 3
```

```
SA-CCR EAD 2026-12-18: 4,810,537,727  RC 142,065,026  PFE 3,297,147,557  (300 netting sets, 2968 trades; parameters version 1, OSFI CAR Ch.7)
  add-on IR               472,136,976  (265 netting sets)
  add-on FX               385,928,949  (228 netting sets)
  add-on CREDIT           336,150,007  (182 netting sets)
  add-on EQUITY         1,519,732,838  (161 netting sets)
  add-on COMMODITY        670,486,185  (138 netting sets)
  largest 3 netting sets:
    NS-0232 CP-112   unmargined EAD      146,650,041  RC     13,814,542  PFE     90,935,488
    NS-0231 CP-111   unmargined EAD      127,730,596  RC        770,756  PFE     90,465,384
    NS-0043 CP-043   unmargined EAD      110,172,529  RC              0  PFE     78,694,664
```

**YAML.** The figures come from the parameter file. The two values behind the headline rule:

```yaml
- {id: alpha, value: 1.4, osfi: "Ch.7 para 93", basel: "CRE52.1", note: "EAD = alpha x (RC + PFE)"}
- {id: multiplier_floor, value: 0.05, osfi: "Ch.7 para 118", basel: "CRE52.23", ...}
```

## Step 4. Open one netting set

**Console.** Tap a netting set in the list, or open the Explain tab, type `NS-0007` and press Explain.

![The Explain tab: the set's terms, the EAD step by step and the interest rate hedging sets](img/03-explain-ns-0007.jpg)

The terms come first: counterparty CP-007, margined, threshold 1,000,000, MTA 500,000, NICA 0, EAD 28,176,483. Then each step, its formula on
its own line and its paragraph as a chip that opens the guide:

1. V = 3,763,973.69 and C = 2,521,040.23.
2. RC = max(V − C, TH + MTA − NICA, 0) = 1,500,000. The threshold and MTA set the floor here.
3. Each trade's D = δ × d × MF. The set is margined with an MPOR of 15 days, so MF = 1.5 × √(15 / 250) for every trade.
4. The add-ons: interest rate 5,906,282, FX 1,639,443, credit 3,505,458, equity 5,870,545 and commodity 1,704,330.
5. The multiplier is 1, since V − C is not negative, so PFE = 18,626,059.
6. EAD margined = 1.4 × (1,500,000 + 18,626,059) = 28,176,483. The same set unmargined would be 71,672,549, so no cap applies.

Below the steps, the interest rate hedging sets are drawn as bars, one per currency, with the supervisory factor (0.50%) and the bucket
correlations (1.4, 1.4, 0.6).

**Command line.**

```bash
python -m sa_ccr explain --day 2026-12-18 --netting-set NS-0007
```

It prints the same steps with the same figures, each ending in its paragraph, `[Ch.7 para 112-114]` and so on.

**YAML.** The margin terms that set the floor of RC are the netting set's record (step 2 above). The interest rate correlations are in the
parameter file:

```yaml
- {id: ir_bucket_correlations, b1b2: 1.4, b2b3: 1.4, b1b3: 0.6, offset: true, osfi: "Ch.7 para 147 (step 5)", basel: "CRE52.57", ...}
```

## Step 5. Take the set into the Playground

**Console.** On the Explain tab, press **Open in playground**. The Playground loads NS-0007's terms and its 25 trades from the lake and
computes them on the server. The tiles show EAD 28,176,482.75, RC 1,500,000.00, PFE 18,626,059.11 and multiplier 1.0000.

![The Playground with NS-0007: tiles, terms, trades, add-ons, the steps and the parameters](img/04-playground-ns-0007.jpg)

Now change the book:

- edit a trade's notional or MTM;
- paste cells copied from a spreadsheet;
- press **+ Row** to add a trade, or click one and press **Remove row**.

Each change is computed again on the server. A trade that cannot be computed is refused in words that name it, for example a maturity of 0:
`trade NEW-26 of NS-0007: the maturity M is the remaining life in years, above 0 [SACCR-D11]`.

**Command line.**

```bash
python -m sa_ccr playground --netting-set NS-0007 --day 2026-12-18
```

```
SA-CCR Playground, netting set NS-0007 of 2026-12-18: 25 trades, parameters version 1
  EAD 28,176,482.75   RC 1,500,000.00   PFE 18,626,059.11   add-on 18,626,059.11   multiplier 1.000000   MPOR 15 days
  add-on IR            5,906,281.65  [Ch.7 para 147]
  ...
```

**YAML.** The Playground holds 1 to 50 trades. Press **Reset to demo book** to load the demo book instead. It is a margined set of eleven
trades: the Basel Committee's worked examples 1 to 3 under the margin terms of its example 5, with an FX forward and an equity option. Its
EAD is 2,347,926.78.

```yaml
# python/sa_ccr/playground-book.yaml
netting_set: {NETTING_SET_ID: NS-DEMO, COUNTERPARTY_ID: CP-DEMO, MARGINED: true, THRESHOLD: 0, MTA: 5000, NICA: 150000, VM_HELD: 50000, MARGIN_FREQUENCY_DAYS: 5, ...}
trades:
  - {TRADE_ID: IR-1, ASSET_CLASS: IR, HEDGING_SET: USD, DIRECTION: LONG, NOTIONAL: 10000000, END_YEARS: 10, MATURITY_YEARS: 10, MTM: 30000}
  ...
```

![The Playground with the demo book](img/05-playground-demo.jpg)

## Step 6. Change a parameter (what-if)

**Console.** In the Parameters grid, three values are editable: alpha, the multiplier floor and the supervisory duration rate. Set alpha to
1.2. With NS-0007 loaded, the EAD falls from 28,176,482.75 to 24,151,270.93, which is 1.2 × (RC + PFE). Press **Reset the parameters** to
go back to the file's values.

**Command line.**

```bash
python -m sa_ccr playground --netting-set NS-0007 --day 2026-12-18 --alpha 1.2
```

The command prints `EAD 24,151,270.93`. With the demo book (`python -m sa_ccr playground --alpha 1.2`) it prints `EAD 2,012,508.67`.

**YAML.** A what-if changes the figure for the request that sends it, and nothing else. To change a value for good, put it in a parameter
file of your own and name it with the request's `parameters-file` option. Each value keeps its paragraph:

```yaml
version: 2
parameters:
  - {id: alpha, value: 1.4, osfi: "Ch.7 para 93", basel: "CRE52.1", note: "EAD = alpha x (RC + PFE)"}
  ...
```

## Step 7. Download the figures

**Console.** The Files tab lists the day's total, the netting set you explained and its terms. Each opens the record view, whose Download
menu gives CSV and JSON Lines and whose Print gives the PDF.

![The Files tab](img/06-files.jpg)

What you get is what your role may see. A role whose rule shows some counterparties gets their records only. The files of a record's view
are refused to a limited view, and column masks apply as on the page.

**Command line.** The same files through the API, signed in (a bearer token or the console's session):

```bash
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
     -d '{"type": "view", "id": "saccr-ead/SACCR-20261218-NS-NS-0007"}' \
     http://<server>/api/v1/export/csv -o ns-0007.csv
```

Replace `csv` with `jsonl` or `pdf` for the other formats.

**YAML.** Row rules are set per role in the server's settings. For example, a role that sees one counterparty:

```yaml
drishti:
  security:
    roles:
      ruled:
        kinds: [saccr-trades, saccr-netting-sets, saccr-ead]
        rows:
          saccr-trades: "COUNTERPARTY_ID = 'CP-001'"
          saccr-netting-sets: "COUNTERPARTY_ID = 'CP-001'"
```

## Step 8. Ask the engine directly

The page draws what the engine answers, so any client can ask the same.

**Command line.** Signed in to the console, post to the module's API:

```bash
curl -s -X POST -H "Content-Type: application/json" -b cookies.txt \
     -d '{"outputs": ["saccr-explain"], "params": {"netting-set": "NS-0007", "as-of": "2026-12-18"}}' \
     http://<console>/m/sa_ccr_py/api/sa-ccr/output
```

The answer is a table `saccr-explain` with one row a step: `LABEL`, `FORMULA`, `VALUE`, `PARA`, `NOTE`. Ask, the console's assistant, is
handed the record's own explanation and the module's knowledge page, so a question such as "why is NS-0007's RC 1.5 million?" is answered
from the same steps.

**YAML.** The engine's outputs and their parameters are in its descriptor, `engines/descriptors/sa-ccr.engine.yaml`:

```yaml
outputs:
  saccr-explain:
    needs: [saccr-trades, saccr-netting-sets]
    params: {as-of: ..., netting-set: ..., parameters-file: ...}
```

## Step 9. The scale behind Banking's exposure what-if

Banking's exposure what-if (method `addon`) and its pre-deal check without a template ask this module for each candidate trade's
supervisory scale, SF × d × |δ|.

**Command line.**

```bash
python -m sa_ccr proxy --asset-class Rates --notional 10000000 --life-years 5
```

```
'Rates' reads as IR: scale = SF 0.50% x d (10,000,000 x SD 4.423984 = 44,239,843.39) x |delta| 1 = 221,199.22  [Ch.7 para 162 (Table 2); ...]
```

**Console.** In Banking's exposure what-if, a candidate of 10,000,000 in Rates over 5 years uses that scale. If the SA-CCR module is off,
the what-if answers in words that it needs the module, and the exact method (paths) still works.

**YAML.** The proxy's reading of an asset class is in the parameter file, marked as Drishti's own and not a regulatory value:

```yaml
- id: proxy
  ours: true
  keywords: [[fx, FX], [foreign, FX], [credit, CREDIT], [equity, EQUITY], [structured, EQUITY], [commodity, COMMODITY]]
  otherwise: IR
  subclass: {CREDIT: BBB, EQUITY: single, COMMODITY: OTHER}
```

## Step 10. Set the bank's own figure beside the module's

A bank often has its own SA-CCR engine. Its figures are the kind `sa-ccr` (word `CCRSUP`), loaded into the table they have always used,
`credit.sa-ccr` of the lake `demo`. The module's sample holds them for twelve netting sets of 2026-12-18.

**Command line.** Load the sample's supplied figures, then read one:

```bash
python tools/drishti.py sa_ccr_py build --lake <data folder>/delta/demo --only sa-ccr
python tools/drishti.py sa_ccr_py lookup sa-ccr SACCR-NS-0003
```

`build` prints `sa-ccr 2026-12-18`. A site's own file loads the same way as before the module owned the kind (the data guide gives the
`lake build` line).

**Console.** Type `SACCR SACCR-20261218-NS-NS-0003`: the netting set's row of the day's EAD. Under its figures, the panel "Supplied by the
bank: the same netting set" shows the supplied record `SACCR-NS-0003`, its EAD, the module's EAD and the difference. NS-0001 and NS-0002 show
a difference of 0; the other ten differ by up to 3 %. Type `CCRSUP SACCR-NS-0003` for the supplied record itself: its add-on by asset class
and the check alpha × (RC + multiplier × add-on).

**YAML.** One supplied record (every field is in the data guide):

```json
{"CALC_ID":"SACCR-NS-0003","REPLACEMENT_COST":0,"ADD_ON":224026,"MULTIPLIER":0.7968,"EAD":249916,"RWA":249916,"ADD_ONS":[{"ASSET_CLASS":"Foreign exchange","ADD_ON":224026}],"HEDGING_SETS":[],"NETTING_SET":"NS-0003","ALPHA":1.4,"business_date":"2026-12-18","source":"bank's own SA-CCR engine (synthetic sample)"}
```

## Where next

- `docs/GUIDE.md`: every step with its formula, parameter and paragraph, and a worked example per asset class.
- `docs/DATA_GUIDE.md`: every field of the two input kinds, its validation and its refusal code.
