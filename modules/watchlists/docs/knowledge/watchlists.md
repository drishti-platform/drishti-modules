# Watch lists

Sanctions, politically-exposed-person and internal watch lists as data, joined to parties by supplied identifier; keyed matching only, no fuzzy matching

## Kinds

- **Watch list** (`WLLST`, kind `watchlist`): A published list (sanctions, politically exposed persons, internal) with its authority, version and publication date.
- **List entry** (`WLENT`, kind `watchlist-entry`): One listed person, entity, vessel or aircraft with its programme and status.
- **List identifier** (`WLIDN`, kind `watchlist-identifier`): An identifier of an entry (passport, national id, LEI, IMO ...) with its normalised key: the only basis on which parties are matched.
- **List alias** (`WLALS`, kind `watchlist-alias`): A name an entry is also known by, for display only: the module never matches on a name.
- **Party listing** (`WLMAT`, kind `party-listing`): The 'listed?' answer for a party: an exact match of the party's identifier to a list identifier, with the review state supplied by the screening team.

## Glossary

- **Watch list**: A published list of persons, entities, vessels or aircraft subject to sanctions, extra scrutiny or other restrictions.
- **Entry**: One listed subject.
- **Identifier**: A document or registration number of an entry, such as a passport or an LEI.
- **Keyed matching**: Joining a party to an entry on an identifier that is equal after normalisation; no name is compared.
- **PEP**: Politically exposed person.
- **Delisting**: The removal of an entry from a list.
