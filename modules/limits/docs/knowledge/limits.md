# Limits

A limit on any measure at any scope: utilisation, headroom and breaches, with four-eyes limit requests

## Kinds

- **Limit scope** (`LMTSC`, kind `limit-scope`): A place a limit applies to (firm, desk, book, counterparty, country, sector) with its parent, so scopes form a tree.
- **Limit** (`LMTDF`, kind `limit-definition`): A limit on a named measure at a scope: its value, type, owner and validity.
- **Limit utilisation** (`LMTUT`, kind `limit-utilisation`): A limit's daily usage: the measured value as supplied by the measuring system, the limit, the utilisation and the headroom.
- **Limit breach** (`LMTBR`, kind `limit-breach`): A day on which a limit was exceeded, with the excess, its owner and the state of the follow-up.
- **Limit request** (`LMTRQ`, kind `limit-request`): A request to raise, lower or temporarily exceed a limit, made by one person and approved by another (four eyes).

## Glossary

- **Limit**: A bound on a measure at a scope.
- **Utilisation**: The measure as a share of its limit, as the measuring system supplies it.
- **Headroom**: What is left under the limit.
- **Breach**: A day on which the measure exceeded the limit.
- **Hard limit**: A limit that must not be exceeded; a soft limit may be, with approval.
- **Early warning**: A trigger below the limit that asks for attention.
- **Scope**: Where a limit applies: firm, desk, book, counterparty, country, sector.
