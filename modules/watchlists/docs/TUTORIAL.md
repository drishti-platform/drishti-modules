<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# watchlists: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and see lists and entries, then ask which parties carry a listed identifier. Steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**In the UI:** Admin, Modules, Available, `watchlists`, Install; then switch it on in your module list.

**From the command line:**

```
python tools/drishti.py module add watchlists-<version>.dmod --reason "add watchlists"
python tools/drishti.py module list
```

**YAML:** the module declares what it provides and what it only prefers (`module.yaml`):

```yaml
id: watchlists
landing: "home:watchlists"
requires:
  optional:
    reference_data: ">=1.0 <2"
    identifiers: ">=0.1 <1"
    geography: ">=0.1 <1"
provides:
  kinds:
    watchlists: [watchlist, watchlist-entry, watchlist-identifier, watchlist-alias, party-listing]
```

## Step 2. Check and load the sample

**In the UI:** Admin, Lakes lists the loaded `watchlists` tables with their row counts; the module Home shows the freshness of each table.

**From the command line:**

```
python tools/drishti.py watchlists verify
python tools/drishti.py watchlists build --lake <lake folder>
```

Printed:

```
watchlist: 10 rows checked
watchlist-entry: 120 rows checked
watchlist-identifier: 178 rows checked
watchlist-alias: 124 rows checked
party-listing: 58 rows checked
```

**YAML:** bind the lake in your `.ini`:

```ini
[lake.watchlists]
root = <lake folder>
```

`verify` prints the rows per kind (10 watchlist, 120 watchlist-entry, 178 watchlist-identifier, 124 watchlist-alias, 58 party-listing). `build` writes Delta tables `watchlists.<kind>` partitioned by `business_date`.

## Step 3. Lists and entries

**In the UI:** `WLLST WLS-SANC-A` shows a list with its authority and version; `WLENT WLE-00001` shows an entry: type, programme, listing and status.

The `watchlist` record page (example `WLLST WLS-SANC-A`) shows: Name, List type, Authority, Jurisdiction, Published on. The `watchlist-entry` record page (example `WLENT WLE-00001`) shows: Entry type, Primary name, Programme, Country iso2, Listed on.

**From the command line:**

```
python tools/drishti.py watchlists tally watchlist-entry --by STATUS
python tools/drishti.py watchlists tally watchlist-identifier --by ID_TYPE
```

Printed:

```
$ python tools/drishti.py watchlists tally watchlist-entry --by STATUS
ACTIVE                           110
DELISTED                          10

$ python tools/drishti.py watchlists tally watchlist-identifier --by ID_TYPE
REGISTRATION_NO                   40
IMO                               34
TAX_ID                            34
PASSPORT                          28
NATIONAL_ID                       24
LEI                               18
```

**YAML:** the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

```yaml
kind: watchlist
mnemonic: WLLST
key: [LIST_ID]
id-pattern: [^WLS-]
dated-by: business_date
fields:
  - {name: LIST_ID, type: id, presence: required}
  - {name: NAME, type: text, presence: required}
  - {name: LIST_TYPE, type: text, presence: required, enum: [SANCTIONS, PEP, ADVERSE_MEDIA, INTERNAL]}
  - {name: AUTHORITY, type: text, presence: required}
---
kind: watchlist-entry
mnemonic: WLENT
key: [ENTRY_ID]
id-pattern: [^WLE-]
dated-by: business_date
fields:
  - {name: ENTRY_ID, type: id, presence: required}
  - {name: LIST_ID, type: id, presence: required, link: watchlist}
  - {name: ENTRY_TYPE, type: text, presence: required, enum: [INDIVIDUAL, ENTITY, VESSEL, AIRCRAFT]}
  - {name: PRIMARY_NAME, type: text, presence: required}
```

## Step 4. Identifiers and aliases

**In the UI:** An entry's identifiers carry the normalised `ID_KEY` (upper case, letters and digits only). Aliases are shown for the reader and never used to match.

**From the command line:**

```
python tools/drishti.py watchlists lookup watchlist-identifier WLI-000001
```

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 5. The 'listed?' answer

**In the UI:** `WLMAT <id>` shows a party whose identifier equals a listed one: the match basis is always the exact identifier, with the screening team's review state.

The `party-listing` record page (example `WLMAT WLM-000001`) shows: Party id, Id type, Id value, Match basis, Matched on.

**From the command line:**

```
python tools/drishti.py watchlists tally party-listing --by REVIEW_STATUS
```

Printed:

```
CONFIRMED_LISTED                  30
CLEARED                           14
UNDER_REVIEW                      14
```

**YAML:** the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

```yaml
kind: party-listing
mnemonic: WLMAT
key: [MATCH_ID]
id-pattern: [^WLM-]
dated-by: business_date
audit: every-view
fields:
  - {name: MATCH_ID, type: id, presence: required}
  - {name: PARTY_ID, type: text, presence: required}
  - {name: ENTRY_ID, type: id, presence: required, link: watchlist-entry}
  - {name: ID_TYPE, type: text, presence: required, enum: [PASSPORT, NATIONAL_ID, LEI, IMO, TAX_ID, REGISTRATION_NO]}
```

## Step 6. Screen your own parties

**In the UI:** Write a JSONL file with `PARTY_ID`, `ID_TYPE` and `ID_VALUE` per line and run the match: only exact normalised identifiers on ACTIVE entries match; a name never does.

**From the command line:**

```
python tools/drishti.py watchlists match --parties parties.jsonl
```

**YAML:** the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`.

## Step 7. Pivot and BI

**In the UI:** Open a pivot preset: `WLENTP` (entries by type and status); `WLIDNP` (identifiers by type); `WLMATP` (party listings by review state). The BI models are "List content", "Screening review" (`tables/watchlists/`).

**From the command line:** the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py watchlists tally <kind> --by <FIELD>`, as in the earlier steps.

**YAML:** a preset is a few lines of `console/pivot-presets.yaml`:

```yaml
presets:
  entries-by-list:
    title: Entries by list and type
    word: WLENTP
    source: bi.watchlists_watchlist_entry
    views:
    - id: entries-by-list-default
      rows: [ENTRY_TYPE]
      columns: [STATUS]
      values:
      - {measure: Entries, as: Entries}
```

## Step 8. Regenerate the sample (build-time)

**In the UI:** nothing to do; the sample is data the module ships.

**From the command line:**

```
python modules/watchlists/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

**YAML:** the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`).

## What to try next

Load a real list of your authority with your own refresh script; install `aml`, `fraud` and `fcu` and open the entry an alert matched from its `LIST_ENTRY_REF`.
