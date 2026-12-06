# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``retail`` command group of the retail-sales module: ``python tools/drishti.py retail-sales <command>``.

Every command reads the server through its public API (the search and entity calls) as the person whose token or login the CLI uses;
nothing is read from a file. Data generation and loading are the module's tools (see docs/DATA_GUIDE.md), not this group.
"""
import urllib.parse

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
    g = groups.add_parser("retail-sales", help="retail: stores, promotions, stock-outs, sales lines (reads the server)", description=__doc__.split("\n\n")[0])
    sub = g.add_subparsers(dest="retail_cmd", metavar="COMMAND", required=True)

    def about(a, extra=None) -> int:
        res = Api.from_args(a).json("GET", "/api/v1/retail-sales/about")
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
