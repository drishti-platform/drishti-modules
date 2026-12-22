<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# SA-CCR page: the approved mock-up

The approved design is a phone-first page with four tabs: Capital, Playground, Explain and Files. It has two screens.

- **Overview (Capital):**
  - the header "Banking · Counterparty credit · <date>";
  - a card with the total EAD, then replacement cost, PFE and the number of netting sets in three columns, and the line
    "EAD = 1.4 × (RC + PFE) · OSFI CAR ch. 7";
  - a card "Add-ons by asset class" as horizontal bars;
  - a card "Largest netting sets" (name, margined or unmargined, EAD). Tapping one opens it.
- **One netting set (Explain):**
  - the counterparty, the margined flag, and the CSA threshold and MTA;
  - the EAD step by step, each formula on its own line: RC = max(V − C, TH + MTA − NICA, 0); the multiplier; the aggregate add-on;
    PFE = multiplier × add-on; EAD = 1.4 × (RC + PFE);
  - the interest rate hedging sets as bars, with the supervisory factor and correlations, each line linked to its paragraph;
  - the button "Open in playground".

Built: `modules/sa_ccr_py/console/pages/sa_ccr_py_saccr.html` (word `CCRPLAY`). Its walk-through is in `modules/sa_ccr_py/docs/TUTORIAL.md`
and its screenshots are in `modules/sa_ccr_py/docs/img/`.

## Build checklist

| Panel | Contents | Data | Interaction | Status |
|---|---|---|---|---|
| Header and tabs | "Banking · Counterparty credit · <date>"; Capital / Playground / Explain / Files | `saccr-ead` TOTAL row's date | tabs; a date field | built |
| Total card | EAD; RC, PFE, netting sets in three columns; the rule with its paragraph link | `saccr-ead` TOTAL | link to the guide | built |
| Add-ons by asset class | horizontal bars, one per class | `saccr-ead` ASSET_CLASS rows without a netting set | — | built |
| Largest netting sets | name and counterparty, margined or unmargined, EAD; ten largest | `saccr-ead` NETTING_SET rows | tap opens Explain | built |
| Netting set terms | counterparty, margined, threshold, MTA, NICA, EAD | `saccr-ead` NETTING_SET row; `saccr-explain` | type a netting set | built |
| EAD step by step | each step's formula on its own line with the figures and a paragraph chip | `saccr-explain` | chip opens the guide at the paragraph | built |
| IR hedging sets | bars per currency; SF and bucket correlations with the paragraph | `saccr-ead` HEDGING_SET rows (IR) | — | built |
| Open in playground | loads the set into the Playground | `saccr-book` | button | built |
| Playground | tiles EAD, RC, PFE, multiplier; terms grid; trades grid (1–50); add-ons; steps; parameters with three what-ifs | `saccr-playground` | edit, paste, add, remove, reset, what-if | built |
| Files | the day's total, the netting set and its terms, each with CSV, JSON Lines and PDF | record views | links | built |
