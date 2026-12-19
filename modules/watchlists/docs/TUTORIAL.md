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
python tools/drishti.py module add watchlists-0.1.0.dmod --reason "add watchlists"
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

```ini
[lake.watchlists]
root = <lake folder>
```

`verify` prints the rows per kind (10 watchlist, 120 watchlist-entry, 178 watchlist-identifier, 124 watchlist-alias, 58 party-listing). `build` writes Delta tables `watchlists.<kind>` partitioned by `business_date`.

## Step 3. Lists and entries

`WLLST WLS-SANC-A` shows a list with its authority and version; `WLENT WLE-00001` shows an entry: type, programme, listing and status.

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

## Step 4. Identifiers and aliases

An entry's identifiers carry the normalised `ID_KEY` (upper case, letters and digits only). Aliases are shown for the reader and never used to match.

**From the command line:**

```
python tools/drishti.py watchlists lookup watchlist-identifier WLI-000001
```

## Step 5. The 'listed?' answer

`WLMAT <id>` shows a party whose identifier equals a listed one: the match basis is always the exact identifier, with the screening team's review state.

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

## Step 6. Screen your own parties

Write a JSONL file with `PARTY_ID`, `ID_TYPE` and `ID_VALUE` per line and run the match: only exact normalised identifiers on ACTIVE entries match; a name never does.

**From the command line:**

```
python tools/drishti.py watchlists match --parties parties.jsonl
```

## Step 7. Pivot and BI

Open a pivot preset: `WLENTP` (entries by type and status); `WLIDNP` (identifiers by type); `WLMATP` (party listings by review state). The BI models are "List content", "Screening review" (`tables/watchlists/`).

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

```
python modules/watchlists/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Load a real list of your authority with your own refresh script; install `aml`, `fraud` and `fcu` and open the entry an alert matched from its `LIST_ENTRY_REF`.
