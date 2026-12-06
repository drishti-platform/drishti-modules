<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# watchlists: data guide

> **Built in 0.1.0** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts (`packs/watchlists/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `watchlists`. **Lake tables:** `watchlists.watchlist`, `watchlists.watchlist-entry`, `watchlists.watchlist-identifier`, `watchlists.watchlist-alias`, `watchlists.party-listing`.
Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. 

## watchlist (key LIST_ID; id `WLS-<...>`; dated snapshot)

A published list (sanctions, politically exposed persons, internal) with its authority, version and publication date. One row per watch list per business date, keyed by LIST_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| LIST_ID | id | R | List id: WLS- and a code |
| NAME | text | R | List name |
| LIST_TYPE | code | R | SANCTIONS, PEP, ADVERSE_MEDIA or INTERNAL (one of `SANCTIONS`, `PEP`, `ADVERSE_MEDIA`, `INTERNAL`) |
| AUTHORITY | text | R | Who publishes it (invented in the sample) |
| JURISDICTION | code | R | Country or bloc of the authority |
| PUBLISHED_ON | date | R | Date of this version |
| VERSION | text | R | The authority's version label |

## watchlist-entry (key ENTRY_ID; id `WLE-<...>`; dated snapshot)

One listed person, entity, vessel or aircraft with its programme and status. One row per list entry per business date, keyed by ENTRY_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ENTRY_ID | id | R | Entry id: WLE- and a number |
| LIST_ID | id | R | The list it belongs to (link to `watchlist`) |
| ENTRY_TYPE | code | R | INDIVIDUAL, ENTITY, VESSEL or AIRCRAFT (one of `INDIVIDUAL`, `ENTITY`, `VESSEL`, `AIRCRAFT`) |
| PRIMARY_NAME | text | R | The primary listed name (invented in the sample) |
| PROGRAMME | text | R | The sanctions programme or regime |
| COUNTRY_ISO2 | code | R | Country on the listing (joins to geography) |
| LISTED_ON | date | R | Date listed |
| DELISTED_ON | date | O | Date delisted |
| STATUS | code | R | ACTIVE or DELISTED (one of `ACTIVE`, `DELISTED`) |

Rules checked by `verify`: an entry is delisted after it is listed.

## watchlist-identifier (key IDENTIFIER_ID; id `WLI-<...>`; dated snapshot)

An identifier of an entry (passport, national id, LEI, IMO ...) with its normalised key: the only basis on which parties are matched. One row per list identifier per business date, keyed by IDENTIFIER_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| IDENTIFIER_ID | id | R | Identifier id: WLI- and a number |
| ENTRY_ID | id | R | The entry (link to `watchlist-entry`) |
| ID_TYPE | code | R | PASSPORT, NATIONAL_ID, LEI, IMO, TAX_ID or REGISTRATION_NO (one of `PASSPORT`, `NATIONAL_ID`, `LEI`, `IMO`, `TAX_ID`, `REGISTRATION_NO`) |
| ID_VALUE | text | R | The identifier as listed |
| ID_KEY | text | R | The normalised key: upper case, letters and digits only |
| ISSUING_COUNTRY | code | O | Country that issued it |

## watchlist-alias (key ALIAS_ID; id `WLA-<...>`; dated snapshot)

A name an entry is also known by, for display only: the module never matches on a name. One row per list alias per business date, keyed by ALIAS_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ALIAS_ID | id | R | Alias id: WLA- and a number |
| ENTRY_ID | id | R | The entry (link to `watchlist-entry`) |
| ALIAS_NAME | text | R | The alias (invented in the sample) |
| QUALITY | code | R | STRONG or WEAK, as the list says (one of `STRONG`, `WEAK`) |

## party-listing (key MATCH_ID; id `WLM-<...>`; business_date; every view audited)

The 'listed?' answer for a party: an exact match of the party's identifier to a list identifier, with the review state supplied by the screening team. One row per party listing per business date, keyed by MATCH_ID.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| MATCH_ID | id | R | Match id: WLM- and a number |
| PARTY_ID | text | R | The party's id in reference_data or the customer system (supplied) |
| ENTRY_ID | id | R | The list entry whose identifier matched (link to `watchlist-entry`) |
| ID_TYPE | code | R | The type of the matched identifier (one of `PASSPORT`, `NATIONAL_ID`, `LEI`, `IMO`, `TAX_ID`, `REGISTRATION_NO`) |
| ID_VALUE | text | R | The party's identifier as supplied |
| MATCH_BASIS | code | R | Always IDENTIFIER_EXACT: the module matches on a normalised identifier only (one of `IDENTIFIER_EXACT`) |
| MATCHED_ON | date | R | Date the match was found |
| REVIEW_STATUS | code | R | UNDER_REVIEW, CONFIRMED_LISTED or CLEARED, as the screening team supplied (one of `UNDER_REVIEW`, `CONFIRMED_LISTED`, `CLEARED`) |
| REVIEWER_ID | text | O | Who reviewed it |

## Keys, partitioning, history and contracts

- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.
- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.
- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).
- Supplied figures stay as supplied: REVIEW_STATUS is the screening team's; the module decides nothing. A party with no listed identifier is simply absent from `party-listing`; that is not a statement that the party is clear.

## Joins to other modules

- `party-listing.PARTY_ID` is the party id of `reference_data` (or the customer system); the module joins parties to entries by `ID_TYPE` plus the normalised `ID_VALUE` only.
- `watchlist-entry.ENTRY_ID` is the key the `aml`, `fraud` and `fcu` modules carry in `LIST_ENTRY_REF`.
- `COUNTRY_ISO2` joins to `geography.country`.

## Sources and refresh

The authorities publish the real lists (for example the OFAC, UN, EU and OSFI lists); a site loads them as JSONL with its own refresh script. Their terms are to be confirmed in the public-data audit before any real list is committed or shown externally. Nothing real is committed here: the generator makes invented lists. The `party-listing` rows come from the module's exact-identifier join (`watchlists match`).

## Loading

The generator writes `<test-data folder>/watchlists/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in `${module.dir}/data/testdata/watchlists/<kind>/`. `python tools/drishti.py watchlists build --lake <folder>` loads the Delta tables `watchlists.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `watchlists-store` serves them. Tested with the demo connector off. Example line (`watchlist`, from the shipped data):

```json
{"LIST_ID":"WLS-SANC-A","NAME":"Synthetic sanctions list A","LIST_TYPE":"SANCTIONS","AUTHORITY":"Synthetic Authority A","JURISDICTION":"US","PUBLISHED_ON":"2026-09-03","VERSION":"6.8","business_date":"2026-11-23","source":"synthetic"}
```

## Sample data volumes

| Table | Rows | Dates |
|---|---|---|
| watchlist | 10 | 2 (2026-11-23 to 2026-12-06) |
| watchlist-entry | 120 | 2 (2026-11-23 to 2026-12-06) |
| watchlist-identifier | 178 | 2 (2026-11-23 to 2026-12-06) |
| watchlist-alias | 124 | 2 (2026-11-23 to 2026-12-06) |
| party-listing | 58 | 14 (2026-11-23 to 2026-12-06) |

Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. Tests never need a key or a network.
