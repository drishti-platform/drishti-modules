# Credit portfolio

Loans, ratings, collateral, delinquency and provision inputs as supplied: obligors, facilities, balances, rating events, expected credit loss

## Kinds

- **Credit obligor** (`CRPOB`, kind `credit-obligor`): A borrower with its segment, sector, country and the internal and external ratings the rating systems supplied.
- **Credit facility** (`CRPFC`, kind `credit-facility`): A loan, revolver, mortgage, card or other facility with its commitment, term and status.
- **Credit balance** (`CRPBL`, kind `credit-balance`): A facility's outstanding balance, arrears and the delinquency bucket and stage as supplied for a business date.
- **Rating event** (`CRPRT`, kind `credit-rating-event`): A change of an obligor's rating, with the old and new grade as supplied.
- **Credit provision** (`CRPPV`, kind `credit-provision`): The expected credit loss of a facility with its inputs (exposure, probability of default, loss given default) exactly as the provisioning engine supplied them.
- **Credit collateral** (`CRPCL`, kind `credit-collateral`): A piece of collateral or a guarantee securing a facility, with the value as appraised and supplied.

## Glossary

- **Obligor**: A borrower.
- **Facility**: A credit line, loan or card account.
- **Days past due**: Days since a payment was due and not made, as supplied.
- **Stage**: The impairment stage (1 performing, 2 significant increase in risk, 3 credit-impaired) as supplied.
- **ECL**: Expected credit loss, as the provisioning engine supplies it.
- **PD**: Probability of default, as supplied.
- **LGD**: Loss given default, as supplied.
- **EAD**: Exposure at default, as supplied.
