# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``energy-markets`` command group of the energy-markets module (module.yaml ``cli:``): the module's kinds and command words, one record, the module's
test data loaded into a Delta lake, and a check of that data against the module's contracts.

    drishti.py energy-markets kinds
    drishti.py energy-markets lookup <kind> <id> [--json]
    drishti.py energy-markets build --lake <name> [--lake-root <folder>] [--only <kind>] [--dry-run]
    drishti.py energy-markets verify [--only <kind>]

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
DOMAIN = "energy"
KINDS = {
    "energy-hub": [
        "EHUB",
        "HUB_ID",
        "Energy hub"
    ],
    "power-price": [
        "PWR",
        "HUB_ID+DELIVERY_DATE+HOUR_ENDING+PRICE_TYPE",
        "Power price"
    ],
    "power-load": [
        "PLOAD",
        "AREA_ID+DELIVERY_DATE+HOUR_ENDING",
        "Power load"
    ],
    "generation-mix": [
        "PGEN",
        "AREA_ID+DELIVERY_DATE+HOUR_ENDING+FUEL",
        "Generation mix"
    ],
    "gas-price": [
        "GASP",
        "HUB_ID+DELIVERY_DATE",
        "Gas price"
    ],
    "gas-storage": [
        "GSTO",
        "REGION+REPORT_DATE",
        "Gas storage"
    ],
    "outage": [
        "OUTG",
        "OUTAGE_ID+VERSION",
        "Outage"
    ]
}


def _rows(kind):
    for f in sorted((MODULE / "data" / "testdata" / DOMAIN / kind).glob("*.jsonl*")):
        op = gzip.open if f.suffix == ".gz" else open
        with op(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield f, json.loads(line)


def register(groups, srv, ctx):
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    q = lambda s: urllib.parse.quote(s, safe="")   # noqa: E731

    def cmd(a, extra):
        c = a.energy_markets_cmd
        if c == "kinds":
            for k, (word, key, label) in KINDS.items():
                print(f"{word:8} {k:14} key {key:14} {label}")
            return 0
        if c == "lookup":
            res = Api.from_args(a).json("GET", f"/api/v1/views/{q(a.kind)}/{q(a.id)}")
            if a.json:
                say_json(res)
            else:
                for k, v in (res.get("record") or res).items():
                    print(f"{k}: {v}")
            return 0
        kinds = [a.only] if a.only else list(KINDS)
        if c == "verify":
            bad = 0
            for k in kinds:
                n, key, seen = 0, KINDS[k][1].split("+"), set()
                for f, r in _rows(k):
                    n += 1
                    ident = tuple(r.get(x) for x in key)
                    if None in ident or ident in seen:
                        bad += 1
                        print(f"{k}: row {n}: missing or repeated key {key}")
                    seen.add(ident)
                    if not r.get("business_date") or not r.get("source"):
                        bad += 1
                        print(f"{k}: row {n}: business_date or source missing")
                print(f"{k}: {n} rows checked")
            return 1 if bad else 0
        if c == "build":
            drishti = Path(ctx["root"]) / "tools" / "drishti.py"
            for k in kinds:
                files = sorted((MODULE / "data" / "testdata" / DOMAIN / k).glob("*.jsonl*"))
                for f in files:
                    date = re.match(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)
                    cmd_l = [sys.executable, str(drishti), "lake", "build", "--from", str(f), "--lake", a.lake, "--new-table", "--domain", DOMAIN,
                             "--kind", k, "--table", k, "--key", KINDS[k][1].split("+")[0], "--mode", "overwrite-dates", "-q"]
                    if a.lake_root:
                        cmd_l += ["--lake-root", a.lake_root]
                    print(" ".join(cmd_l) if a.dry_run else f"{k} {date}")
                    if not a.dry_run:
                        rc = subprocess.run(cmd_l).returncode
                        if rc not in (0, 2):
                            raise CliError(f"lake build of {k} {date} failed ({rc})", rc)
            return 0
        return 2

    p = groups.add_parser("energy-markets", help="Energy markets: its kinds and words, one record, load the module's test data into a lake, verify it",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="energy_markets_cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds, command words and keys")
    lk = sub.add_parser("lookup", help="one record, as you", parents=[srv])
    lk.add_argument("kind", choices=list(KINDS))
    lk.add_argument("id")
    lk.add_argument("--json", action="store_true")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini)")
    b.add_argument("--lake-root")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify", help="check the test data: keys present and unique, business_date and source set")
    v.add_argument("--only", choices=list(KINDS))
    p.set_defaults(func=cmd, cmd=None)
