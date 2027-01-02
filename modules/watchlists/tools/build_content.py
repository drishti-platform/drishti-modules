# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The watchlists module's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python modules/watchlists/tools/build_content.py [--regen]`` after changing it."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import generate_data as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

K_ = {
    "watchlist": K("WLLST", "Watch list", "A published list (sanctions, politically exposed persons, internal) with its authority, version and publication date.", "LIST_ID", "WLS", """
LIST_ID id R List id: WLS- and a code
NAME text R List name
LIST_TYPE code R SANCTIONS, PEP, ADVERSE_MEDIA or INTERNAL
AUTHORITY text R Who publishes it (invented in the sample)
JURISDICTION code R Country or bloc of the authority
PUBLISHED_ON date R Date of this version
VERSION text R The authority's version label
""", dated="dated snapshot", enums={"LIST_TYPE": ["SANCTIONS", "PEP", "ADVERSE_MEDIA", "INTERNAL"]}, see=["watchlist-entry"], bi=["LIST_TYPE", "AUTHORITY", "JURISDICTION"], retention=40, rows_open=True),
    "watchlist-entry": K("WLENT", "List entry", "One listed person, entity, vessel or aircraft with its programme and status.", "ENTRY_ID", "WLE", """
ENTRY_ID id R Entry id: WLE- and a number
LIST_ID id R The list it belongs to
ENTRY_TYPE code R INDIVIDUAL, ENTITY, VESSEL or AIRCRAFT
PRIMARY_NAME text R The primary listed name (invented in the sample)
PROGRAMME text R The sanctions programme or regime
COUNTRY_ISO2 code R Country on the listing (joins to geography)
LISTED_ON date R Date listed
DELISTED_ON date O Date delisted
STATUS code R ACTIVE or DELISTED
""", dated="dated snapshot", links={"LIST_ID": "watchlist"}, enums={"ENTRY_TYPE": ["INDIVIDUAL", "ENTITY", "VESSEL", "AIRCRAFT"], "STATUS": ["ACTIVE", "DELISTED"]}, name="PRIMARY_NAME",
                       rules=[{"type": "order", "a": "LISTED_ON", "b": "DELISTED_ON", "text": "an entry is delisted after it is listed"}], see=["watchlist-identifier", "party-listing"],
                       bi=["ENTRY_TYPE", "STATUS", "PROGRAMME", "COUNTRY_ISO2"], retention=40),
    "watchlist-identifier": K("WLIDN", "List identifier", "An identifier of an entry (passport, national id, LEI, IMO ...) with its normalised key: the only basis on which parties are matched.", "IDENTIFIER_ID", "WLI", """
IDENTIFIER_ID id R Identifier id: WLI- and a number
ENTRY_ID id R The entry
ID_TYPE code R PASSPORT, NATIONAL_ID, LEI, IMO, TAX_ID or REGISTRATION_NO
ID_VALUE text R The identifier as listed
ID_KEY text R The normalised key: upper case, letters and digits only
ISSUING_COUNTRY code O Country that issued it
""", dated="dated snapshot", links={"ENTRY_ID": "watchlist-entry"}, enums={"ID_TYPE": gen.ID_TYPES}, name="ID_VALUE", see=["watchlist-entry"], bi=["ID_TYPE", "ISSUING_COUNTRY"], retention=40),
    "watchlist-alias": K("WLALS", "List alias", "A name an entry is also known by, for display only: the module never matches on a name.", "ALIAS_ID", "WLA", """
ALIAS_ID id R Alias id: WLA- and a number
ENTRY_ID id R The entry
ALIAS_NAME text R The alias (invented in the sample)
QUALITY code R STRONG or WEAK, as the list says
""", dated="dated snapshot", links={"ENTRY_ID": "watchlist-entry"}, enums={"QUALITY": ["STRONG", "WEAK"]}, name="ALIAS_NAME", see=["watchlist-entry"], bi=["QUALITY"], retention=40),
    "party-listing": K("WLMAT", "Party listing", "The 'listed?' answer for a party: an exact match of the party's identifier to a list identifier, with the review state supplied by the screening team.", "MATCH_ID", "WLM", """
MATCH_ID id R Match id: WLM- and a number
PARTY_ID text R The party's id in reference_data or the customer system (supplied)
ENTRY_ID id R The list entry whose identifier matched
ID_TYPE code R The type of the matched identifier
ID_VALUE text R The party's identifier as supplied
MATCH_BASIS code R Always IDENTIFIER_EXACT: the module matches on a normalised identifier only
MATCHED_ON date R Date the match was found
REVIEW_STATUS code R UNDER_REVIEW, CONFIRMED_LISTED or CLEARED, as the screening team supplied
REVIEWER_ID text O Who reviewed it
""", audit=True, links={"ENTRY_ID": "watchlist-entry"}, enums={"ID_TYPE": gen.ID_TYPES, "MATCH_BASIS": ["IDENTIFIER_EXACT"], "REVIEW_STATUS": ["UNDER_REVIEW", "CONFIRMED_LISTED", "CLEARED"]},
                      name="PARTY_ID", see=["watchlist-entry", "watchlist-identifier"], bi=["REVIEW_STATUS", "ID_TYPE", "MATCH_BASIS"]),
}
ALLK = list(K_)

EXTRA = {
    "names": ["match"],
    "doc": "    drishti.py watchlists match --parties <jsonl of {PARTY_ID, ID_TYPE, ID_VALUE}>   (exact identifier join; no name is ever matched)\n",
    "examples": ["python tools/drishti.py watchlists match --parties parties.jsonl"],
    "parsers": '''    m = sub.add_parser("match", help="which parties carry an identifier that is on an active list entry (exact normalised key; never a name)")
    m.add_argument("--parties", required=True, help="a JSONL file: one party per line with PARTY_ID, ID_TYPE, ID_VALUE")''',
    "handler": '''        if c == "match":
            norm = lambda v: re.sub(r"[^A-Z0-9]", "", str(v).upper())   # noqa: E731
            dates = {}
            for f, r in _rows(home, "watchlist-entry"):
                dates.setdefault(r["ENTRY_ID"], (f.name, r["STATUS"]))
            active = {e for e, (_, st) in dates.items() if st == "ACTIVE"}
            idx = {}
            for f, r in _rows(home, "watchlist-identifier"):
                if r["ENTRY_ID"] in active:
                    idx.setdefault((r["ID_TYPE"], norm(r["ID_VALUE"])), set()).add(r["ENTRY_ID"])
            n = 0
            with open(a.parties, "rt", encoding="utf-8") as fh:
                for line in fh:
                    if line.strip():
                        p = json.loads(line)
                        for e in sorted(idx.get((p.get("ID_TYPE"), norm(p.get("ID_VALUE", ""))), ())):
                            n += 1
                            print(f"{p.get('PARTY_ID')} {p['ID_TYPE']} listed on {e} (IDENTIFIER_EXACT)")
            print(f"{n} listed; matched on identifiers only, never on names")
            return 0''',
}

S = {
    "version": "0.1.3", "changes": [("0.1.3", 'The sample data ends on Friday 2026-12-04, a business day, so its latest records open as of that day.'), ("0.1.2", 'Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). Its table of published watch lists declares `rows: open`, so a person a row rule limits on the kind still sees it; entries, aliases and identifiers stay closed to them.'), ("0.1.1", mf.HOME_AND_CLI_FIX), ("0.1.0", "First version.")],
    "id": "watchlists", "domain": "watchlists", "code": "WLS", "title": "Watch lists", "menu": "watchlists", "icon": "list-check", "fincrime": True, "personal": False,
    "about": "Sanctions, politically-exposed-person and internal watch lists as data, joined to parties by supplied identifier; keyed matching only, no fuzzy matching",
    "intro": "Sanctions, PEP and internal watch lists as data: the lists, their entries, identifiers and aliases, and a 'listed?' answer for parties. "
             "**A party is matched to an entry on a supplied identifier only (an exact, normalised key). Names are displayed, never matched; there is no fuzzy matching.**",
    "what": "A set of five kinds with a lens, a Home and BI models: `watchlist`, `watchlist-entry`, `watchlist-identifier`, `watchlist-alias` and `party-listing`. "
            "The `party-listing` kind is the 'listed?' column for parties of `reference_data`: one row per party identifier that equals an identifier of an active entry, with the review state the screening team supplied. "
            "The AML, fraud and FCU modules carry an `LIST_ENTRY_REF` key into `watchlist-entry`. The committed lists are invented; real lists are loaded by a site from the publishing authorities.",
    "lens_title": "Drishti Watch lists", "lens_about": "Watch lists, their entries and identifiers, and which parties carry a listed identifier. Matching is on supplied identifiers only; every view of a party listing is audited",
    "home_about": "Lists and their versions, active entries, new party listings under review: freshness by table and what needs you",
    "placeholder": "WLLST <list id>, WLENT <entry id>, WLMAT <match id>  then <GO>",
    "optional": {"reference_data": ">=1.0 <2", "identifiers": ">=0.1 <1", "geography": ">=0.1 <1"}, "optional_kinds": {"reference_data": ["party"], "geography": ["country"]},
    "dep_optional": "`reference_data` (the parties a listing answers for), `identifiers` (cross-references from one identifier to another, when it exists), `geography` (country joins); without them those joins are off and say which data was not found.",
    "customer_source": "The publishing authorities' lists (sanctions, PEP) and the bank's internal list, loaded as JSONL; the party identifiers come from reference_data or the customer system",
    "sources_text": "The authorities publish the real lists (for example the OFAC, UN, EU and OSFI lists); a site loads them as JSONL with its own refresh script. Confirm their terms before any real list is committed or shown externally. "
                    "Nothing real is committed here: the generator makes invented lists. The `party-listing` rows come from the module's exact-identifier join (`watchlists match`).",
    "joins": "- `party-listing.PARTY_ID` is the party id of `reference_data` (or the customer system); the module joins parties to entries by `ID_TYPE` plus the normalised `ID_VALUE` only.\n- `watchlist-entry.ENTRY_ID` is the key the `aml`, `fraud` and `fcu` modules carry in `LIST_ENTRY_REF`.\n- `COUNTRY_ISO2` joins to `geography.country`.",
    "as_supplied": "REVIEW_STATUS is the screening team's; the module decides nothing. A party with no listed identifier is simply absent from `party-listing`; that is not a statement that the party is clear.",
    "load_note": "The shipped lists, entries, identifiers and names are invented; no real listing is committed.",
    "safety": ["**Keyed matching only.** A party is joined to an entry on a supplied identifier (type plus normalised value). Names and aliases are displayed, never matched; there is no fuzzy or phonetic matching.",
               "**Absence is not clearance.** A party with no listed identifier is not in `party-listing`; whether the party is clear is the screening team's call.",
               "**Every view of a party listing is audited** (`audit: every-view`).", "**Synthetic data only** is committed; real lists are loaded by a site, with the authority's terms checked first."],
    "roles": [("watchlist-reader", ALLK, {}), ("watchlist-screener", ALLK, {})],
    "use_text": "**Is a party listed?** `WLMAT <match id>` shows the party id, the entry whose identifier matched, the basis (always `IDENTIFIER_EXACT`) and the review state. `WLENT <entry id>` shows the entry; `WLIDN` its identifiers and `WLALS` its aliases (display only). "
                "`WLLST <list id>` shows the list and its version. To screen your own parties run `watchlists match --parties <file>`: it prints which parties carry an identifier of an active entry.",
    "tutorial_goal": "see lists and entries, then ask which parties carry a listed identifier.",
    "scenarios": [
        ("Lists and entries", "`WLLST WLS-SANC-A` shows a list with its authority and version; `WLENT WLE-00001` shows an entry: type, programme, listing and status.", "python tools/drishti.py watchlists tally watchlist-entry --by STATUS\npython tools/drishti.py watchlists tally watchlist-identifier --by ID_TYPE"),
        ("Identifiers and aliases", "An entry's identifiers carry the normalised `ID_KEY` (upper case, letters and digits only). Aliases are shown for the reader and never used to match.", "python tools/drishti.py watchlists lookup watchlist-identifier WLI-000001"),
        ("The 'listed?' answer", "`WLMAT <id>` shows a party whose identifier equals a listed one: the match basis is always the exact identifier, with the screening team's review state.", "python tools/drishti.py watchlists tally party-listing --by REVIEW_STATUS"),
        ("Screen your own parties", "Write a JSONL file with `PARTY_ID`, `ID_TYPE` and `ID_VALUE` per line and run the match: only exact normalised identifiers on ACTIVE entries match; a name never does.", "python tools/drishti.py watchlists match --parties parties.jsonl"),
    ],
    "next_text": "Load a real list of your authority with your own refresh script; install `aml`, `fraud` and `fcu` and open the entry an alert matched from its `LIST_ENTRY_REF`.",
    "tally": ("watchlist-entry", "STATUS"),
    "cli_extra": EXTRA,
    "rachana_text": "joins to the other modules by key: `join aml-alert to watchlists.watchlist-entry on LIST_ENTRY_REF`; `join party-listing to reference_data.party on PARTY_ID`.",
    "genui": [("watchlist_entry_view", "an entry with its identifiers and aliases", ["watchlist-entry", "watchlist-identifier", "watchlist-alias"]),
              ("watchlist_party_status", "the 'listed?' rows of a party and their review state", ["party-listing"]),
              ("watchlist_list_status", "lists, versions and publication dates", ["watchlist"])],
    "presets": [{"id": "entries-by-list", "title": "Entries by list and type", "word": "WLENTP", "source": "bi.watchlists_watchlist_entry", "detail": "Entries by type and status", "rows": ["ENTRY_TYPE"], "columns": ["STATUS"], "values": ["Entries"]},
                {"id": "identifiers-by-type", "title": "Identifiers by type", "word": "WLIDNP", "source": "bi.watchlists_watchlist_identifier", "detail": "Identifiers by type", "rows": ["ID_TYPE"], "values": ["Identifiers"]},
                {"id": "listings-by-status", "title": "Party listings by review state", "word": "WLMATP", "source": "bi.watchlists_party_listing", "detail": "Party listings by review state", "rows": ["REVIEW_STATUS"], "columns": ["ID_TYPE"], "values": ["Party listings"]}],
    "models": [
        {"name": "list-content", "title": "List content", "description": "Lists, entries, identifiers and aliases.", "tables": [("lists", "watchlists_watchlist", "fact"), ("entries", "watchlists_watchlist_entry", "fact"), ("idents", "watchlists_watchlist_identifier", "fact")],
         "measures": [("Lists", "count(lists)", None, "How many lists."), ("Entries", "count(entries)", None, "How many entries."), ("Identifiers", "count(idents)", None, "How many identifiers.")]},
        {"name": "screening-review", "title": "Screening review", "description": "Party listings by review state and identifier type.", "tables": [("listings", "watchlists_party_listing", "fact")],
         "measures": [("Party listings", "count(listings)", None, "How many party listings.")]}],
    "glossary": [("Watch list", "A published list of persons, entities, vessels or aircraft subject to sanctions, extra scrutiny or other restrictions.", ["sanctions list"], "WLLST"),
                 ("Entry", "One listed subject.", [], "WLENT"), ("Identifier", "A document or registration number of an entry, such as a passport or an LEI.", [], "WLIDN"),
                 ("Keyed matching", "Joining a party to an entry on an identifier that is equal after normalisation; no name is compared.", ["exact match"], None),
                 ("PEP", "Politically exposed person.", ["politically exposed person"], None), ("Delisting", "The removal of an entry from a list.", [], None)],
    "kinds": K_,
}

# The tutorial's steps: authored text the TUTORIAL.md is generated from (each step shows the UI, the command line and the YAML).
TUTORIAL_STEPS = {"steps": [
    {"title": 'Install and enable',
     "parts": [
         ('ui', """Admin, Modules, Available, `watchlists`, Install; then switch it on in your module list."""),
         ('cli', """```
python tools/drishti.py module add watchlists-<version>.dmod --reason "add watchlists"
python tools/drishti.py module list
```"""),
         ('yaml', """the module declares what it provides and what it only prefers (`module.yaml`):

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
```"""),
     ]},
    {"title": 'Check and load the sample',
     "parts": [
         ('ui', """Admin, Lakes lists the loaded `watchlists` tables with their row counts; the module Home shows the freshness of each table."""),
         ('cli', """```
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
```"""),
         ('yaml', """bind the lake in your `.ini`:

```ini
[lake.watchlists]
root = <lake folder>
```

`verify` prints the rows per kind (10 watchlist, 120 watchlist-entry, 178 watchlist-identifier, 124 watchlist-alias, 58 party-listing). `build` writes Delta tables `watchlists.<kind>` partitioned by `business_date`."""),
     ]},
    {"title": 'Lists and entries',
     "parts": [
         ('ui', """`WLLST WLS-SANC-A` shows a list with its authority and version; `WLENT WLE-00001` shows an entry: type, programme, listing and status.

The `watchlist` record page (example `WLLST WLS-SANC-A`) shows: Name, List type, Authority, Jurisdiction, Published on. The `watchlist-entry` record page (example `WLENT WLE-00001`) shows: Entry type, Primary name, Programme, Country iso2, Listed on."""),
         ('cli', """```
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
```"""),
         ('yaml', """the contracts (`packs/*/contracts/<kind>.contract.yaml`) name the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Identifiers and aliases',
     "parts": [
         ('ui', """An entry's identifiers carry the normalised `ID_KEY` (upper case, letters and digits only). Aliases are shown for the reader and never used to match."""),
         ('cli', """```
python tools/drishti.py watchlists lookup watchlist-identifier WLI-000001
```"""),
         ('yaml', """the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`."""),
     ]},
    {"title": "The 'listed?' answer",
     "parts": [
         ('ui', """`WLMAT <id>` shows a party whose identifier equals a listed one: the match basis is always the exact identifier, with the screening team's review state.

The `party-listing` record page (example `WLMAT WLM-000001`) shows: Party id, Id type, Id value, Match basis, Matched on."""),
         ('cli', """```
python tools/drishti.py watchlists tally party-listing --by REVIEW_STATUS
```

Printed:

```
CONFIRMED_LISTED                  30
CLEARED                           14
UNDER_REVIEW                      14
```"""),
         ('yaml', """the contract (`packs/*/contracts/<kind>.contract.yaml`) names the command word, the key and the fields (first fields shown):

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
```"""),
     ]},
    {"title": 'Screen your own parties',
     "parts": [
         ('ui', """Write a JSONL file with `PARTY_ID`, `ID_TYPE` and `ID_VALUE` per line and run the match: only exact normalised identifiers on ACTIVE entries match; a name never does."""),
         ('cli', """```
python tools/drishti.py watchlists match --parties parties.jsonl
```"""),
         ('yaml', """the kinds and their contracts are listed in `module.yaml` under `provides: kinds:`."""),
     ]},
    {"title": 'Pivot and BI',
     "parts": [
         ('ui', """Open a pivot preset: `WLENTP` (entries by type and status); `WLIDNP` (identifiers by type); `WLMATP` (party listings by review state). The BI models are "List content", "Screening review" (`tables/watchlists/`)."""),
         ('cli', """the presets open from the command box by their word; the counts behind them come from `python tools/drishti.py watchlists tally <kind> --by <FIELD>`, as in the earlier steps."""),
         ('yaml', """a preset is a few lines of `console/pivot-presets.yaml`:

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
```"""),
     ]},
    {"title": 'Regenerate the sample (build-time)',
     "parts": [
         ('ui', """nothing to do; the sample is data the module ships."""),
         ('cli', """```
python modules/watchlists/tools/generate_data.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206
```

The same seed gives the same rows."""),
         ('yaml', """the files are named `<kind>.<YYYY-MM-DD>.jsonl.gz` under `data/testdata/<domain>/<kind>/`, one per business date (the layout rule is `tools/module-standard.yaml`)."""),
     ]},
], "next": """Load a real list of your authority with your own refresh script; install `aml`, `fraud` and `fcu` and open the entry an alert matched from its `LIST_ENTRY_REF`."""}
S["tutorial_steps"] = TUTORIAL_STEPS

if __name__ == "__main__":
    mf.run(S, MODULE, gen)
