# Treasury and liquidity

Cash positions, flows, funding, the liquidity ladder, HQLA and LCR/NSFR inputs as supplied

## Kinds

- **Treasury account** (`TLQAC`, kind `liquidity-account`): A cash, nostro, collateral or central-bank account the treasury watches, with its bank, entity and currency.
- **Cash position** (`TLQCP`, kind `cash-position`): An account's opening and closing balance for a value date, and the projected balance the treasury system supplied.
- **Cash flow** (`TLQCF`, kind `cash-flow`): A cash movement on an account for a value date, with its category and settlement status.
- **Funding instrument** (`TLQFN`, kind `funding-instrument`): A deposit, repo, commercial paper, bond or central-bank facility with its notional, maturity and rate as supplied.
- **Liquidity ladder bucket** (`TLQLD`, kind `liquidity-ladder`): One time bucket of the liquidity ladder: inflows, outflows and gaps in US dollars, as the treasury system supplied them.
- **HQLA holding** (`TLQHQ`, kind `hqla-holding`): A holding in the buffer of high-quality liquid assets, with its level, market value, haircut and encumbrance as supplied.
- **Regulatory ratio** (`TLQRT`, kind `regulatory-ratio`): A liquidity ratio (LCR or NSFR) with its numerator and denominator inputs and the ratio as the regulatory-reporting system supplied it.

## Glossary

- **LCR**: Liquidity coverage ratio: high-quality liquid assets over net cash outflows over 30 days, as the reporting system supplies it.
- **NSFR**: Net stable funding ratio: available over required stable funding.
- **HQLA**: High-quality liquid assets.
- **Ladder**: Cash inflows and outflows by time bucket.
- **Nostro**: An account a bank holds with another bank in a foreign currency.
- **Haircut**: A reduction applied to an asset's market value for liquidity purposes, as supplied.
- **Value date**: The date a cash movement takes effect.
