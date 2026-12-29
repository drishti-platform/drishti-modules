<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Large exposures: the guide

This guide explains how the module measures the bank's exposure to each counterparty and each group of connected counterparties against Tier 1
capital under OSFI Guideline B-2, Large Exposure Limits, cited as "B-2 ¶n". The module also lays its answer out like the OSFI930 Large Exposures
Return. Each step below gives:

- the formula;
- the parameter it reads from `python/large_exposures/le-parameters.yaml`;
- the paragraph it follows.

The module computes every figure in the worked examples, so each one is a figure the engine gives. Drishti never prices and never files. The
exposures, the collateral values after haircuts, the look-through and the offsetting are the bank's. The module groups, measures, mitigates,
compares and lists them.

Contents:

1. Look at the figures without a server
2. The method, step by step
3. Worked examples: a group, mitigation, an exemption, the sample quarter
4. The parameters
5. The lists and the OSFI930-shaped file
6. The page
7. The Playground
8. The engine on the engine host, and SA-CCR
9. Reading from the lake, and who sees what
10. Known limitations
11. COMMANDS

## 1. Look at the figures without a server

```
cd modules/large_exposures_py/python
python -m large_exposures kinds
python -m large_exposures run --date 2026-09-30
python -m large_exposures explain GRP-CP-001 --date 2026-09-30
python -m large_exposures run --date 2026-09-30 --largest 100
python -m large_exposures osfi930 --date 2026-09-30 --csv-dir ../osfi930 --xlsx ../osfi930/large-exposures.xlsx
python -m large_exposures playground
```

These commands read the module's sample data (`data/testdata/large_exposures_py`) with the same code the engine runs. `--data <folder>` reads
another folder that holds the three input kinds. `--saccr <folder>` reads a folder that holds `saccr-ead/`, the SA-CCR engine's output, and
takes each derivative's exposure from it, for the date asked or the latest date before it (section 8). The `run` command prints:

```
2026-09-30: Tier 1 9,850,000,000, 5 at or above 10 %, 1 breach(es)
  1 GRP-CP-001     Maple Group Holdings Inc.        27.40 %  OVER LIMIT by 236,400,000
  2 CP-201         Northbank AG                     18.90 %
  - CP-202         Province of Ontario              16.20 %  exempt 14F
  3 GRP-CP-203     Atlas Energy Corp                12.70 %
  4 CP-206         Pacific Rail Fund                10.30 %
  5 CP-208         Cedar Bank of Canada              7.55 %
  …
```

## 2. The method, step by step

The engine takes one business date. It reads the counterparties, the exposures and Tier 1 of that date. When the SA-CCR module is installed, it
also reads the SA-CCR engine's exposure at default by netting set. It then takes the steps below for every counterparty and group.

### <a id="b2-2"></a>Step 1. Tier 1 capital (B-2 ¶2)

Every share is a share of Tier 1 capital: Common Equity Tier 1 plus Additional Tier 1, under CAR Chapter 2. The bank supplies Tier 1 in
`le-capital`, one row a date. The same row says whether the bank is a D-SIB or a G-SIB, which sets its limits in step 8. A date without exactly
one Tier 1 row, or with Tier 1 not above 0, is refused (`LEX-D16`).

### <a id="b2-63"></a><a id="b2-66"></a><a id="b2-69"></a><a id="b2-71"></a>Step 2. Groups of connected counterparties (B-2 ¶63-74)

Two counterparties are one group when one controls the other, or when one depends on the other economically. Their exposures then count as one
(¶63-65). The bank supplies, on each counterparty, its `PARENT_ID` and the facts of the tests. The module applies the tests:

| Test | Holds when | Parameter | Paragraph |
|---|---|---|---|
| Control by voting rights | `VOTING_SHARE` > 50 % | `control_voting_share` 0.50 | ¶66(a) |
| Other control | `CONTROL_INDICATOR` is `66B` to `66F`: majority by agreement, ownership or management, common ownership, board appointment, contract | — | ¶66(b)-(f) |
| Dependence by receipts | `REVENUE_SHARE` ≥ 50 % of gross receipts or expenditures | `dependence_revenue_share` 0.50 | ¶69(a) |
| Other dependence | `DEPENDENCE_INDICATOR` is `69B` to `69G`: a large guarantee, a buyer hard to replace, the same repayment source, distress, insolvency, the same funding | — | ¶69(b)-(g) |

Links chain: when A controls B and B controls C, then A, B and C are one group. The group's id is `GRP-` + its top counterparty. Each member
keeps the reason it is in the group: `PARENT` (the top), `CONTROL`, `DEPENDENCE` or `BOTH`, with the test in words. A parent named with no test
that holds is not a link, and the member's note says so.

Two counterparties connected only through an exempt sovereign or a 0 % entity are not grouped (¶71; `exempt_links` lists `14B`, `14D`,
`14E`, `14F` and `14G`). For example, two Crown corporations of one province stay apart.

### <a id="b2-16"></a><a id="b2-17"></a>Step 3. Gross exposure (B-2 ¶16-17, ¶26-62)

Each exposure is measured as B-2 says. Its type sets the OSFI930 column it goes into:

| `EXPOSURE_TYPE` | Measured as | Column |
|---|---|---|
| `ON_BALANCE` | `AMOUNT`, the accounting value net of specific allowances and valuation adjustments (¶17.1) | On-balance |
| `OFF_BALANCE` | `AMOUNT × max(CCF, 10 %)`, the CCF of its `CCF_CATEGORY` from CAR §3.3 (¶17.2; parameters `ccf`, `ccf_floor`) | Off-balance |
| `SFT` | `AMOUNT`, the exposure before collateral; the collateral is mitigation in step 4 (¶17.4) | SFT |
| `DERIVATIVE` | the SA-CCR EAD of its `NETTING_SET_ID` (¶17.3): the SA-CCR engine's figure, else `EAD_SUPPLIED` (section 8) | SA-CCR EAD |
| `TRADING` | `AMOUNT`, the trading book position after the offsetting the bank applies (¶34-46) | Trading |
| `STRUCTURE` | `AMOUNT`, after the look-through the bank applies (¶47-62) | Structures |
| `CCP_CLEARING` | `AMOUNT` (¶29-33) | CCP |

```
gross = on-balance + off-balance × CCF + SFT + derivatives + trading + structures + CCP
```

An exempt exposure (step 5) is not in the gross. It is kept on its own line.

### <a id="b2-18"></a><a id="b2-19"></a><a id="b2-20"></a><a id="b2-22"></a><a id="b2-23"></a><a id="b2-24"></a>Step 4. Credit risk mitigation (B-2 ¶18-24)

Eligible mitigation lowers the exposure by its value (¶18-19, ¶24). There are four kinds:

- `FINANCIAL_COLLATERAL`: collateral, valued after the supervisory haircuts;
- `GUARANTEE`;
- `CREDIT_DERIVATIVE`;
- `NETTING`: on-balance netting (¶23).

The bank supplies the value as `CRM_AMOUNT`, after haircuts. The module takes at most the exposure. The following are not recognised:

- mitigation marked `CRM_ELIGIBLE: false` (¶20);
- protection that does not meet the maturity rules of ¶22.

When the protection is shorter than the exposure, it counts only if its original maturity is at least 1 year and its residual maturity at least
3 months. It then counts as:

```
P × (t − 0.25) / (T − 0.25)        t = the protection's residual maturity, T = min(5, the exposure's residual maturity)
```

The parameter is `crm_maturity` (CAR Chapter 5). Collateral on securities financing goes in the OSFI930 column "Eligible CRM: SFTs"; the other
kinds go in "Eligible CRM: Other".

### <a id="b2-25"></a>Step 4b. The provider takes the exposure (B-2 ¶25)

The bank must recognise an exposure to the provider of the mitigation, by the amount that came off the original exposure. The provider is the
guarantor, the protection seller, or the issuer of the collateral that `CRM_PROVIDER_ID` names. This is substitution. The amount moves to the
provider's own counterparty or group, into the OSFI930 column "Exposures arising from the counterparty acting as a CRM provider". When the
provider is exempt, for example the Government of Canada, it goes to "Exempted exposures, counterparty acting as CRM provider" instead.

```
exposure after mitigation (NET) = gross + as a provider − CRM on SFT − other CRM
```

### <a id="b2-14"></a><a id="b2-15"></a>Step 5. Exempt exposures (B-2 ¶14-15)

An exposure to an exempt counterparty is labelled and kept outside the limit, never hidden. So is an exempt exposure itself. They are
reported (¶4(c)). The codes, from the parameter `exemptions`:

| Code | Exempt | Where |
|---|---|---|
| `14A` | amounts deducted from regulatory capital | exposure |
| `14B` | the Government of Canada and the Bank of Canada | counterparty |
| `14C` | Level 1 high-quality liquid assets | exposure |
| `14D` | sovereigns and their central banks at a 0 % risk weight, in the domestic currency | counterparty |
| `14E` | other entities at a 0 % risk weight | counterparty |
| `14F` | public sector entities treated as their sovereign (Canadian provinces and territories) | counterparty |
| `14G` | multilateral development banks at a 0 % risk weight | counterparty |
| `14H` | underwriting positions held five working days or fewer | exposure |
| `14I` | other TLAC instruments under the market-making exemption | exposure |
| `14J` | intraday interbank exposures | exposure |
| `14K` | exposures to qualifying central counterparties for clearing | exposure |

A code on a counterparty (`EXEMPT_CODE` in `le-counterparties`) exempts every exposure to it. A code on an exposure (`EXEMPT_CODE` in
`le-exposures`) exempts that exposure alone. The entity's `EXEMPT_CODE` lists both kinds.

### <a id="b2-3"></a><a id="b2-4"></a>Step 6. The share of Tier 1 and the reporting threshold (B-2 ¶3-4)

```
share = NET / Tier 1
large            when share ≥ 10 %                 (¶3; parameter reporting_threshold)
large before CRM when GROSS / Tier 1 ≥ 10 %         (¶4(b))
exempt large     when EXEMPT_TOTAL / Tier 1 ≥ 10 %  (¶4(c))
```

The threshold is "equal to or above": 10.00 % exactly is a large exposure.

### <a id="b2-5"></a><a id="b2-7"></a><a id="b2-8"></a>Step 7. The limit and a breach (B-2 ¶5-8)

The limit is 25 % of Tier 1 (`limit_general`). It is tighter between systemically important banks (`sib_limits`). The tighter limit is
taken against the most systemic member of the group (`SIB_STATUS`):

| The bank | The counterparty or group includes | Limit | Paragraph |
|---|---|---|---|
| G-SIB | a G-SIB | 15 % | ¶7.1.1 |
| G-SIB | a Canadian D-SIB | 20 % | ¶7.1.2 |
| G-SIB | neither | 25 % | ¶7.1.3 |
| D-SIB | a G-SIB or a D-SIB | 20 % | ¶7.2.1 |
| D-SIB | neither | 25 % | ¶7.2.2 |

```
breach when NET > limit × Tier 1                     (strictly above: 25.00 % exactly is not a breach)
over   = NET − limit × Tier 1   (OVER_AMOUNT), and as a share of Tier 1 (OVER_SHARE)
```

A breach is to be identified, acted on and reported to OSFI at once (¶8). The module shows it in words, with the amount over.

### <a id="b2-68"></a>Step 8. The rank, the largest N and the ¶68 investigation

The entities with an exposure subject to the limits are ranked by NET, largest first. The first N are the largest list: 20 by default, as
¶4(d) asks (`largest_n`). A request's `largest` (1 to 500) changes N, for example to 100 for an internal review. A counterparty that is in no
group and is above 5 % of Tier 1 is flagged `INVESTIGATE`: its economic interdependence with others is to be investigated thoroughly (¶68,
`interdependence_investigation`).

## 3. Worked examples

### 3.1 A group: the Alder group of the demo book

The demo book (`python/large_exposures/playground-book.yaml`) has Tier 1 of 1,000,000,000, and the bank is a D-SIB. Alder Holdings (CP-A)
holds 80 % of the voting rights of Alder Rail (CP-B): control, ¶66(a). Birch Supplies (CP-C) takes 60 % of its gross receipts from Alder
Holdings: dependence, ¶69(a). So the three are one group, `GRP-CP-A`.

```
python -m large_exposures playground --entity GRP-CP-A
```

| Step | Formula | Value |
|---|---|---|
| Gross (¶16-17) | E1 on-balance 150,000,000 + E2 commitment 100,000,000 × 40 % + E3 on-balance 80,000,000 + E4 SFT 30,000,000 + E5 derivative (EAD supplied) 12,000,000 + E6 on-balance 40,000,000 | 352,000,000 |
| Mitigation (¶18-24) | E3 guarantee 50,000,000 + E4 SFT collateral 25,000,000 + E6 collateral 20,000,000 × (1.25 − 0.25) / (3.25 − 0.25) | − 81,666,667 |
| After mitigation (¶18) | 352,000,000 − 81,666,667 | 270,333,333 |
| Share (¶2, ¶5) | 270,333,333 / 1,000,000,000 | 27.03 % |
| Threshold (¶3-4) | 27.03 % ≥ 10 %; before mitigation 35.20 % | large |
| Limit (¶7.2.2) | 25 % × 1,000,000,000 = 250,000,000; 270,333,333 > 250,000,000 | over by 20,333,333 |

### 3.2 Mitigation: substitution and a maturity mismatch

- **Substitution (¶25).** E3, Alder Rail's loan of 80,000,000, is guaranteed for 50,000,000 by Gamma Bank AG (CP-G), a G-SIB. The 50,000,000
  comes off the Alder group and goes to Gamma Bank AG: 120,000,000 of its own loan + 50,000,000 as a provider = 170,000,000 = 17.00 % of Tier 1.
  Its limit is 20 %, because the bank is a D-SIB and Gamma is a G-SIB (¶7.2.1). It is within the limit. It is alone and above 5 %, so it is
  flagged for the ¶68 investigation.
- **Maturity mismatch (¶22).** E6, Birch Supplies' loan of 40,000,000 with 3.25 years left, is backed by collateral of 20,000,000. The
  collateral's original maturity is 2 years and its residual maturity 1.25 years, so it counts as
  `20,000,000 × (1.25 − 0.25) / (3.25 − 0.25) = 6,666,667`. Protection with less than 3 months left, or an original maturity under 1 year,
  would count as nothing.
- **Not eligible (¶20).** Mark the collateral `CRM_ELIGIBLE: false` in the Playground and the 6,666,667 is not recognised: the group rises to
  27.70 %.

### 3.3 An exemption: the Province of Ontario

The Province of Ontario (CP-P) has `EXEMPT_CODE: 14F` (¶14(f)). Its loan of 180,000,000 is exempt. NET is 0, so it has no rank and cannot
breach. `EXEMPT_TOTAL` is 180,000,000, which is 18.00 % of Tier 1, so it is an exempt large exposure (¶4(c)). It is listed and labelled
"Exempt". Two counterparties connected only through the Province would not be grouped (¶71).

```
python -m large_exposures playground --entity CP-P
…  6. Exempt exposures: after mitigation 180,000,000 + as a provider 0 = 180,000,000 (18.00 % of Tier 1) [B-2 ¶14-15]
```

### 3.4 The sample quarter: Maple Group

The sample's 2026-09-30 has Tier 1 of 9,850,000,000, and the bank is a D-SIB. Maple Group Holdings Inc. (CP-001) tops a group of 12:

- 8 members are controlled, by voting rights or a control indicator;
- 3 members are dependent, two by receipts and Maple Packaging Co. by a buyer hard to replace (¶69(c)).

```
python -m large_exposures explain GRP-CP-001 --date 2026-09-30
```

The figures:

- gross is 3,378,240,145;
- mitigation is 679,340,145. Of that, 120,000,000 is a guarantee moved to Northbank AG and 109,625,036 is collateral issued by the Government
  of Canada, after its maturity mismatch;
- after mitigation the group is 2,698,900,000 = 27.40 % of Tier 1;
- its limit is 25 % (¶7.2.2), so it is over by 236,400,000, or 2.40 % of Tier 1.

On 2026-06-30 the same group was 24.93 %, within its limit.

## 4. The parameters

Every value is in `python/large_exposures/le-parameters.yaml`, and each one cites its B-2 paragraph (or CAR, or the OSFI930 instructions). A
value marked `ours: true` is the module's own choice. A file that lacks an entry, holds an unknown one, or cites nothing is refused at the start.
A request's `parameters-file` names another file in the same form.

| Parameter | Value | Paragraph |
|---|---|---|
| `reporting_threshold` | 0.10 | ¶3 |
| `limit_general` | 0.25 | ¶7.1.3, ¶7.2.2 |
| `sib_limits` | G-SIB: 0.15 vs G-SIB, 0.20 vs D-SIB; D-SIB: 0.20 vs either | ¶7.1.1, ¶7.1.2, ¶7.2.1 |
| `largest_n` | 20 | ¶4(d) |
| `interdependence_investigation` | 0.05 | ¶68 |
| `control_voting_share` | 0.50 (more than) | ¶66(a) |
| `dependence_revenue_share` | 0.50 (at least) | ¶69(a) |
| `ccf_floor` | 0.10 | ¶17.2 |
| `ccf` | the CAR §3.3 factors by category | ¶17.2 |
| `crm_maturity` | original ≥ 1 year, residual ≥ 3 months, cap 5 years | ¶22 |
| `crm_types` | the kinds; which substitute | ¶19, ¶23-25 |
| `exemptions` | 14A to 14K | ¶14, ¶15 |
| `exempt_links` | 14B, 14D, 14E, 14F, 14G | ¶71 |
| `exposure_types` | the seven types and their columns | ¶16-17 |
| `sib_indicator` | NONE 0, DSIB 1, GSIB 2 | OSFI930 instructions |
| `what_if` (ours) | `reporting_threshold`, `limit_general` | — |

## 5. The lists and the OSFI930-shaped file

The kind `large-exposures` holds three levels:

- one TOTAL row: Tier 1, the list length, how many entities, how many large, how many breaches;
- one ENTITY row per group or counterparty alone: the OSFI930 columns, the share, the limit, the breach, the rank;
- one MEMBER row per counterparty of an entity: its own figures and why it is in the group.

The page and the command line show three lists of it:

- **Largest N:** `IN_LARGEST`, plus any large or exempt-large entity beyond it.
- **≥ 10 % of Tier 1:** `LARGE` or `EXEMPT_LARGE`.
- **OSFI930 file:** the engine's output `le-osfi930`, laid out like the return's two worksheets.

The **Connected Counterparties** worksheet has one row per reported entity: common risk name and identifier (LEI, else the id), DSIB/GSIB
indicator, connection type, the seven columns before mitigation, the total before mitigation, as a provider, eligible CRM on SFTs and other,
the aggregate subject to the limits, its % of Tier 1, the exempt columns, and comments.

The **Individual Counterparties** worksheet has each member of a reported entity with the same columns. Members below 0.1 % of Tier 1 are
summed in one "Other" row per entity, as the return's instructions say.

An entity is reported when it is any of these:

- large;
- large before mitigation;
- exempt large;
- in the largest N.

Amounts are in thousands of the reporting currency and shares in percent. The file is for the bank's own review: the module files nothing.

```
python -m large_exposures osfi930 --date 2026-09-30 --csv-dir ../osfi930 --xlsx ../osfi930/large-exposures.xlsx
```

The XLSX holds both worksheets. It is written with the standard library and gives the same bytes each time. The page's "Download CSV" gives
the worksheet on screen.

## 6. The page

Open the page from the menu (Large exposures), with the word `LEXP`, or at `/m/large_exposures_py/concentration`. It is built for a phone first.

- **Overview.** The header reads "Banking · Concentration · quarter end <date>". The switches are Largest 20, ≥ 10 % of Tier 1 and OSFI930 file.
  Three tiles follow:
  - Tier 1, in millions;
  - the number at or above 10 %;
  - the number of breaches.

  The card "% of Tier 1 · after mitigation" has one bar per counterparty or group, with lines at 10 % (report) and at the limit. A breach is
  drawn in the warning tone and labelled "Over 25 % limit"; an exempt one is labelled "Exempt". The note under it reads "List size is a
  setting: 20 by default (OSFI B-2), e.g. 100 for an internal review", with a field to change it and a quarter-end date. Tapping a line opens
  the Group tab.
- **Group.**
  - The share of Tier 1 in large type, with "x % over the 25 % limit" when it breaches.
  - Gross exposure → credit risk mitigation → exposure after mitigation, each with its formula line and paragraph.
  - The members as bars, each with its reason (parent, control, dependence), and "Show all N members".
  - The card "Why grouped", in words with the B-2 tests.
  - Every step of section 2.
- **Playground.** Section 7.
- **Files.** Links to the quarter's records. Each record view has a Download menu (CSV, JSON Lines) and Print (PDF), made for the reader's role.

The page computes nothing itself. Every figure is a cell of the engine's answer, and the page draws it with Elements (`drishti-chart`,
`drishti-grid`).

**A note on a counterparty's connection.** A counterparty's own page (`LECP CP-001`) has the form **Note on the connection**: the bank's words
on why the counterparty is, or is not, connected to its parent (`CONNECTION_NOTE`, B-2 ¶66 and ¶69). Sending it needs a reason; the note is
kept on the record as a correction once another person approves it (never the sender). The same change is the module's action
`le-counterparty.note-connection` (`actions:` in `module.yaml`), the one way a screen or a generated application asks for it: the server offers
it only to a person who may edit the field, checks the request again and answers in words.

## 7. The Playground

The Playground computes a book of up to 50 counterparties and 50 exposures, with its Tier 1, on the server again whenever the book changes. It
opens with the demo book of section 3. You can:

- edit any cell of Tier 1, the counterparties or the exposures;
- paste cells from a spreadsheet;
- add or remove a row;
- change the two what-if parameters, `reporting_threshold` (0.01 to 0.5) and `limit_general` (0.01 to 1), in the Parameters grid. The file is
  never changed.

The answer shows:

- each group and counterparty with its members;
- each exposure with its CCF, gross, mitigation and provider;
- the steps for the largest entity, or for the one you click;
- every parameter in use with its paragraph.

A row that cannot be computed is refused in words that name it, with its code. For example: `exposure row 3: AMOUNT must be a number (found
'lots') [LEX-D14]`. The engine's outputs are `le-playground` (`book-from`: `demo` or `given`, with `capital`, `counterparties`, `exposures`,
`entity`) and `le-demo-book`, the rows to edit. A Playground needs no data loaded.

## 8. The engine on the engine host, and SA-CCR

The engine `large-exposures` (class `large_exposures.engines:LargeExposures`) runs on the engine host through the Python worker shell, with no
Java. `module.yaml` names it (`engines.python`). `tools/refresh_engines.py` writes three files from the package and the contracts:

- `python/large_exposures/schema.py`;
- the descriptor, `engines/descriptors/large-exposures.engine.yaml`;
- the settings, `engines/large-exposures.yaml`.

`--check` fails when any of them is stale.

| Output | Needs | Params | Rows |
|---|---|---|---|
| `large-exposures` | the three input kinds; `saccr-ead` optional | `as-of` (blank: the latest), `parameters-file`, `largest` | TOTAL, ENTITY, MEMBER (section 5) |
| `le-explain` | the same | `entity`, `as-of`, `largest`, what-ifs | the steps of one group or counterparty |
| `le-osfi930` | the same | `as-of`, `largest` | the two worksheets |
| `le-playground` | none | `book-from`, `capital`, `counterparties`, `exposures`, `entity`, `largest`, what-ifs | the Playground's answer |
| `le-demo-book` | none | — | the demo book as rows to edit |

**Derivatives and the SA-CCR module.** A derivative's exposure is its netting set's SA-CCR EAD (¶17.3). When the SA-CCR module (`sa_ccr_py`)
is installed and on, the host hands this engine the SA-CCR engine's stored output `saccr-ead`, which is that engine's answer by engine id. The
engine then takes each netting set's EAD from it, for the business date or the latest date before it. When that module is not installed, or has
no figure for a netting set, the engine uses the `EAD_SUPPLIED` the bank gives on the exposure, and the Gross exposure step says which:
"36 netting sets at the sa-ccr engine's EAD (2026-09-30)" or "36 at the EAD supplied (the SA-CCR module is not installed)". A derivative with
neither is refused (`LEX-D03`). In the sample, the supplied EAD is the SA-CCR sample's own, so the figures are the same either way.

The worker-shell options (worker count, timeouts, memory) are in `engines/large-exposures.yaml`. A site's `config/engines/large-exposures.yaml`
sits above them.

## 9. Reading from the lake, and who sees what

The engine reads its inputs as the person who asks, so their row rules hold on every way out. For example, a rule on
`le-counterparties` and `large-exposures` by `COUNTERPARTY_ID` shows a person the rows of those counterparties only. A record of another
counterparty is answered as one that does not exist, on its page and in the explanation handed to Ask. The raw record and the CSV, JSON Lines
and PDF of a record's view are refused to a limited view. Column masks apply as on every other kind. A role that may not open
`large-exposures` is refused on each way out. The module's server test proves each of these cells.

Ask is handed the record's own explanation (`/views/<kind>/<id>/explain`) and the module's knowledge page (`docs/knowledge/large_exposures_py.md`,
with the glossary in `docs/knowledge/glossary.yaml`).

## 10. Known limitations

- The look-through of funds and securitisations (¶47-62) and the trading book offsetting (¶34-46) are the bank's. The module takes those
  exposures as supplied.
- Collateral is supplied after supervisory haircuts. The module checks its maturity (¶22) but not its eligibility; `CRM_ELIGIBLE` is the
  bank's word.
- Groups come from the connections the bank supplies (a parent and the facts of the tests). The module does not discover connections.
- Exposures to central counterparties for default fund contributions (¶29-33) are measured as supplied.
- The Playground holds at most 50 counterparties and 50 exposures.
- The OSFI930-shaped file is for review: it is not the return, and nothing is filed.
- Each input table must hold every column of its kind. An optional column may be empty on a row, but a missing column is answered as not
  found (the data guide).
- The data shipped with the module is synthetic: 300 counterparties and about 2,400 exposures at each of two quarter ends.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `LargeExposures` | `LEX` | `large-exposures` | `le-counterparties`, `le-exposures`, `le-capital` | Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation, against Tier 1, its threshold and its limit. | `LargeExposures('Alder group, Tier 1 1,000,000,000: gross 352,000,000, mitigation 81,666,667; share of Tier 1 after mitigation') = 0.27033333` |

<!-- commands:end -->

The command line without a server is in section 1.
