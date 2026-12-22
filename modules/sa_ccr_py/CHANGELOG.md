<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# SA-CCR: changes

## 0.1.0: SA-CCR exposure at default, in Python

- The EAD of every derivative netting set under OSFI CAR Chapter 7: EAD = 1.4 × (RC + PFE).
  - Covers the replacement cost margined and unmargined (threshold, MTA, NICA), the PFE multiplier, and the add-ons for interest rate, FX,
    credit, equity and commodity.
  - Uses the supervisory factors, correlations, option volatilities, supervisory delta and maturity factor, with the margin period of risk
    and its floors.
  - Caps a margined set at its unmargined EAD.
- Every parameter is in one file with its OSFI paragraph and its Basel paragraph. Three of them (alpha, the multiplier floor, the supervisory
  duration rate) are what-ifs.
- The page has four tabs, built for a phone first:
  - Capital: the day's EAD with RC, PFE, the add-ons by asset class and the largest netting sets.
  - Explain: one netting set step by step, each formula with its paragraph.
  - Playground: 1 to 50 trades computed again on the server.
  - Files: CSV, JSON Lines and PDF.
- One engine, `sa-ccr`, on the engine host with no Java. The kinds are `saccr-trades`, `saccr-netting-sets` and `saccr-ead`. The output
  `saccr-proxy` gives Banking's exposure what-if and pre-deal check their supervisory scale.
- The command line `python -m sa_ccr kinds|ead|explain|playground|proxy` works without a server.
- Synthetic sample data: 300 netting sets and about 3,000 trades a day over three days.
- Checked against the Basel Committee's worked examples, seven hand-worked netting sets, and the 486 scales Banking computed before.
- Row rules and column masks hold on the page, the JSON API, the files and Ask.
