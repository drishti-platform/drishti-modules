<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# large_exposures_py: data guide

The Large Exposures module measures the bank's exposure to each counterparty and each group of connected counterparties against Tier 1
capital under OSFI Guideline B-2, Large Exposure Limits, and lays the answer out like the OSFI930 Large Exposures Return. It reads three
**supplied** kinds (the counterparties with their connections, the exposures with their mitigation, and Tier 1 capital) and, when the SA-CCR
module is installed, the SA-CCR engine's **computed** `saccr-ead`. It writes one **computed** kind, `large-exposures`. Drishti never prices and
never files: values, collateral after haircuts, look-through and trading book offsetting are the bank's. General rules (JSONL, then Delta, then
connector; `business_date`; as-of; contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `large_exposures_py`. **Lake tables:** `large_exposures_py.le-counterparties`, `large_exposures_py.le-exposures`,
`large_exposures_py.le-capital`, `large_exposures_py.large-exposures`. Presence: R required, O optional. System columns on every table:
`business_date`, `source` and `loaded_at`. **Units:** amounts in the reporting currency (Canadian dollars in the sample), not in thousands;
shares and fractions as fractions (`0.25` is 25 %); times in years. The OSFI930 export turns amounts into thousands and shares into percent.

Every column of a kind must be in its table, even when it is optional. An optional column may be empty on a row, but the table must hold it.
The engine asks for the columns it reads, and a table that lacks one is answered as not found, naming the column. When loading from JSONL,
write each optional field on at least one row of the day.

## le-counterparties (key COUNTERPARTY_ID; id `CP-`; one row per counterparty and business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| COUNTERPARTY_ID | id | R | the counterparty (`^CP-`), as the bank's credit systems name it; the same id as the SA-CCR module's counterparties |
| NAME | text | R | its legal name (OSFI930: Counterparty name) |
| LEI | text | O | its 20-character Legal Entity Identifier; blank when it has none (the export then uses COUNTERPARTY_ID) |
| PARENT_ID | id | O | the counterparty it may be connected to: the one that controls it, or the one it depends on economically (must be in this table) |
| VOTING_SHARE | amount | O | the fraction of its voting rights PARENT_ID holds, 0 to 1: more than 0.5 is control (B-2 ¶66(a)) |
| CONTROL_INDICATOR | code | O | another control test that holds with PARENT_ID: `66B` to `66F` (B-2 ¶66(b)-(f): majority by agreement, ownership or management, common ownership, board appointment, contract) |
| REVENUE_SHARE | amount | O | the fraction of its gross receipts or expenditures from PARENT_ID, 0 to 1: 0.5 or more is economic interdependence (B-2 ¶69(a)) |
| DEPENDENCE_INDICATOR | code | O | another dependence test that holds with PARENT_ID: `69B` to `69G` (B-2 ¶69(b)-(g): a large guarantee, a hard-to-replace buyer, the same repayment source, distress, insolvency, the same funding) |
| CONNECTION_NOTE | text | O | the bank's own words on the connection (kept with the record; the module states its own reason) |
| SIB_STATUS | code | O | `GSIB`, `DSIB` (a Canadian D-SIB that is not a G-SIB) or `NONE` (default): sets the tighter limit (B-2 ¶7) and the OSFI930 indicator |
| EXEMPT_CODE | code | O | an exemption of B-2 ¶14 that covers every exposure to it, `14A` to `14K` (for example `14B` the Government of Canada, `14F` a province) |
| COUNTRY | code | O | its country of incorporation (ISO 3166 alpha-2) |
| INDUSTRY_SYSTEM | text | O | the industry classification system and version (OSFI930), as `NAICS 2022` |
| INDUSTRY_CODE | text | O | its code in that system |

## le-exposures (key EXPOSURE_ID; id `LEE-`; one row per exposure and business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EXPOSURE_ID | id | R | the exposure (`^LEE-` in the shipped sample; a site's own ids are kept as they are) |
| COUNTERPARTY_ID | id | R | the counterparty the exposure is to; it must be in `le-counterparties` the same day |
| EXPOSURE_TYPE | code | R | `ON_BALANCE`, `OFF_BALANCE`, `SFT`, `DERIVATIVE`, `TRADING`, `STRUCTURE` or `CCP_CLEARING` (B-2 ¶16-17, ¶26-62): the OSFI930 column it falls in |
| BOOK | code | O | `BANKING` (default) or `TRADING` |
| AMOUNT | amount | O | ON_BALANCE: the accounting value net of specific allowances and valuation adjustments; OFF_BALANCE: the amount before its CCF; SFT: the exposure before collateral; TRADING, STRUCTURE, CCP_CLEARING: the exposure as the bank measures it (not read for DERIVATIVE) |
| CCF_CATEGORY | code | O | OFF_BALANCE: `COMMITMENT_UCC`, `COMMITMENT`, `TRADE_LC`, `NIF_RUF`, `TRANSACTION_CONTINGENT`, `DIRECT_CREDIT_SUBSTITUTE`, `SECURITIES_LENDING` or `FORWARD_PURCHASE` (CAR Ch.3 §3.3; at least 10 %, B-2 ¶17.2) |
| NETTING_SET_ID | id | O | DERIVATIVE: the netting set whose SA-CCR EAD is the exposure; one row a netting set |
| EAD_SUPPLIED | amount | O | DERIVATIVE: the EAD the bank supplies, used when the SA-CCR engine has no figure for the netting set |
| CRM_TYPE | code | O | `NONE` (default), `FINANCIAL_COLLATERAL`, `GUARANTEE`, `CREDIT_DERIVATIVE` or `NETTING` (B-2 ¶19, ¶23-24) |
| CRM_AMOUNT | amount | O | the value of the mitigation after supervisory haircuts; at most the exposure is recognised |
| CRM_PROVIDER_ID | id | O | the guarantor, the protection seller or the issuer of the collateral: the exposure moves to it by the amount recognised (B-2 ¶25); blank for cash held or netting |
| CRM_ELIGIBLE | flag | O | `false` when the mitigation is not eligible under the standardised approach (B-2 ¶19-20): it is then not recognised (default `true`) |
| CRM_ORIGINAL_YEARS | amount | O | the original maturity of the protection, in years |
| CRM_RESIDUAL_YEARS | amount | O | its residual maturity, in years |
| RESIDUAL_YEARS | amount | O | the exposure's residual maturity, in years: a shorter protection counts as B-2 ¶22 allows |
| EXEMPT_CODE | code | O | an exemption of B-2 ¶14 for this exposure alone, as `14H` (underwriting), `14J` (intraday interbank) or `14K` (clearing with a qualifying CCP) |
| REPORTING_CCY | code | O | the currency of the amounts |

## le-capital (key CAPITAL_ID; id `T1-`; one row per business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CAPITAL_ID | id | R | the capital figure (`^T1-`), as `T1-BANK` |
| TIER1 | amount | R | Tier 1 capital under CAR Chapter 2 at the date, in the reporting currency (B-2 ¶2); above 0 |
| INSTITUTION_TYPE | code | R | the reporting bank: `DSIB` (a Canadian D-SIB) or `GSIB` (a Canadian G-SIB): sets the limits of B-2 ¶7 |
| ENTITY_NAME | text | O | the reporting bank's name |
| REPORTING_CCY | code | O | the currency of the amounts |

## large-exposures (key ROW_ID; id `LEX-`; one row per total, entity and member)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ROW_ID | id | R | `LEX-` + date + `-TOTAL`, `-E-` + the entity, or `-M-` + the counterparty (`^LEX-`) |
| LEVEL | code | R | `TOTAL`, `ENTITY` (a group of connected counterparties, or a counterparty alone) or `MEMBER` (a counterparty of an entity) |
| ENTITY_ID | id | O | the group (`GRP-` + its top counterparty) or the counterparty alone |
| ENTITY_TYPE | code | O | `GROUP` or `COUNTERPARTY` |
| ENTITY_NAME | text | O | the name of the group's top counterparty, or of the counterparty alone |
| COUNTERPARTY_ID | id | O | the counterparty (MEMBER rows, and an entity of one) |
| NAME | text | O | its name |
| LEI | text | O | its LEI |
| MEMBERS | integer | O | how many counterparties the entity holds |
| LINK_REASON | code | O | why the member is in its group: `PARENT` (the top), `CONTROL`, `DEPENDENCE` or `BOTH` |
| LINK_TEST | text | O | the test that holds, in words, with its B-2 paragraph |
| CONNECTION_TYPE | text | O | the entity's connection (OSFI930): control, economic interdependence, or both |
| COMMON_RISK_NAME | text | O | OSFI930's common risk name: the member the bank has the largest exposure to |
| SIB_INDICATOR | integer | O | OSFI930's indicator: 2 a G-SIB in it, 1 a Canadian D-SIB, 0 neither |
| ON_BALANCE, OFF_BALANCE, SFT, DERIVATIVES, TRADING, STRUCTURES, CCP_CLEARING | amount | O | the exposures before mitigation by OSFI930 column, exempt exposures not included (B-2 ¶17) |
| GROSS | amount | O | their sum: the exposure before mitigation |
| CRM_PROVIDER | amount | O | the exposure arising from the counterparty acting as a provider of mitigation (B-2 ¶25) |
| CRM_SFT | amount | O | eligible collateral on securities financing (comprehensive approach) |
| CRM_OTHER | amount | O | other eligible mitigation: collateral, guarantees, credit derivatives, netting |
| NET | amount | O | GROSS + CRM_PROVIDER − CRM_SFT − CRM_OTHER: the exposure after mitigation, subject to the limit |
| EXEMPT_NET | amount | O | exempt exposures after mitigation (B-2 ¶14) |
| EXEMPT_PROVIDER | amount | O | exempt exposures arising from an exempt counterparty acting as a provider of mitigation |
| EXEMPT_TOTAL | amount | O | EXEMPT_NET + EXEMPT_PROVIDER |
| EXEMPT_CODE | code | O | the B-2 ¶14 codes of the counterparty or the entity's members |
| SHARE_OF_TIER1 | amount | O | NET / Tier 1, a fraction |
| GROSS_SHARE_OF_TIER1 | amount | O | GROSS / Tier 1 |
| EXEMPT_SHARE_OF_TIER1 | amount | O | EXEMPT_TOTAL / Tier 1 |
| LIMIT | amount | O | the entity's limit as a fraction of Tier 1: 0.25, or the tighter 0.20 or 0.15 between systemically important banks (B-2 ¶7) |
| LIMIT_PARA | text | O | the paragraph of that limit |
| LARGE | flag | O | NET at or above 10 % of Tier 1 (B-2 ¶3) |
| LARGE_BEFORE_CRM | flag | O | GROSS at or above 10 % of Tier 1 (B-2 ¶4(b)) |
| EXEMPT_LARGE | flag | O | EXEMPT_TOTAL at or above 10 % of Tier 1 (B-2 ¶4(c)) |
| BREACH | flag | O | NET above the limit (B-2 ¶5) |
| OVER_AMOUNT | amount | O | how much NET is above the limit |
| OVER_SHARE | amount | O | the same as a fraction of Tier 1 |
| RANK | integer | O | the entity's place by NET among those with an exposure subject to the limits, largest first |
| IN_LARGEST | flag | O | RANK within the list's length (20 by default, B-2 ¶4(d)) |
| INVESTIGATE | flag | O | a counterparty alone above 5 % of Tier 1: its economic interdependence with others is to be investigated (B-2 ¶68) |
| NOTE | text | O | the breach, a large-before-mitigation-only entity, a parent named without a test, in words |
| TIER1 | amount | O | Tier 1 at the date |
| INSTITUTION_TYPE | code | O | the reporting bank's kind (TOTAL) |
| LARGEST_N | integer | O | the list's length used (TOTAL) |
| ENTITIES | integer | O | how many entities were measured (TOTAL) |
| LARGE_COUNT | integer | O | entities at or above 10 % of Tier 1, subject to the limits or exempt (TOTAL) |
| BREACHES | integer | O | entities over their limit (TOTAL) |
| INDUSTRY_SYSTEM | text | O | the member's industry classification system |
| INDUSTRY_CODE | text | O | its code |
| PARAMS_VERSION | integer | R | the version of `le-parameters.yaml` the figures used |

## Validation and the codes of refusals

The engine refuses a business date it cannot compute whole, in words naming the row, and ends the words with a code. Nothing is skipped
silently and no figure is guessed.

| Code | Problem | Fix |
|---|---|---|
| LEX-D01 | an unknown EXPOSURE_TYPE | one of the seven types above |
| LEX-D02 | an OFF_BALANCE exposure without a CCF category the table holds | fill CCF_CATEGORY |
| LEX-D03 | a DERIVATIVE with neither an SA-CCR EAD for its netting set nor EAD_SUPPLIED | install SA-CCR and load the set, or supply the EAD |
| LEX-D04 | one netting set on two derivative exposures | one row a netting set |
| LEX-D05 | an exposure whose counterparty is not in le-counterparties that day | load the counterparty |
| LEX-D06 | a CRM_PROVIDER_ID not in le-counterparties | load the provider |
| LEX-D07 | an unknown CRM_TYPE | one of the five types above |
| LEX-D08 | a negative AMOUNT, CRM_AMOUNT or EAD_SUPPLIED | fix the amount |
| LEX-D09 | an exemption code B-2 ¶14 does not have | `14A` to `14K` |
| LEX-D10 | an unknown SIB_STATUS | `GSIB`, `DSIB` or `NONE` |
| LEX-D11 | a VOTING_SHARE or REVENUE_SHARE outside 0 to 1 | give a fraction |
| LEX-D12 | a PARENT_ID that is not in le-counterparties, or names the counterparty itself | fix the parent |
| LEX-D13 | an unknown control or dependence indicator | `66B` to `66F`, `69B` to `69G` |
| LEX-D14 | a number column holding text | fix the column named |
| LEX-D15 | a number that is not finite (NaN, infinity) | fix the column named |
| LEX-D16 | no Tier 1 row (or more than one) for the date, or Tier 1 not above 0 | load one le-capital row a date |
| LEX-D17 | an INSTITUTION_TYPE other than `DSIB` or `GSIB` | fix it |
| LEX-D18 | a counterparty row without COUNTERPARTY_ID, or no exposures on the date asked | fill it, or ask a date the lake holds |
| LEX-D19 | the same id twice in one Playground book | give each row its own id |
| LEX-D20 | an entity to explain that is not there | a group id (`GRP-CP-001`) or a counterparty id |
| LEX-D21 | a list length outside 1 to 500 | `largest` from 1 to 500 |

A parameter file that is incomplete, cites no paragraph, or holds an unknown entry is refused at the start, in words naming the entry.

## A sample (JSONL, one object a line)

```json
{"COUNTERPARTY_ID":"CP-001","business_date":"2026-09-30","NAME":"Maple Group Holdings Inc.","LEI":"5493001MAPLEGRP00001","SIB_STATUS":"NONE","COUNTRY":"CA","INDUSTRY_SYSTEM":"NAICS 2022","INDUSTRY_CODE":"551112"}
{"COUNTERPARTY_ID":"CP-002","business_date":"2026-09-30","NAME":"Maple Rail Ltd","PARENT_ID":"CP-001","VOTING_SHARE":0.82,"SIB_STATUS":"NONE","COUNTRY":"CA"}
{"EXPOSURE_ID":"LEE-20260930-00001","business_date":"2026-09-30","COUNTERPARTY_ID":"CP-002","EXPOSURE_TYPE":"ON_BALANCE","BOOK":"BANKING","AMOUNT":250000000.0,"CRM_TYPE":"GUARANTEE","CRM_AMOUNT":60000000.0,"CRM_PROVIDER_ID":"CP-201","RESIDUAL_YEARS":4.0,"CRM_ORIGINAL_YEARS":5.0,"CRM_RESIDUAL_YEARS":4.0}
{"CAPITAL_ID":"T1-BANK","business_date":"2026-09-30","TIER1":9850000000.0,"INSTITUTION_TYPE":"DSIB","ENTITY_NAME":"Drishti Bank","REPORTING_CCY":"CAD"}
```

The shipped sample (`data/testdata/large_exposures_py/<kind>/<kind>.<date>.jsonl.gz`) is written by `tools/generate_data.py`: two quarter ends (at a release also the last 10 business days),
2026-06-30 and 2026-09-30, each with 300 counterparties (about 45 groups of connected counterparties and the rest alone) and about 2,400
exposures of every type. On 2026-09-30 five entities are at or above 10 % of Tier 1, one group is over its limit, one province is exempt and
one G-SIB counts against the tighter 20 % limit. The figures and names are invented. `large-exposures` in the sample is computed by the module's
own engine from the three input kinds; the derivatives' EAD is the SA-CCR sample's for the same netting sets.
