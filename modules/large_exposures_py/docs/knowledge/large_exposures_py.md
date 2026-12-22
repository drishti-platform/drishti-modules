# Large exposures

Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation against Tier 1, the 10 % threshold, the 25 % limit (tighter between systemically important banks), exemptions, the largest 20 and an OSFI930-shaped export

## Kinds

- **Large exposure counterparties** (`LECP`, kind `le-counterparties`): Each counterparty with the facts B-2 connects counterparties by: its parent, the voting rights the parent holds, the share of its receipts from the parent, other control and dependence indicators, its systemic status and any exemption.
- **Large exposure exposures** (`LEEX`, kind `le-exposures`): Each exposure to a counterparty as B-2 measures it: its type (on-balance, off-balance, securities financing, derivative, trading, structure, central counterparty), its amount, CCF category or netting set, and its credit risk mitigation with the provider.
- **Tier 1 capital for large exposures** (`LET1`, kind `le-capital`): The reporting bank's Tier 1 capital at each date (CAR Chapter 2) and whether it is a D-SIB or a G-SIB: the base every large exposure is measured against.
- **Large exposures** (`LEX`, kind `large-exposures`): Each counterparty and group of connected counterparties after credit risk mitigation against Tier 1 under OSFI Guideline B-2: the OSFI930 columns, the share of Tier 1, the 10 % threshold, the limit, a breach and the amount over, the rank; each member with why it is in its group.

## How a large exposure is measured

Under OSFI Guideline B-2, Large Exposure Limits; every value is in `python/large_exposures/le-parameters.yaml` with its paragraph.

1. Counterparties are grouped when one controls the other (more than 50 % of the voting rights, or another control indicator, B-2 ¶66) or depends on it economically (50 % or more of its receipts, or another dependence indicator, ¶69); never through an exempt sovereign (¶71).
2. Each exposure is measured (¶17): on-balance at its value net of specific allowances; off-balance × its CCF (at least 10 %); derivatives at their SA-CCR EAD; securities financing before collateral; trading, structures and central counterparties as supplied.
3. Eligible collateral, guarantees, credit derivatives and netting lower the exposure (¶18-24); a guarantor's or collateral issuer's exposure grows by the same amount (¶25). Protection shorter than the exposure counts only as ¶22 allows.
4. Exempt exposures (¶14: the Government of Canada, provinces, 0 % sovereigns, intraday interbank, qualifying CCP clearing ...) are kept and labelled, outside the limit.
5. The exposure after mitigation of each counterparty or group / Tier 1: at or above 10 % is a large exposure (¶3); above the limit is a breach (¶5): 25 %, or 20 % (15 % between G-SIBs) when the group includes a systemically important bank (¶7).
6. Reported (¶4): every large exposure, before and after mitigation, exempt ones that meet the definition, and the 20 largest.

## Where the figures are

- `LEX` (kind `large-exposures`): the total, each group or counterparty alone (ENTITY) and each member with why it is in its group.
- The page `LEXP`: Overview (largest 20, at or above 10 %, the OSFI930 file), a group step by step, the Playground, the files.
- `python -m large_exposures osfi930 --xlsx <file>` writes the two OSFI930 worksheets for the bank's review; nothing is filed.
- Derivatives: the SA-CCR module's EAD by netting set when it is installed; otherwise the EAD the bank supplies, and the step says which.

## Glossary

- **Large exposure**: An exposure to one counterparty or group of connected counterparties at or above 10 % of Tier 1 capital, after credit risk mitigation (OSFI B-2 ¶3).
- **Large exposure limit**: The most a bank may have to one counterparty or group: 25 % of Tier 1; 20 % for a D-SIB's exposure to another D-SIB or a G-SIB, 15 % between G-SIBs (OSFI B-2 ¶7).
- **Group of connected counterparties**: Counterparties joined by control (more than 50 % of the voting rights, or another control indicator) or by economic interdependence, whose exposures count as one (OSFI B-2 ¶63-74).
- **Economic interdependence**: One counterparty's failure would likely bring down the other: 50 % or more of its receipts from it, a large guarantee, a shared funding or repayment source (OSFI B-2 ¶69).
- **Credit risk mitigation**: Eligible collateral, guarantees, credit derivatives and netting that lower an exposure; the provider takes on the same exposure (substitution, OSFI B-2 ¶18-25).
- **Exempt exposure**: An exposure B-2 ¶14 keeps outside the limit (the Government of Canada, provinces, 0 % risk-weight sovereigns, intraday interbank, clearing with a qualifying CCP); still reported.
- **Tier 1 capital**: Common Equity Tier 1 plus Additional Tier 1 capital under CAR Chapter 2: the base of every large exposure share.
- **OSFI930**: The Large Exposures Return D-SIBs file each quarter: connected counterparties and individual counterparties, before and after mitigation, in thousands.
- **Credit conversion factor**: The share of an off-balance sheet amount that counts as exposure: 10 % to 100 % by category, at least 10 % for large exposures.
