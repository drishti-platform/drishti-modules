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
  modules: [large_exposures_py]
  data: [le-counterparties, le-exposures, le-capital]
-->
# Large exposures: the tutorial

> This tutorial takes about 30 minutes. In it you:
>
> - install the module and load its sample data;
> - read the quarter end's large exposures against Tier 1: the largest 20, those at or above 10 %, and the OSFI930 layout;
> - open the group over its limit and follow it from gross exposure to the share of Tier 1, with why each member is in it;
> - change the list's length;
> - try exposures, mitigation and Tier 1 in the Playground;
> - download the figures and the OSFI930-shaped file;
> - ask the engine directly.
>
> Each step shows three things: what you do in the console, the command that does the same, and the file behind it. The data is synthetic.
> The method is OSFI Guideline B-2.

What you need:

- a Drishti server with the console beside it;
- the module's package `large_exposures_py-0.1.3.dmod`, or its folder;
- for the command line, Python 3.11 or later with PyYAML and pyarrow.

Every figure below is what the module computes with `python/large_exposures/le-parameters.yaml` version 1.

## Step 1. Install the module

**Console.** Once the package is in the server's modules folder, the module appears under Admin, Modules as Large exposures. An administrator
switches it on there. Its menu entry, Large exposures, and the word `LEXP` then open the page.

**Command line.** From the Drishti folder, with the modules repository beside it:

```bash
java -jar lib/drishti-server-*-exec.jar module pack ../drishti-modules/modules/large_exposures_py --out dist
java -jar lib/drishti-server-*-exec.jar module verify dist/large_exposures_py-0.1.3.dmod --conformance
java -jar lib/drishti-server-*-exec.jar module install dist --into <modules folder>
```

`verify --conformance` prints `all 18 conformance checks passed`. Restart the server after the install.

**YAML.** The package says what it needs in its `module.yaml`. The engine is Python, named by its class, with no Java. SA-CCR is optional:

```yaml
id: large_exposures_py
version: 0.1.0
kernel: ">=1.2 <2.0"
requires:
  optional:
    sa_ccr_py: ">=0.1 <1"
engines:
  python:
    - {id: large-exposures, entry: "large_exposures.engines:LargeExposures"}
```

## Step 2. Load the sample data

The module ships two quarter ends of seeded data, 2026-06-30 and 2026-09-30. Each has 300 counterparties and about 2,400 exposures.

**Command line.** The module's command group is found through the folder that holds the modules. A folder outside the Drishti checkout is read
only when a settings file is named:

```bash
printf "drishti.home=$PWD\n" > modules-here.ini
DRISHTI_MODULES_HOME=../drishti-modules/modules python tools/drishti.py --settings modules-here.ini large_exposures_py verify
DRISHTI_MODULES_HOME=../drishti-modules/modules python tools/drishti.py --settings modules-here.ini large_exposures_py build --lake <data folder>/delta/large_exposures_py
```

`verify` checks every record's key within its date, and its `business_date` and `source`. It prints, for example,
`le-exposures: 4802 rows checked` (both quarter ends). `build` loads the four kinds into the module's lake.

**YAML.** Your own data goes in the three input kinds, one JSON object per line. Every field is in the data guide. A counterparty, one of its
group, an exposure with a guarantee, and Tier 1:

```json
{"COUNTERPARTY_ID": "CP-001", "NAME": "Maple Group Holdings Inc.", "SIB_STATUS": "NONE", "business_date": "2026-09-30", "source": "my credit system"}
{"COUNTERPARTY_ID": "CP-002", "NAME": "Maple Rail Ltd", "PARENT_ID": "CP-001", "VOTING_SHARE": 0.82, "business_date": "2026-09-30", "source": "my credit system"}
{"EXPOSURE_ID": "L-1", "COUNTERPARTY_ID": "CP-002", "EXPOSURE_TYPE": "ON_BALANCE", "AMOUNT": 250000000.0, "CRM_TYPE": "GUARANTEE", "CRM_AMOUNT": 60000000.0, "CRM_PROVIDER_ID": "CP-201", "business_date": "2026-09-30", "source": "my credit system"}
{"CAPITAL_ID": "T1-BANK", "TIER1": 9850000000.0, "INSTITUTION_TYPE": "DSIB", "business_date": "2026-09-30", "source": "capital return"}
```

## Step 3. Read the quarter end

**Console.** Open Large exposures (`LEXP`). The header reads "Banking · Concentration · quarter end 2026-09-30". The tiles show:

- Tier 1: 9,850 million;
- 5 exposures at or above 10 %;
- 1 breach.

The card "% of Tier 1 · after mitigation" draws each counterparty or group as a bar, with lines at 10 % (report) and at the limit.

![The overview at a phone's size: Tier 1, five at or above 10 %, one breach; Maple Group over the 25 % limit, the Province of Ontario exempt](img/le-01-overview.jpg)

The list under the bars reads, largest first:

- Maple Group Holdings Inc. (12): 27.4 %, "Over 25 % limit";
- Northbank AG: 18.9 %, "20 % limit" (a G-SIB);
- Province of Ontario: 16.2 %, "Exempt";
- Atlas Energy Corp (3): 12.7 %;
- Pacific Rail Fund: 10.3 %;
- then the rest of the largest 20.

Tap **≥ 10 % of Tier 1** to keep the five.

![The list at or above 10 % of Tier 1](img/le-02-large.jpg)

**Command line.**

```bash
cd ../drishti-modules/modules/large_exposures_py/python
python -m large_exposures run --date 2026-09-30
```

```
2026-09-30: Tier 1 9,850,000,000, 5 at or above 10 %, 1 breach(es)
  1 GRP-CP-001     Maple Group Holdings Inc.        27.40 %  OVER LIMIT by 236,400,000
  2 CP-201         Northbank AG                     18.90 %
  - CP-202         Province of Ontario              16.20 %  exempt 14F
  3 GRP-CP-203     Atlas Energy Corp                12.70 %
  4 CP-206         Pacific Rail Fund                10.30 %
```

**YAML.** The threshold and the limits are in `python/large_exposures/le-parameters.yaml`, and each value cites its paragraph:

```yaml
  - {id: reporting_threshold, value: 0.10, b2: "B-2 ¶3", note: "a large exposure: ... equals or exceeds 10 % of Tier 1"}
  - {id: limit_general, value: 0.25, b2: "B-2 ¶7.1.3, ¶7.2.2", note: "the limit on the exposure to any counterparty or group ..."}
```

## Step 4. Follow the group over its limit

**Console.** Tap Maple Group Holdings Inc. The Group tab shows:

- 27.4 % of Tier 1, and "2.4 % over the 25 % limit";
- the flow: Gross exposure 3,378.2 m (loans + derivatives (SA-CCR) + securities financing + off-balance × CCF), Credit risk mitigation
  − 679.3 m, and Exposure after mitigation 2,698.9 m (the reported value). Each step has its formula line and its paragraph.

The Members card lists the three largest members with their reasons, then a button "Show all 12 members". "Why grouped" says it in words.

![The Maple group: 27.4 % of Tier 1, 2.4 % over the limit; gross, mitigation and after; its largest members and why they are grouped](img/le-04-group.jpg)

![All 12 members, each with its link: parent, control or dependence](img/le-05-group-members.jpg)

**Command line.**

```bash
python -m large_exposures explain GRP-CP-001 --date 2026-09-30
```

The answer prints each step with its paragraph. For example:

- `5. Exposure after mitigation: 3,378,240,145 − 679,340,145 = 2,698,900,000 [B-2 ¶18]`
- `8. Limit: 25.00 % of Tier 1 = 2,462,500,000 (no systemically important bank in it); 2,698,900,000 > 2,462,500,000: over by 236,400,000`

The mitigation step names the guarantee moved to Northbank AG (B-2 ¶25) and the collateral cut by its maturity mismatch (B-2 ¶22).

**YAML.** A member is in the group by the facts on its row. `VOTING_SHARE` above 0.5 is control (B-2 ¶66(a)). `REVENUE_SHARE` of 0.5 or more
is dependence (¶69(a)). Indicators such as `DEPENDENCE_INDICATOR: 69C` (a buyer that is hard to replace) are dependence too.

## Step 5. Change the list's length

**Console.** Under the bars, set Largest to 100. The list and the bars then hold the 100 largest; the tiles do not change.

**Command line.**

```bash
python -m large_exposures run --date 2026-09-30 --largest 100
```

**YAML.** The default is `largest_n: 20` (B-2 ¶4(d)). A request's `largest` (1 to 500) changes it for that request only.

## Step 6. The OSFI930-shaped file

**Console.** Tap **OSFI930 file**. The grid lays the quarter out like the return's worksheets. Amounts are in thousands. Switch between
"Connected counterparties" and "Individual counterparties". "Download CSV" saves the worksheet on screen.

![The OSFI930 layout, Connected counterparties, amounts in thousands](img/le-03-osfi930.jpg)

**Command line.** Both worksheets as CSV, and an XLSX that holds them both:

```bash
python -m large_exposures osfi930 --date 2026-09-30 --csv-dir ../osfi930 --xlsx ../osfi930/large-exposures.xlsx
```

The first row of `connected.csv` is Maple Group Holdings Inc., with 2,698,900 subject to the limits, 27.4 % of Tier 1, and the comment
"Breach: over the 25.00 % limit by 236,400,000". The file is for the bank's own review: nothing is filed.

## Step 7. The Playground

**Console.** Open the Playground tab. It opens with the demo book:

- Tier 1 of 1,000,000,000;
- the Alder group of three;
- Gamma Bank AG, a G-SIB;
- the Province of Ontario.

Change a cell and the server computes the book again:

- Set E3's `CRM_AMOUNT` to 0. The guarantee is gone: the Alder group rises to 32.03 %, and Gamma Bank AG falls to 12.00 %.
- In the Parameters grid, set `limit_general` to 0.3. The Alder group is then within its limit. The parameter's note reads "what-if: the
  file's value is 0.25".
- "Reset to demo book" brings it back.

![The Playground with the demo book: Tier 1, the counterparties, the exposures, the results, the steps and the parameters](img/le-06-playground.jpg)

**Command line.**

```bash
python -m large_exposures playground
python -m large_exposures playground --entity CP-G
```

**YAML.** The demo book is `python/large_exposures/playground-book.yaml`. A book you send to the engine uses the same fields
(`le-playground`, `book-from: given`).

## Step 8. Files and the engine directly

**Console.** The Files tab links the quarter's records. Each record has its Download menu (CSV, JSON Lines) and Print (PDF). What you see
there is what your role may see.

![The Files tab](img/le-07-files.jpg)

**Command line.** Ask the engine on the server through the module's API, as yourself:

```bash
curl -s -X POST -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"outputs":["le-explain"],"params":{"entity":"GRP-CP-001","as-of":"2026-09-30"}}' \
  http://<server>/api/v1/engines/large-exposures/output
```

**YAML.** The engine's settings are in `engines/large-exposures.yaml`. A site's `config/engines/large-exposures.yaml` sits above them.

On a wide screen, the page puts the Group cards side by side:

![The overview on a wide screen](img/le-08-overview-wide.jpg)

## What you did

- You read the quarter end against Tier 1.
- You followed a group over its limit step by step, with each member's reason and paragraph.
- You changed the list's length.
- You laid the quarter out like OSFI930.
- You tried mitigation and a what-if limit in the Playground.

The guide (`docs/GUIDE.md`) has every step's formula and paragraph. The data guide (`docs/DATA_GUIDE.md`) has every field and refusal code.
