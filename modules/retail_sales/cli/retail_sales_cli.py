# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``retail`` command group of the retail_sales module: ``python tools/drishti.py retail_sales <command>``.

Every command reads the server through its public API (the search and entity calls) as the person whose token or login the CLI uses;
nothing is read from a file. The two exceptions work on the module's own test data and need no server: ``build`` loads it into a Delta lake and
``verify`` checks it against the pack's contracts (the Drishti Lake wheel must be importable; nothing is installed here). Data generation is the
module's tool ``tools/generate_data.py`` (see docs/DATA_GUIDE.md).
"""
import contextlib
import glob
import gzip
import json
import os
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
DOMAIN = "retail"
# kind -> (id column, latest-by column or None)
KINDS = {"store": ("STORE_ID", None), "product": ("SKU", None), "customer": ("CUSTOMER_ID", None), "promotion": ("PROMO_ID", None),
         "retail-calendar": ("CAL_DATE", None), "sales-line": ("ROW_ID", None), "stock-position": ("ROW_ID", None)}

@contextlib.contextmanager
def _home():
    """The module's folder; installed as a package (``<x>.dmod!/cli/...``), its test data and packs unpacked into a folder removed after."""
    head, packed, _ = str(__file__).partition(".dmod!")
    if not packed:
        yield MODULE
        return
    with tempfile.TemporaryDirectory(prefix="retail_sales-module-") as tmp, zipfile.ZipFile(head + ".dmod") as z:
        z.extractall(tmp, [n for n in z.namelist() if n.startswith(("data/testdata/", "packs/")) and not n.endswith("/")])
        yield Path(tmp)


# command name -> (help, mnemonic or None, default condition, arguments of the form (flag, help, field, kind))
COMMANDS = {
    'stores': ('list stores', 'RSTO', None, [('--country', 'ISO country code, e.g. US', 'COUNTRY_ISO2', 'text'), ('--format', 'hyper, super, convenience, online', 'FORMAT', 'text')]),
    'products': ('list products', 'RPRD', None, [('--category', 'level-1 category', 'CATEGORY_L1', 'text'), ('--brand', 'brand', 'BRAND', 'text')]),
    'promotions': ('list promotions', 'RPRM', None, [('--mechanic', 'percent_off, multibuy, price_cut, coupon', 'MECHANIC', 'text')]),
    'sales': ('list sales lines of a store and date', 'RSAL', None, [('--store', 'store id, e.g. RSTO-0002', 'STORE_ID', 'text'), ('--date', 'sale date YYYY-MM-DD', 'SALE_DATE', 'text'), ('--sku', 'product id', 'SKU', 'text')]),
    'stock-outs': ('list out-of-stock positions', 'RSTK', 'IS_OUT_OF_STOCK == true', [('--store', 'store id', 'STORE_ID', 'text'), ('--date', 'snapshot date', 'SNAPSHOT_DATE', 'text')]),
}


def register(groups, srv, ctx: dict) -> None:
    """Adds the ``retail`` group: ``about``, ``show`` and one command per list below."""
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    g = groups.add_parser("retail_sales", help="retail: stores, promotions, stock-outs, sales lines (reads the server)", description=__doc__.split("\n\n")[0])
    sub = g.add_subparsers(dest="retail_cmd", metavar="COMMAND", required=True)

    def about(a, extra=None) -> int:
        res = Api.from_args(a).json("GET", "/api/v1/retail_sales/about")
        if a.json:
            say_json(res)
        else:
            print(f"{res.get('id')} {res.get('version')}  landing {res.get('landing')}")
            print("kinds: " + ", ".join(res.get("kinds") or []))
        return 0

    p = sub.add_parser("about", help="what the module offers (id, version, landing, kinds)")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=about)

    def show(a, extra=None) -> int:
        res = Api.from_args(a).json("GET", f"/api/v1/entities/{a.kind}/{urllib.parse.quote(a.id, safe='')}/raw")
        say_json(res)
        return 0

    p = sub.add_parser("show", help="one record of a kind of this module, as the source produced it")
    p.add_argument("kind", help="a kind of the module (for example store)")
    p.add_argument("id", help="the record's id (for example RSTO-0002)")
    p.set_defaults(func=show)

    def _rows(path):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

    def load(a, data: Path) -> int:
        """Loads the JSONL test data into Delta tables, one table per kind, with the Lake Python loader (``python -m drishti_lake load``)."""
        for kind in a.only or list(KINDS):
            key, latest = KINDS[kind]
            cmd = [sys.executable, "-m", "drishti_lake", "load", "--quiet", "--set", f"source.files={data / DOMAIN / kind / '*.jsonl.gz'}",
                   "--set", f"source.id={key}", "--set", "target.format=delta", "--set", f"target.path={Path(a.lake) / DOMAIN / kind}",
                   "--set", f"target.domain={DOMAIN}", "--set", f"target.table={kind}", "--set", "target.mode=replace-date"]
            if latest:
                cmd += ["--set", f"source.latest-by={latest}"]
            if a.dry_run:
                print(" ".join(cmd))
                continue
            rc = subprocess.run(cmd).returncode
            if rc:
                raise CliError(f"loading {kind} failed ({rc})", rc)
        return 0

    def build(a, extra=None) -> int:
        with _home() as home:
            return load(a, Path(a.data) if a.data else home / "data" / "testdata")

    p = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake")
    p.add_argument("--lake", required=True, help="the lake's root folder (the [lake.retail] root of the app's .ini)")
    p.add_argument("--data", help="folder holding retail/<kind>/<kind>.<date>.jsonl.gz (default: the module's data/testdata)")
    p.add_argument("--only", action="append", choices=list(KINDS), help="a kind to load (repeat for several; default all)")
    p.add_argument("--dry-run", action="store_true", help="print the load commands, run nothing")
    p.set_defaults(func=build)

    def check(data: Path, contract_folder: Path) -> int:
        """Checks every row of the test data with the Lake contract checker, then the module's own relationship checks; exit 1 on any problem."""
        from drishti_lake import contracts
        bad, review, ids = 0, 0, {}
        for kind in KINDS:
            c = contracts.load(str(contract_folder / f"{kind}.contract.yaml"))
            con = contracts.reader.Contract(c) if hasattr(contracts.reader, "Contract") else c
            n = 0
            seen = set()
            for path in sorted(glob.glob(str(data / DOMAIN / kind / "*.jsonl.gz"))):
                for r in _rows(path):
                    n += 1
                    for p in contracts.record(con, r)[:3]:
                        print(f"{kind} {os.path.basename(path)}: {p}")
                        bad += 1
                    key = r.get("ROW_ID") or tuple(r.get(k) for k in c["key"]) + (r.get("business_date"),)
                    if key in seen:
                        print(f"{kind}: duplicate key {key}")
                        bad += 1
                    seen.add(key)
                    if kind == "sales-line":
                        if r["QTY"] == 0:
                            print(f"sales-line {r['ROW_ID']}: QTY is zero")
                            bad += 1
                        if abs(r["GROSS_AMOUNT"] - r["DISCOUNT_AMOUNT"] - r["NET_AMOUNT"]) > 0.011:
                            review += 1
                        if r["SALE_DATE"] != r["business_date"]:
                            print(f"sales-line {r['ROW_ID']}: SALE_DATE differs from business_date")
                            bad += 1
            ids[kind] = {k[0] if isinstance(k, tuple) else k for k in seen} if kind in ("store", "product", "promotion") else set()
            print(f"{kind:16s} {n:>8,d} rows")
        for kind, f_ref in (("sales-line", (("STORE_ID", "store"), ("SKU", "product"), ("PROMO_ID", "promotion"))), ("stock-position", (("STORE_ID", "store"), ("SKU", "product")))):
            for path in sorted(glob.glob(str(data / DOMAIN / kind / "*.jsonl.gz"))):
                for r in _rows(path):
                    for field, ref in f_ref:
                        if r.get(field) is not None and r[field] not in ids[ref]:
                            print(f"{kind} {r['ROW_ID']}: {field} {r[field]} is not in {ref}")
                            bad += 1
        print(f"{bad} problem(s); {review} review point(s) (net not equal to gross less discount)")
        return 1 if bad else 0

    def verify(a, extra=None) -> int:
        with _home() as home:
            return check(Path(a.data) if a.data else home / "data" / "testdata", home / "packs" / "retail_sales" / "contracts")

    p = sub.add_parser("verify", help="check the module's test data against the pack's contracts and its own relationship rules")
    p.add_argument("--data", help="folder holding retail/<kind>/<kind>.<date>.jsonl.gz (default: the module's data/testdata)")
    p.set_defaults(func=verify)

    def make(name, help_text, word, base_cond, args):
        def run(a, extra=None) -> int:
            conds = [base_cond] if base_cond else []
            for flag, _h, fld, how in args:
                v = getattr(a, flag.lstrip("-").replace("-", "_"))
                if v is None:
                    continue
                conds.append(f"{fld} == '{v}'" if how == "text" else f"{fld} {how} {v}")
            q = word + (" where " + " and ".join(conds) if conds else "") + f" limit {a.limit}"
            res = Api.from_args(a).json("GET", "/api/v1/search?" + urllib.parse.urlencode({"q": q}))
            if a.json:
                say_json(res)
                return 0
            rows = res.get("rows") or res.get("results") or res.get("entities") or []
            for r in rows:
                print("  ".join(str(r.get(k, "")) for k in ("id", "title") if k in r) or r)
            print(f"{len(rows)} row(s); query: {q}")
            return 0
        p = sub.add_parser(name, help=help_text)
        for flag, h, _fld, how in args:
            p.add_argument(flag, help=h)
        p.add_argument("--limit", type=int, default=50)
        p.add_argument("--json", action="store_true")
        p.set_defaults(func=run)

    for name, (help_text, word, cond, args) in COMMANDS.items():
        make(name, help_text, word, cond, args)
    if CliError is None:       # keeps the name used (the loader passes it for commands that raise)
        raise RuntimeError("no CliError")
