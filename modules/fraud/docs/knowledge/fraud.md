# Fraud

Fraud events, alerts, rule hits, investigator queues, chargebacks and losses for card, account, application and payment fraud; scores as supplied

## Kinds

- **Fraud event** (`FRDEV`, kind `fraud-event`): A card, account, application, payment or cheque event the fraud engine looked at, with the score and disposition as supplied.
- **Fraud alert** (`FRDAL`, kind `fraud-alert`): An alert on an event, in an investigator queue, with its analyst and, for a confirmed fraud, a second reviewer.
- **Rule hit** (`FRDRH`, kind `fraud-rule-hit`): One rule that fired on an alert, with the weight and action the rule engine supplied.
- **Investigator queue** (`FRDQU`, kind `fraud-queue`): A work queue of fraud alerts with its team, skill and service-level target.
- **Chargeback** (`FRDCB`, kind `fraud-chargeback`): A chargeback received against a fraud event, with its reason code, deadline and status.
- **Fraud loss** (`FRDLS`, kind `fraud-loss`): A booked loss against a confirmed fraud event, as the finance system supplied it.

## Glossary

- **Fraud event**: A card, account, application, payment or cheque event the fraud engine looked at.
- **Disposition**: The outcome of an event as the source supplied it: genuine, suspected, under review or confirmed fraud.
- **Chargeback**: A dispute the card scheme or the customer's bank raises on a payment.
- **Rule hit**: One rule of the rule engine that fired on an alert.
- **Queue**: A work list of alerts for a team of investigators, with a service-level target.
- **Account takeover**: A third party taking control of a customer's account.
- **Card not present**: A card payment made without the physical card, for example online.
