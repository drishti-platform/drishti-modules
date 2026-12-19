<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# private_markets: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and follow a commitment to its calls, distributions and reported NAV. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `private_markets`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add private_markets-0.1.0.dmod --reason "add private_markets"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: private_markets
landing: "home:private_markets"
requires:
  optional:
    geography: ">=0.1 <1"
    reference_data: ">=1.0 <2"
    market_data: ">=1.0 <2"
provides:
  kinds:
    private_markets:
      - pm-fund
      - pm-commitment
      - pm-capital-call
      - pm-distribution
      - pm-nav-report
      - pm-portfolio-company
      - pm-performance
```

## Step 2. Check and load the sample

```
python tools/drishti.py private_markets verify
python tools/drishti.py private_markets build --lake <lake folder>
```

Printed:

```
pm-fund: 16 rows checked
pm-commitment: 32 rows checked
pm-capital-call: 37 rows checked
pm-distribution: 10 rows checked
pm-nav-report: 16 rows checked
pm-portfolio-company: 80 rows checked
pm-performance: 8 rows checked
```

```ini
[lake.pmarkets]
root = <lake folder>
```

`verify` prints the rows per kind (16 pm-fund, 32 pm-commitment, 37 pm-capital-call, 10 pm-distribution, 16 pm-nav-report, 80 pm-portfolio-company, 8 pm-performance). `build` writes Delta tables `pmarkets.<kind>` partitioned by `business_date`.

## Step 3. Funds and commitments

`PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.

**From the command line:**

```
python tools/drishti.py private_markets tally pm-fund --by STRATEGY
python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
```

Printed:

```
$ python tools/drishti.py private_markets tally pm-fund --by STRATEGY
BUYOUT                             4
VENTURE                            4
GROWTH                             2
REAL_ESTATE                        2
INFRASTRUCTURE                     2
PRIVATE_CREDIT                     2

$ python tools/drishti.py private_markets tally pm-commitment --by STATUS --sum UNFUNDED_USD
ACTIVE                            32   1,152,447,112.22
```

## Step 4. Calls and distributions

`PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.

**From the command line:**

```
python tools/drishti.py private_markets tally pm-capital-call --by STATUS --sum CALL_AMOUNT_USD
```

Printed:

```
NOTIFIED                          21      90,427,248.92
FUNDED                            12      66,629,481.51
OVERDUE                            4      24,703,511.66
```

## Step 5. Reported NAV and staleness

`PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.

**From the command line:**

```
python tools/drishti.py private_markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD
```

Printed:

```
FINAL                             10     514,199,519.46
PRELIMINARY                        6     554,650,211.40
```

## Step 6. Portfolio companies and multiples

`PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.

**From the command line:**

```
python tools/drishti.py private_markets tally pm-portfolio-company --by SECTOR --sum FAIR_VALUE_USD
```

Printed:

```
LOGISTICS                         20     867,151,252.64
HEALTHCARE                        16   1,196,895,236.18
ENERGY_TRANSITION                 14     844,758,528.98
SOFTWARE                          10     498,977,156.82
CONSUMER                           8     546,794,632.88
REAL_ASSETS                        6     483,153,648.48
INDUSTRIALS                        6     636,025,802.52
```

## Step 7. Pivot and BI

Open a pivot preset: `PMKCCP` (called amount by purpose and status); `PMKPCP` (reported fair value by sector and status); `PMKNVP` (reported nav by status). The BI models are "Commitment review", "Calls and distributions", "Reported value" (`tables/pmarkets/`).

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  calls-by-status:
    title: Calls by purpose and status
    word: PMKCCP
    source: bi.pmarkets_pm_capital_call
    views:
    - id: calls-by-status-default
      rows: [PURPOSE]
      columns: [STATUS]
      values:
      - {measure: Called (USD), as: Called (USD)}
```

## Step 8. Regenerate the sample (build-time)

```
python modules/private_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Bind your administrator's ledger and the general partners' reports; join general partners to `reference_data` parties.
