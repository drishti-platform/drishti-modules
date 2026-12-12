<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private_markets: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a commitment to its calls, distributions and reported NAV. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `private_markets`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add private_markets-0.1.0.dmod --reason "add private_markets"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py private_markets verify
python tools/drishti.py private_markets build --lake <lake folder>
```

```ini
[lake.pmarkets]
root = <lake folder>
```

`verify` prints the rows per kind (16 pm-fund, 32 pm-commitment, 37 pm-capital-call, 10 pm-distribution, 16 pm-nav-report, 80 pm-portfolio-company, 8 pm-performance). `build` writes Delta tables `pmarkets.<kind>` partitioned by `business_date`.

## Step 3. Funds and commitments

`PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.

**CLI:**

```
python tools/drishti.py private_markets tally pm-fund --by STRATEGY
python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
```

## Step 4. Calls and distributions

`PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.

**CLI:**

```
python tools/drishti.py private_markets tally pm-capital-call --by STATUS --sum CALL_AMOUNT_USD
```

## Step 5. Reported NAV and staleness

`PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.

**CLI:**

```
python tools/drishti.py private_markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD
```

## Step 6. Portfolio companies and multiples

`PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.

**CLI:**

```
python tools/drishti.py private_markets tally pm-portfolio-company --by SECTOR --sum FAIR_VALUE_USD
```

## Step 7. Pivot and BI

Open a pivot preset: `PMKCCP` (called amount by purpose and status); `PMKPCP` (reported fair value by sector and status); `PMKNVP` (reported nav by status). The BI models are "Commitment review", "Calls and distributions", "Reported value" (`bi/tables/pmarkets/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/private_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your administrator's ledger and the general partners' reports; join general partners to `reference_data` parties.
