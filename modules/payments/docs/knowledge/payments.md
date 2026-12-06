# Payments

Payment flows, cut-offs, exceptions, settlement positions and fraud flags as supplied

## Kinds

- **Payment cut-off** (`PAYCT`, kind `payment-cutoff`): The daily cut-off time of a rail and currency at its settlement system.
- **Payment** (`PAYPM`, kind `payment`): One payment with its rail, direction, amount, parties, status and cut-off; the fraud score is as the fraud engine supplied it.
- **Payment exception** (`PAYEX`, kind `payment-exception`): A payment that needs attention: missed cut-off, repair, hold, funds, duplicate or format error, with its owner and age.
- **Payment fraud flag** (`PAYFR`, kind `payment-fraud-flag`): A flag the fraud engine put on a payment with its score, reason and disposition, all as supplied.
- **Payment flow** (`PAYFL`, kind `payment-flow`): A day's payments of a rail and currency: count, value, rejects, returns and the straight-through rate as supplied.
- **Payment settlement** (`PAYST`, kind `payment-settlement`): A settlement system's gross and net position for a day, in US dollars as supplied.

## Glossary

- **Rail**: A payment network or scheme: wire, ACH, SEPA, cheque, instant, card.
- **Cut-off**: The time after which a payment is processed the next business day.
- **STP**: Straight-through processing: a payment that needs no manual touch.
- **Exception**: A payment that needs repair or a decision.
- **Settlement**: The final exchange of funds between banks.
- **Return**: A payment sent back by the receiving bank.
- **Fraud flag**: A flag the fraud engine put on a payment.
