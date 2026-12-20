<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# watchlists: guide

> Sections say **built** or **planned**. The shipped data is synthetic. Locations come from your app's `.ini` or environment variables, never from fixed folders.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:

```ini
[lake.watchlists]
root = ${site.dir}/lakes/watchlists
```

## 2. Install

**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `watchlists`, Install (nothing restarts).

**Command line:**

```
python tools/drishti.py module add watchlists-0.1.0.dmod --reason "add watchlists"
python tools/drishti.py module list
```

`reference_data`, `identifiers`, `geography` are optional: with them installed the joins work; without them those features are off and say which data was not found.

## 3. Enable per user

Administrators entitle roles (Admin, Modules, watchlists, Roles); each entitled user switches the module on. The Drishti Watch lists lens and Home then appear.

## 4. Load the data

The module ships synthetic data (watchlist 10; watchlist-entry 120; watchlist-identifier 178; watchlist-alias 124; party-listing 58). Load it into the lake as Delta:

```
python tools/drishti.py watchlists verify
python tools/drishti.py watchlists build --lake <lake folder>
python tools/drishti.py watchlists build --lake watchlists --only watchlist --dry-run
```

`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):

```
python modules/watchlists/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The shipped lists, entries, identifiers and names are invented; no real listing is committed.

## 5. Use it

**In the UI.** Switch to the Drishti Watch lists lens or type `module watchlists`: the Home shows table freshness, loads and what needs you (**built**); the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models "List content", "Screening review" (`tables/watchlists/`); pivot presets `WLENTP`, `WLIDNP`, `WLMATP`.

**Is a party listed?** `WLMAT <match id>` shows the party id, the entry whose identifier matched, the basis (always `IDENTIFIER_EXACT`) and the review state. `WLENT <entry id>` shows the entry; `WLIDN` its identifiers and `WLALS` its aliases (display only). `WLLST <list id>` shows the list and its version. To screen your own parties run `watchlists match --parties <file>`: it prints which parties carry an identifier of an active entry.

## 6. Roles, masks, row rules and audit

Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.

| Kind | Masked fields |
|---|---|

No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default.

Site settings (`config/application.yaml`):

```yaml
drishti:
  security:
    # no redact entries: no personal field
    roles:
      watchlist-reader:
        kinds: [watchlist, watchlist-entry, watchlist-identifier, watchlist-alias, party-listing]
      watchlist-screener:
        kinds: [watchlist, watchlist-entry, watchlist-identifier, watchlist-alias, party-listing]
```

A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. Roles are granted through the Approvals queue (four eyes).

**Audit of views.** The contracts of `party-listing` carry `audit: every-view`: a record page, a search hit or a pivot cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. The lines are written in the background; when the audit store falls far behind, reads wait for it instead of skipping the line. Only a crash, or a shutdown that cannot write the last lines within 10 seconds, can lose lines still queued. The module adds no audit store of its own.

## 7. Screens it adds

| Screen | State |
|---|---|
| Watch lists Home (`home:watchlists`) | built (platform panels) |
| Record page per kind | built |
| Domain panels and charts | planned |

## 8. Troubleshooting

"watchlists.watchlist not found for date ...": the lake is not bound or has no snapshot on or before that date: run `watchlists verify`, then `build`, and check the module's data binding in Admin. A missing figure says which data and attributes were not found; nothing is estimated.

## COMMANDS

**Command-bar words** (type, then `<GO>`):

| Word | Opens | Example |
|---|---|---|
| `WLLST <id>` | watch list | `WLLST WLS-SANC-A` |
| `WLENT <id>` | list entry | `WLENT WLE-00001` |
| `WLIDN <id>` | list identifier | `WLIDN WLI-000001` |
| `WLALS <id>` | list alias | `WLALS WLA-000001` |
| `WLMAT <id>` | party listing | `WLMAT WLM-000001` |
| `WLENTP` | pivot preset: entries by list and type | `WLENTP BY ENTRY_TYPE` |
| `WLIDNP` | pivot preset: identifiers by type | `WLIDNP BY ID_TYPE` |
| `WLMATP` | pivot preset: party listings by review state | `WLMATP BY REVIEW_STATUS` |

Listing from the command line (the framework's generic reader): `python tools/drishti.py cmd WLLST --filter "LIST_ID=WLS-SANC-A"`; `python tools/drishti.py cmd WLENT --filter "ENTRY_ID=WLE-00001"`; `python tools/drishti.py cmd WLIDN --filter "IDENTIFIER_ID=WLI-000001"`.

**CLI group `watchlists`** (`cli:` in `functions.yaml`):

```
python tools/drishti.py watchlists kinds
python tools/drishti.py watchlists lookup watchlist WLS-SANC-A --json
python tools/drishti.py watchlists build --lake <folder>
python tools/drishti.py watchlists verify --only watchlist
python tools/drishti.py watchlists tally watchlist-entry --by STATUS
python tools/drishti.py watchlists match --parties parties.jsonl
```

**Calc functions** (the module's Java `FunctionProvider`, `java/watchlists/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/functions_doc.py`):

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Function | Arguments | What it does | Example | Worked value |
|---|---|---|---|---|
| `wl_normalise_key` | `value` | the matching key: trimmed, upper case, letters and digits only (spaces and punctuation removed); null when the value is missing | `wl_normalise_key(ID_VALUE)` | `wl_normalise_key(' Smith, J. #42 ') = 'SMITHJ42'` |
| `wl_days_since_published` | `published_on, as_of_date` | whole days since a list version was published: as-of date minus publication date; null when either is missing or not a date | `wl_days_since_published(PUBLISHED_ON, TODAY)` | `wl_days_since_published('2026-02-01', '2026-03-01') = 28` |
| `wl_keys_equal` | `a, b` | true when two identifiers have the same normalised key (see wl_normalise_key); null when either is missing or has an empty key | `wl_keys_equal(ID_VALUE, PARTY_ID_VALUE)` | `wl_keys_equal('ab-12', 'AB 12') = true` |

<!-- commands:end -->

**Rachana:** joins to the other modules by key: `join aml-alert to watchlists.watchlist-entry on LIST_ENTRY_REF`; `join party-listing to reference_data.party on PARTY_ID`.

**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):

```
GET /m/watchlists/api/watchlist/{id}      ->  /api/v1/views/watchlist/{id}
(every other kind of the module likewise)
```

**GenUI and MCP tools** (`functions.yaml` `tools:`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):

| Tool | What | Kinds |
|---|---|---|
| `watchlist_entry_view` | an entry with its identifiers and aliases | `watchlist-entry`, `watchlist-identifier`, `watchlist-alias` |
| `watchlist_party_status` | the 'listed?' rows of a party and their review state | `party-listing` |
| `watchlist_list_status` | lists, versions and publication dates | `watchlist` |

## Landing page

`module.yaml` carries `landing: home:watchlists`. UI: pick `watchlists` in the module switcher (it lists only modules you are entitled to and have activated). Command line or command box: `module watchlists`. If the module is not active for you, or you are not entitled, the switcher does not list it and `module watchlists` says why. The framework reads `landing:` and checks it (conformance C17).
