<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# watchlists: tutorial

Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and see lists and entries, then ask which parties carry a listed identifier. Built in 0.1.0; steps marked planned are not built. The data is synthetic. Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.

## Step 1. Install and enable

**UI:** Admin, Modules, Available, `watchlists`, Install; then switch it on in your module list.

**CLI:**

```
python tools/drishti.py module add watchlists-0.1.0.dmod --reason "add watchlists"
python tools/drishti.py module list
```

## Step 2. Check and load the sample

```
python tools/drishti.py watchlists verify
python tools/drishti.py watchlists build --lake <lake folder>
```

```ini
[lake.watchlists]
root = <lake folder>
```

`verify` prints the rows per kind (10 watchlist, 120 watchlist-entry, 178 watchlist-identifier, 124 watchlist-alias, 58 party-listing). `build` writes Delta tables `watchlists.<kind>` partitioned by `business_date`.

## Step 3. Lists and entries

`WLLST WLS-SANC-A` shows a list with its authority and version; `WLENT WLE-00001` shows an entry: type, programme, listing and status.

**CLI:**

```
python tools/drishti.py watchlists tally watchlist-entry --by STATUS
python tools/drishti.py watchlists tally watchlist-identifier --by ID_TYPE
```

## Step 4. Identifiers and aliases

An entry's identifiers carry the normalised `ID_KEY` (upper case, letters and digits only). Aliases are shown for the reader and never used to match.

**CLI:**

```
python tools/drishti.py watchlists lookup watchlist-identifier WLI-000001
```

## Step 5. The 'listed?' answer

`WLMAT <id>` shows a party whose identifier equals a listed one: the match basis is always the exact identifier, with the screening team's review state.

**CLI:**

```
python tools/drishti.py watchlists tally party-listing --by REVIEW_STATUS
```

## Step 6. Screen your own parties

Write a JSONL file with `PARTY_ID`, `ID_TYPE` and `ID_VALUE` per line and run the match: only exact normalised identifiers on ACTIVE entries match; a name never does.

**CLI:**

```
python tools/drishti.py watchlists match --parties parties.jsonl
```

## Step 7. Pivot and BI

Open a pivot preset: `WLENTP` (entries by type and status); `WLIDNP` (identifiers by type); `WLMATP` (party listings by review state). The BI models are "List content", "Screening review" (`bi/tables/watchlists/`).

## Step 8. Regenerate the sample (build-time)

```
python modules/watchlists/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows.

## What to try next

Load a real list of your authority with your own refresh script; install `aml`, `fraud` and `fcu` and open the entry an alert matched from its `LIST_ENTRY_REF`.
