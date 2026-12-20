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
python tools/drishti.py module add private_markets-<version>.dmod --reason "add private_markets"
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

**In the UI:** Admin, Lakes lists the loaded `private_markets` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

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

**YAML:** bind the lake in your `.ini`:

```ini
[lake.pmarkets]
root = <lake folder>
```

`verify` prints the rows per kind (16 pm-fund, 32 pm-commitment, 37 pm-capital-call, 10 pm-distribution, 16 pm-nav-report, 80 pm-portfolio-company, 8 pm-performance). `build` writes Delta tables `pmarkets.<kind>` partitioned by `business_date`.

## Step 3. Funds and commitments

**In the UI:** `PMKFD PFD-0001` shows a fund; `PMKCM PCM-00001` an investor's commitment and the unfunded amount as reported.

The `pm-fund` record page (example `PMKFD PFD-0001`) shows: Name, Strategy, Vintage year, Currency, Gp name. The `pm-commitment` record page (example `PMKCM PCM-00001`) shows: Investor name, Committed usd, Commitment date, Unfunded usd, Status.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-fund
mnemonic: PMKFD
key: [FUND_ID]
id-pattern: [^PFD-]
dated-by: business_date
fields:
  - {name: FUND_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: STRATEGY, type: text, presence: required, enum: [BUYOUT, VENTURE, GROWTH, REAL_ESTATE, INFRASTRUCTURE, PRIVATE_CREDIT]}
  - {name: VINTAGE_YEAR, type: integer, presence: required}
---
kind: pm-commitment
mnemonic: PMKCM
key: [COMMITMENT_ID]
id-pattern: [^PCM-]
dated-by: business_date
fields:
  - {name: COMMITMENT_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: INVESTOR_NAME, type: text, presence: required}
  - {name: COMMITTED_USD, type: amount, presence: required}
```

## Step 4. Calls and distributions

**In the UI:** `PMKCC <id>` shows a call with its notice and due dates; overdue calls are what the Home counts. `PMKDS <id>` shows a distribution and its type.

The `pm-capital-call` record page (example `PMKCC PCC-00009`) shows: Notice date, Due date, Call amount usd, Purpose, Status. The `pm-distribution` record page (example `PMKDS PDS-00004`) shows: Payment date, Amount usd, Distribution type.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-capital-call
mnemonic: PMKCC
key: [CALL_ID]
id-pattern: [^PCC-]
dated-by: business_date
fields:
  - {name: CALL_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: NOTICE_DATE, type: date, presence: required}
  - {name: DUE_DATE, type: date, presence: required}
---
kind: pm-distribution
mnemonic: PMKDS
key: [DISTRIBUTION_ID]
id-pattern: [^PDS-]
dated-by: business_date
fields:
  - {name: DISTRIBUTION_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: PAYMENT_DATE, type: date, presence: required}
  - {name: AMOUNT_USD, type: amount, presence: required}
```

## Step 5. Reported NAV and staleness

**In the UI:** `PMKNV <id>` shows the NAV the general partner reported for the quarter-end and the days it took to arrive.

The `pm-nav-report` record page (example `PMKNV PNV-00009-20261124`) shows: Report date, Received on, Reported nav usd, Report status, Stale days.

**From the command line:**

```
python tools/drishti.py private_markets tally pm-nav-report --by REPORT_STATUS --sum REPORTED_NAV_USD
```

Printed:

```
FINAL                             10     514,199,519.46
PRELIMINARY                        6     554,650,211.40
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: pm-nav-report
mnemonic: PMKNV
key: [NAV_REPORT_ID]
id-pattern: [^PNV-]
dated-by: business_date
fields:
  - {name: NAV_REPORT_ID, type: id, presence: required}
  - {name: COMMITMENT_ID, type: id, presence: required, link: pm-commitment}
  - {name: REPORT_DATE, type: date, presence: required}
  - {name: RECEIVED_ON, type: date, presence: required}
```

## Step 6. Portfolio companies and multiples

**In the UI:** `PMKPC <id>` shows cost and reported fair value; `PMKPF <id>` TVPI, DPI, RVPI and IRR as reported.

The `pm-portfolio-company` record page (example `PMKPC PPC-00001`) shows: Name, Sector, Country iso2, Investment date, Invested usd. The `pm-performance` record page (example `PMKPF PMP-0001`) shows: As of date, Tvpi, Dpi, Rvpi, Net irr pct.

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

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: pm-portfolio-company
mnemonic: PMKPC
key: [COMPANY_ID]
id-pattern: [^PPC-]
dated-by: business_date
fields:
  - {name: COMPANY_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: NAME, type: text, presence: required}
  - {name: SECTOR, type: text, presence: required, enum: [SOFTWARE, HEALTHCARE, INDUSTRIALS, CONSUMER, ENERGY_TRANSITION, LOGISTICS, REAL_ASSETS]}
---
kind: pm-performance
mnemonic: PMKPF
key: [PERFORMANCE_ID]
id-pattern: [^PMP-]
dated-by: business_date
fields:
  - {name: PERFORMANCE_ID, type: id, presence: required}
  - {name: FUND_ID, type: id, presence: required, link: pm-fund}
  - {name: AS_OF_DATE, type: date, presence: required}
  - {name: TVPI, type: amount, presence: required}
```

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `PMKCCP` (called amount by purpose and status); `PMKPCP` (reported fair value by sector and status); `PMKNVP` (reported nav by status). The BI models are "Commitment review", "Calls and distributions", "Reported value" (`tables/pmarkets/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py private_markets tally <kind> --by <FIELD>`, as in the earlier steps.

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

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/private_markets/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Bind your administrator's ledger and the general partners' reports; join general partners to `reference_data` parties.
