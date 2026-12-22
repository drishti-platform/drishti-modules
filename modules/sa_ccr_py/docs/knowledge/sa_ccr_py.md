# SA-CCR

SA-CCR exposure at default per netting set under OSFI CAR Chapter 7 (replacement cost, PFE multiplier, add-ons by asset class, collateral and margin) from supplied trades; also the supervisory factor of the exposure what-if and pre-deal proxy

## Kinds

- **SA-CCR netting sets** (`CCRNS`, kind `saccr-netting-sets`): The margin terms of each netting set as SA-CCR reads them: margined or not, threshold, MTA, NICA, variation margin held, MPOR and margin frequency.
- **SA-CCR trades** (`CCRTR`, kind `saccr-trades`): The derivative trades of each netting set with the attributes SA-CCR reads: asset class, hedging set, notional, the times S, E, M and T, the option inputs and the mark-to-market.
- **SA-CCR exposure at default** (`SACCR`, kind `saccr-ead`): The SA-CCR exposure at default of one business date under OSFI CAR Chapter 7: the total, each counterparty, each netting set (RC, add-on, multiplier, PFE, EAD) and each asset class and hedging set's add-on.

## Glossary

- **SA-CCR**: The standardised approach for counterparty credit risk: the exposure at default of a netting set is alpha (1.4) times the replacement cost plus the potential future exposure.
- **EAD**: Exposure at default: 1.4 × (RC + PFE) for a netting set; for a margined set at most its unmargined EAD.
- **Replacement cost**: RC: what replacing the trades would cost if the counterparty defaulted today, after collateral; for a margined set at least the threshold plus the MTA minus the NICA.
- **PFE**: Potential future exposure: the PFE multiplier times the aggregate add-on.
- **Add-on**: The supervisory measure of how far a hedging set's value may move: the supervisory factor times its effective notional, combined across entities with prescribed correlations.
- **PFE multiplier**: Recognises over-collateralisation and negative value: min(1, 5% + 95% × exp((V − C) / (2 × 95% × AddOn))).
- **Hedging set**: Trades whose risks may offset: one currency for interest rate, one pair for FX, all credit, all equity, and four commodity groups.
- **Supervisory duration**: SD = (exp(−0.05 S) − exp(−0.05 E)) / 0.05: turns an interest rate or credit notional into its adjusted notional.
- **Maturity factor**: MF: √(min(M, 1 year) / 1 year) for an unmargined set, 1.5 × √(MPOR / 250) for a margined set.
- **NICA**: Net independent collateral amount: the collateral held that does not move with the value of the trades, minus that posted.
- **MPOR**: Margin period of risk: the business days between the last margin exchange and the close-out; floors of 10, 5 or 20 days.
