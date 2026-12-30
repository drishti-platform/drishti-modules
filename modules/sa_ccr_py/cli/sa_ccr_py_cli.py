# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``sa_ccr_py`` command group of the sa_ccr_py module (module.yaml ``cli:``): the module's kinds and command words, one record, the module's
test data loaded into a Delta lake, and a check of that data against the module's contracts.

    drishti.py sa_ccr_py kinds
    drishti.py sa_ccr_py lookup <kind> <id> [--json]
    drishti.py sa_ccr_py build --lake <name or folder> [--only <kind>] [--dry-run]
    drishti.py sa_ccr_py verify [--only <kind>]
Nothing here names a folder: the module's own folder is where this file is installed (or, read straight out of its package, the package:
its data files and packs are unpacked into a scratch folder for the command and removed after), the lake is the one you name.
"""
import argparse
import contextlib
import gzip
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

DOMAIN = "sa_ccr_py"
KINDS = {
    "saccr-netting-sets": [
        "CCRNS",
        "NETTING_SET_ID",
        "SA-CCR netting sets"
    ],
    "saccr-trades": [
        "CCRTR",
        "TRADE_ID",
        "SA-CCR trades"
    ],
    "saccr-ead": [
        "SACCR",
        "ROW_ID",
        "SA-CCR exposure at default"
    ],
    "sa-ccr": [
        "CCRSUP",
        "CALC_ID",
        "SA-CCR figures supplied"
    ]
}
RULES = {}


def _package():
    """The package (.dmod) this file was read from (the framework imports a module's commands straight out of it: ``<x>.dmod!/cli/...``), else None."""
    head, bang, _ = str(__file__).partition(".dmod!")
    return Path(head + ".dmod") if bang else None


@contextlib.contextmanager
def _home():
    """The module's folder: where this file is installed; for a package, its data files and packs unpacked into a scratch folder (TMPDIR), removed after."""
    pkg = _package()
    if pkg is None:
        yield Path(__file__).resolve().parent.parent
        return
    with tempfile.TemporaryDirectory(prefix=f"{DOMAIN}-module-") as tmp, zipfile.ZipFile(pkg) as z:
        names = [n for n in z.namelist() if n.startswith(("data/testdata/", "packs/")) and not n.endswith("/")]
        z.extractall(tmp, names)                  # extractall keeps every name inside tmp
        yield Path(tmp)

#: kinds read from a table of another lake (the table keeps its folder): {kind: {lake, domain}}
TABLES = {"sa-ccr": {"lake": "demo", "domain": "credit"}}


def _files(home, kind):
    return sorted((home / "data" / "testdata" / DOMAIN / kind).glob("*.jsonl*"))


def _all_files(home, kinds, CliError):
    """{kind: its data files}; refuses (exit 1) when the kinds asked for have no data file at all, naming where it looked."""
    out = {k: _files(home, k) for k in kinds}
    if not any(out.values()):
        raise CliError(f"no data files of {', '.join(kinds)} under {home / 'data' / 'testdata' / DOMAIN} (module read from {_package() or home})", 1)
    return out


def _read(f):
    op = gzip.open if f.suffix == ".gz" else open
    with op(f, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def _rows(home, kind):
    """(file, row) of every data row of the kind, file by file."""
    for f in _files(home, kind):
        for r in _read(f):
            yield f, r


def _rule_message(rule, r):
    """What a row breaks of one of the module's rules (differ, order, present; ``when`` limits it to some values), else None."""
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


def _pack_of(home, kind, CliError):
    """The module's pack folder that declares the kind: lake build lays the table out as that pack declares (promoted columns, key, domain)."""
    import yaml
    for y in sorted((home / "packs").glob("*/pack.yaml")):
        if kind in ((yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("kinds") or []):
            return y.parent
    raise CliError(f"no pack of the module declares the kind {kind} (looked in {home / 'packs'})", 1)


def _row_id(pack, kind):
    """The field that identifies one record of the kind, as lake build takes it (one field): the pack's table id (``lake: tables:
    <domain>.<kind>: id:``, the same as a named lake's file), else the kind's key when that is one field, else None (lake build decides)."""
    import yaml
    m = yaml.safe_load((pack / "pack.yaml").read_text(encoding="utf-8")) or {}
    tables = (m.get("lake") or {}).get("tables") or {}
    entry = tables.get(f"{DOMAIN}.{kind}") or tables.get(kind) or {}
    key = KINDS[kind][1]
    return entry.get("id") or (key if "+" not in key else None)


def _settings_args():
    """``--settings`` as this drishti.py run was given it (with its profiles): the child lake build reads the same settings files."""
    javacmd = sys.modules.get("javacmd")          # drishti.py's own record of the settings files it was started with
    named = javacmd.settings()[0] if javacmd is not None and hasattr(javacmd, "settings") else ""
    return ["--settings", named] if named else []


def register(groups, srv, ctx):
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    q = lambda s: urllib.parse.quote(s, safe="")   # noqa: E731

    def cmd(a, extra):
        c = a.sa_ccr_py_cmd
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
        with _home() as home:
            kinds = [a.only] if a.only else list(KINDS)
            if c == "build" and not getattr(a, "only", None):
                for k in [k for k in kinds if k in TABLES]:
                    print(f"{k}: not loaded here; it is a table of the lake {TABLES[k]['lake']}: build --lake <that lake> --only {k}")
                kinds = [k for k in kinds if k not in TABLES]
            files = _all_files(home, kinds, CliError)
            if c == "verify":
                bad = 0
                for k in kinds:
                    n, key, seen = 0, KINDS[k][1].split("+"), set()
                    for f in files[k]:
                        for r in _read(f):
                            n += 1
                            ident = tuple(r.get(x) for x in key)                        # a key is unique within its business date
                            if None in ident or (ident, r.get("business_date")) in seen:
                                bad += 1
                                print(f"{k}: row {n}: missing or repeated key {key}")
                            seen.add((ident, r.get("business_date")))
                            if not r.get("business_date") or not r.get("source"):
                                bad += 1
                                print(f"{k}: row {n}: business_date or source missing")
                            for rule in RULES.get(k, []):
                                m = _rule_message(rule, r)
                                if m:
                                    bad += 1
                                    print(f"{k}: row {n}: {m}")
                    print(f"{k}: {n} rows checked" + ("" if files[k] else " (no data file)"))
                return 1 if bad else 0
            if c == "build":
                # the one loader, as every load runs it: the pack's layout (promoted columns, key), the settings files this run was given, its exit code
                drishti = Path(ctx["root"]) / "tools" / "drishti.py"
                for k in kinds:
                    if not files[k]:
                        print(f"{k}: no data file, nothing to load")
                    pack = _pack_of(home, k, CliError) if files[k] else None
                    rid = _row_id(pack, k) if pack else None       # the whole record id: never one part of a compound key
                    for f in files[k]:
                        date = re.search(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)
                        cmd_l = [sys.executable, str(drishti), *_settings_args(), "lake", "build", "--from", str(f), "--lake", a.lake,
                                 "--pack", str(pack), "--domain", TABLES.get(k, {}).get("domain", DOMAIN), "--kind", k, *(["--key", rid] if rid else []),
                                 "--as-of", date, "--mode", "overwrite-dates", "-q"]
                        print(" ".join(cmd_l) if a.dry_run else f"{k} {date}")
                        if not a.dry_run:
                            rc = subprocess.run(cmd_l).returncode
                            if rc != 0:
                                raise CliError(f"lake build of {k} {date} failed with exit code {rc} (lake build: 1 a failure, 2 rows rejected, 3 the table locked)", rc)
                return 0
        return 2

    p = groups.add_parser("sa_ccr_py", help="SA-CCR: its kinds and words, one record, load the module's test data into a lake, verify it",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="sa_ccr_py_cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds, command words and keys")
    lk = sub.add_parser("lookup", help="one record, as you", parents=[srv])
    lk.add_argument("kind", choices=list(KINDS))
    lk.add_argument("id")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini) or a lake folder")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify", help="check the test data: keys present and unique, business_date and source set")
    v.add_argument("--only", choices=list(KINDS))
    p.set_defaults(func=cmd, cmd=None)
