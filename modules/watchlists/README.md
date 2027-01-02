---
module: watchlists
title: Watch lists
domain: watchlists
version: 0.1.3
summary: Sanctions, politically-exposed-person and internal watch lists as data, joined to parties by supplied identifier; keyed matching only, no fuzzy matching
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# watchlists

Sanctions, PEP and internal watch lists as data: the lists, their entries, identifiers and aliases, and a 'listed?' answer for parties. **A party is matched to an entry on a supplied identifier only (an exact, normalised key). Names are displayed, never matched; there is no fuzzy matching.**

> **Built** means the file exists in this folder, parses and the data loads; **planned** means designed and not built. The committed data is **synthetic**. The domain panels and the maps or charts of the lens are **planned**.

## What it is

A set of five kinds with a lens, a Home and BI models: `watchlist`, `watchlist-entry`, `watchlist-identifier`, `watchlist-alias` and `party-listing`. The `party-listing` kind is the 'listed?' column for parties of `reference_data`: one row per party identifier that equals an identifier of an active entry, with the review state the screening team supplied. The AML, fraud and FCU modules carry an `LIST_ENTRY_REF` key into `watchlist-entry`. The committed lists are invented; real lists are loaded by a site from the publishing authorities.

## Safety rules

- **Keyed matching only.** A party is joined to an entry on a supplied identifier (type plus normalised value). Names and aliases are displayed, never matched; there is no fuzzy or phonetic matching.
- **Absence is not clearance.** A party with no listed identifier is not in `party-listing`; whether the party is clear is the screening team's call.
- **Every view of a party listing is audited** (`audit: every-view`).
- **Synthetic data only** is committed; real lists are loaded by a site, with the authority's terms checked first.

## What it contributes

| Part | Content | State |
|---|---|---|
| Pack and kinds | pack `watchlists`, domain `watchlists`: `watchlist`, `watchlist-entry`, `watchlist-identifier`, `watchlist-alias`, `party-listing` | built |
| Contracts and Sutras | one contract and one record page per kind (`packs/watchlists/contracts/`, `sutras/`); personal fields carry `mask:`; audited kinds carry `audit: every-view` | built |
| Mnemonics | `WLLST`, `WLENT`, `WLIDN`, `WLALS`, `WLMAT` | built |
| Lake | the named lake form `lakes/watchlists.yaml`; the delta connector `watchlists_store` | built |
| Test data | synthetic JSONL.gz (`data/testdata/watchlists/<kind>/<kind>.<date>.jsonl.gz`), 490 rows, seeded generator `tools/generate_data.py` | built |
| Lens and Home | lens `lenses/watchlists.yaml`; Home `watchlists` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |
| BI | tables in `tables/watchlists/`; models "List content", "Screening review" | built |
| Pivot presets | `WLENTP` entries by list and type, `WLIDNP` identifiers by type, `WLMATP` party listings by review state | built (pivot source names confirmed at install) |
| Console | routes, menu, Home cards; knowledge page and glossary | built |
| CLI | command group `watchlists` (`cli/watchlists_cli.py`) | built |
| Calc functions | `wl_normalise_key`, `wl_days_since_published`, `wl_keys_equal` (Java `FunctionProvider` in `java/watchlists/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |
| GenUI / MCP tool suggestions | `functions.yaml` `tools:`, read only, masked | declared |
| Domain panels and charts on the Home and lens (Elements) | | **planned** |

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `WLLST`, `WLENT`, `WLIDN`, `WLALS`, `WLMAT` |
| Pivot words | `WLENTP`, `WLIDNP`, `WLMATP` |
| CLI group | `python tools/drishti.py watchlists <command>`: `kinds`, `lookup`, `build`, `verify`, `tally`, `match` |
| API | `GET /m/watchlists/api/<kind>/{id}` |
| Calc functions | `wl_normalise_key`, `wl_days_since_published`, `wl_keys_equal` |
| GenUI / MCP tools | `watchlist_entry_view`, `watchlist_party_status`, `watchlist_list_status` |

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `wl_normalise_key` | `value` | the matching key: trimmed, upper case, letters and digits only (spaces and punctuation removed); null when the value is missing | `wl_normalise_key(ID_VALUE)` | `wl_normalise_key(' Smith, J. #42 ') = 'SMITHJ42'` |
| `wl_days_since_published` | `published_on, as_of_date` | whole days since a list version was published: as-of date minus publication date; null when either is missing or not a date | `wl_days_since_published(PUBLISHED_ON, TODAY)` | `wl_days_since_published('2026-02-01', '2026-03-01') = 28` |
| `wl_keys_equal` | `a, b` | true when two identifiers have the same normalised key (see wl_normalise_key); null when either is missing or has an empty key | `wl_keys_equal(ID_VALUE, PARTY_ID_VALUE)` | `wl_keys_equal('ab-12', 'AB 12') = true` |

| Tool | What | Kinds |
|---|---|---|
| `watchlist_entry_view` | an entry with its identifiers and aliases | `watchlist-entry`, `watchlist-identifier`, `watchlist-alias` |
| `watchlist_party_status` | the 'listed?' rows of a party and their review state | `party-listing` |
| `watchlist_list_status` | lists, versions and publication dates | `watchlist` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), the COMMANDS section.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.
- **Required modules:** none.
- **Optional modules:** `reference_data` (the parties a listing answers for), `identifiers` (cross-references from one identifier to another, when it exists), `geography` (country joins); without them those joins are off and say which data was not found.

## Data sources

| Source | Gives | Terms |
|---|---|---|
| Synthetic generator (`tools/generate_data.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |
| The publishing authorities' lists (sanctions, PEP) and the bank's internal list, loaded as JSONL; the party identifiers come from reference_data or the customer system | the real data of a site | the site's own |

No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): watchlist 10; watchlist-entry 120; watchlist-identifier 178; watchlist-alias 124; party-listing 58. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).

## Install and build

Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; generated content: `python modules/watchlists/tools/build_content.py`.

## Status

| Item | State |
|---|---|
| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |
| Package checks | conformance C1 to C18, run with `tools/conformance.py` |
| Domain panels and charts (Elements) | planned |

## Landing page

`module.yaml` declares `landing: home:watchlists` (the Watch lists Home). `module watchlists` (command line or command box) and the UI module switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` and checks it (conformance C17).

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day. |
| 0.1.2 | Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its table of published watch lists declares `rows: open`, so a person a row rule limits on the kind still sees it; entries, aliases and identifiers stay closed to them. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. |
