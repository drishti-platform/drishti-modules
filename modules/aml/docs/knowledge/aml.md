# Anti-money laundering

Transaction monitoring data, alerts, cases, customer risk ratings and the SAR/STR workflow; scores and alerts are shown as supplied

## Kinds

- **AML customer** (`AMLCU`, kind `aml-customer`): A customer under monitoring with the risk rating the bank's own process supplied.
- **AML account** (`AMLAC`, kind `aml-account`): An account of a customer, with its type, currency and status.
- **AML transaction** (`AMLTX`, kind `aml-transaction`): One monetary transaction of an account, as the core system booked it.
- **AML alert** (`AMLAL`, kind `aml-alert`): An alert raised by the monitoring engine, with its score as the engine supplied it and its state in the review.
- **AML case** (`AMLCS`, kind `aml-case`): An investigation of a customer, grouping alerts, with its owner, priority and outcome.
- **Case decision** (`AMLDC`, kind `aml-case-decision`): A decision on a case made by one person and checked by another (four eyes).
- **Suspicious activity report** (`AMLRP`, kind `aml-report`): A suspicious activity or transaction report (SAR or STR) prepared for a regulator and its filing state.

## Glossary

- **AML**: Anti-money laundering: the controls that detect and report the movement of criminal proceeds.
- **Alert**: A flag the monitoring engine raised on a customer, account or set of transactions, with a score the engine supplied.
- **Case**: An investigation that groups alerts about one customer.
- **SAR**: Suspicious activity report, filed with a financial intelligence unit (US usage).
- **STR**: Suspicious transaction report: the same obligation in other jurisdictions.
- **PEP**: Politically exposed person: a flag the bank supplies for a customer.
- **Four eyes**: A decision made by one person and checked by a different one.
- **Structuring**: A monitoring scenario for amounts kept just under a reporting threshold.
