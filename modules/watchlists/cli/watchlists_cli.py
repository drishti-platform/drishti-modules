# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``watchlists`` command group of the watchlists module (module.yaml ``cli:``): the module's kinds and command words, one record, the module's
synthetic test data loaded into a Delta lake, a check of that data against the module's contracts and rules, and a count by a field.

    drishti.py watchlists kinds
    drishti.py watchlists lookup <kind> <id> [--json]
    drishti.py watchlists build --lake <name or folder> [--only <kind>] [--dry-run]
    drishti.py watchlists verify [--only <kind>]
    drishti.py watchlists tally <kind> --by <FIELD> [--sum <FIELD>]
    drishti.py watchlists match --parties <jsonl of {PARTY_ID, ID_TYPE, ID_VALUE}>   (exact identifier join; no name is ever matched)

Nothing here names a folder: the module's own folder is where this file is installed, the lake is the one you name.
"""
import argparse
import gzip
import json
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
DOMAIN = "watchlists"
KINDS = {
    "watchlist": [
        "WLLST",
        "LIST_ID",
        "Watch list"
    ],
    "watchlist-entry": [
        "WLENT",
        "ENTRY_ID",
        "List entry"
    ],
    "watchlist-identifier": [
        "WLIDN",
        "IDENTIFIER_ID",
        "List identifier"
    ],
    "watchlist-alias": [
        "WLALS",
        "ALIAS_ID",
        "List alias"
    ],
    "party-listing": [
        "WLMAT",
        "MATCH_ID",
        "Party listing"
    ]
}
RULES = {
    "watchlist-entry": [
        {
            "type": "order",
            "a": "LISTED_ON",
            "b": "DELISTED_ON",
            "text": "an entry is delisted after it is listed"
        }
    ]
}


def _rows(kind):
    for f in sorted((MODULE / "data" / "testdata" / DOMAIN / kind).glob("*.jsonl*")):
        op = gzip.open if f.suffix == ".gz" else open
        with op(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield f, json.loads(line)


def _rule_message(rule, r):
    w = rule.get("when")
    if w and r.get(w[0]) not in w[1]:
        return None
    a, b = r.get(rule["a"]), r.get(rule.get("b", "_"))
    if rule["type"] == "differ" and a is not None and b is not None and a == b:
        return rule.get("text") or f"{rule['a']} and {rule['b']} must differ"
    if rule["type"] == "order" and a is not None and b is not None and a > b:
        return rule.get("text") or f"{rule['a']} must not be after {rule['b']}"
    if rule["type"] == "present" and r.get(rule["a"]) is None:
        return rule.get("text") or f"{rule['a']} must be present"
    return None


def register(groups, srv, ctx):
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    q = lambda s: urllib.parse.quote(s, safe="")   # noqa: E731

    def cmd(a, extra):
        c = a.watchlists_cmd
        if c == "kinds":
            for k, (word, key, label) in KINDS.items():
                print(f"{word:8} {k:26} key {key:30} {label}")
            return 0
        if c == "lookup":
            res = Api.from_args(a).json("GET", f"/api/v1/views/{q(a.kind)}/{q(a.id)}")
            if a.json:
                say_json(res)
            else:
                for k, v in (res.get("record") or res).items():
                    print(f"{k}: {v}")
            return 0
        kinds = [a.only] if getattr(a, "only", None) else list(KINDS)
        if c == "verify":
            bad = 0
            for k in kinds:
                n, key, seen = 0, KINDS[k][1].split("+"), set()
                for f, r in _rows(k):
                    n += 1
                    ident = (tuple(r.get(x) for x in key), r.get("business_date"))
                    if None in ident[0] or ident in seen:
                        bad += 1
                        print(f"{k}: row {n}: missing or repeated key {key}")
                    seen.add(ident)
                    if not r.get("business_date") or not r.get("source"):
                        bad += 1
                        print(f"{k}: row {n}: business_date or source missing")
                    for rule in RULES.get(k, []):
                        m = _rule_message(rule, r)
                        if m:
                            bad += 1
                            print(f"{k}: row {n}: {m}")
                print(f"{k}: {n} rows checked")
            return 1 if bad else 0
        if c == "tally":
            if a.kind not in KINDS:
                raise CliError(f"unknown kind {a.kind}", 2)
            tot = {}
            for f, r in _rows(a.kind):
                key = str(r.get(a.by))
                n, s = tot.get(key, (0, 0.0))
                tot[key] = (n + 1, s + (float(r.get(a.sum) or 0) if a.sum else 0.0))
            for key, (n, s) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
                print(f"{key:28} {n:7d}" + (f" {s:18,.2f}" if a.sum else ""))
            return 0
        if c == "build":
            drishti = Path(ctx["root"]) / "tools" / "drishti.py"
            for k in kinds:
                files = sorted((MODULE / "data" / "testdata" / DOMAIN / k).glob("*.jsonl*"))
                for f in files:
                    date = re.search(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)
                    cmd_l = [sys.executable, str(drishti), "lake", "build", "--from", str(f), "--lake", a.lake, "--new-table", "--domain", DOMAIN,
                             "--kind", k, "--table", k, "--key", KINDS[k][1].split("+")[0], "--as-of", date, "--mode", "overwrite-dates", "-q"]
                    print(" ".join(cmd_l) if a.dry_run else f"{k} {date}")
                    if not a.dry_run:
                        rc = subprocess.run(cmd_l).returncode
                        if rc not in (0, 2):
                            raise CliError(f"lake build of {k} {date} failed ({rc})", rc)
            return 0
        if c == "match":
            norm = lambda v: re.sub(r"[^A-Z0-9]", "", str(v).upper())   # noqa: E731
            dates = {}
            for f, r in _rows("watchlist-entry"):
                dates.setdefault(r["ENTRY_ID"], (f.name, r["STATUS"]))
            active = {e for e, (_, st) in dates.items() if st == "ACTIVE"}
            idx = {}
            for f, r in _rows("watchlist-identifier"):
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
            return 0
        return 2

    p = groups.add_parser("watchlists", help="Watch lists: its kinds and words, one record, load the module's test data into a lake, verify it",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="watchlists_cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds, command words and keys")
    lk = sub.add_parser("lookup", help="one record, as you", parents=[srv])
    lk.add_argument("kind", choices=list(KINDS))
    lk.add_argument("id")
    lk.add_argument("--json", action="store_true")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini) or a lake folder")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify", help="check the test data: keys present and unique, business_date and source set, the module's rules")
    v.add_argument("--only", choices=list(KINDS))
    t = sub.add_parser("tally", help="count the test rows of a kind by a field (and add up another)")
    t.add_argument("kind", choices=list(KINDS))
    t.add_argument("--by", required=True, help="a column of the kind")
    t.add_argument("--sum", help="a numeric column to add up")
    m = sub.add_parser("match", help="which parties carry an identifier that is on an active list entry (exact normalised key; never a name)")
    m.add_argument("--parties", required=True, help="a JSONL file: one party per line with PARTY_ID, ID_TYPE, ID_VALUE")
    p.set_defaults(func=cmd, cmd=None)
