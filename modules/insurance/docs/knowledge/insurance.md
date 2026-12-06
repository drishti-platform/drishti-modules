# Insurance

Policies, exposures, claims, loss triangles as aggregations of supplied claims, and reinsurance treaties

## Kinds

- **A policy as issued** (`INPL`, kind `policy`): A policy as issued.
- **A covered risk or location on a policy** (`INEX`, kind `exposure`): A covered risk or location on a policy.
- **A claim as reported** (`INCL`, kind `claim`): A claim as reported.
- **A payment or reserve movement on a claim** (`INCM`, kind `claim-movement`): A payment or reserve movement on a claim.
- **A reinsurance treaty** (`INTR`, kind `treaty`): A reinsurance treaty.
- **A development triangle cell (derived: aggregation of supplied claim movements)** (`INLT`, kind `loss-triangle`): A development triangle cell (derived: aggregation of supplied claim movements).

## Glossary

- **policy**: a policy as issued
- **exposure**: a covered risk or location on a policy
- **claim**: a claim as reported
- **claim-movement**: a payment or reserve movement on a claim
- **treaty**: a reinsurance treaty
- **loss-triangle**: a development triangle cell (derived: aggregation of supplied claim movements)
- **Loss triangle**: Cumulative paid or incurred amounts by accident period and development period, summed from supplied claim movements; no factors are selected and nothing is projected.
- **Treaty**: A reinsurance contract as supplied.
