# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``ops`` command group of the it-operations module: ``python tools/drishti.py it-operations <command>``.

Every command reads the server through its public API (the search and entity calls) as the person whose token or login the CLI uses;
nothing is read from a file. Data generation and loading are the module's tools (see docs/DATA_GUIDE.md), not this group.
"""
import urllib.parse

# command name -> (help, mnemonic or None, default condition, arguments of the form (flag, help, field, kind))
COMMANDS = {
    'services': ('list services', 'SVC', None, [('--tier', '1 to 4', 'TIER', 'text'), ('--team', 'owner team', 'OWNER_TEAM', 'text')]),
    'hosts': ('list hosts', 'HOST', None, [('--status', 'up, down, maintenance', 'STATUS', 'text'), ('--role', 'server, console, lake, engine', 'ROLE', 'text')]),
    'incidents': ('list incidents', 'INC', None, [('--state', 'open, mitigated, resolved, closed', 'STATE', 'text'), ('--service', 'service id', 'SERVICE_ID', 'text'), ('--max-severity', '1 (worst) to 4: only this severe or worse', 'SEVERITY', '<=')]),
    'changes': ('list changes', 'CHG', None, [('--state', 'planned, approved, done, failed, rolled_back', 'STATE', 'text'), ('--service', 'service id', 'SERVICE_ID', 'text')]),
    'slos': ('list service level objectives', 'SLO', None, [('--service', 'service id', 'SERVICE_ID', 'text')]),
    'slo-results': ('list SLO results', 'SLOR', None, [('--slo', 'SLO id', 'SLO_ID', 'text'), ('--date', 'result date', 'RESULT_DATE', 'text')]),
    'cost': ('list cloud cost lines', 'COST', None, [('--account', 'cloud account', 'ACCOUNT_ID', 'text'), ('--date', 'usage date', 'USAGE_DATE', 'text'), ('--service', 'service id', 'SERVICE_ID', 'text')]),
    'capacity': ('list capacity observations', 'CAPO', None, [('--node', 'node id', 'NODE_ID', 'text'), ('--resource', 'cpu, heap, disk, lake_bytes, connections', 'RESOURCE', 'text')]),
}


def register(groups, srv, ctx: dict) -> None:
    """Adds the ``ops`` group: ``about``, ``show`` and one command per list below."""
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    g = groups.add_parser("it-operations", help="ops: services, hosts, incidents, changes, SLOs, cloud cost, capacity (reads the server)", description=__doc__.split("\n\n")[0])
    sub = g.add_subparsers(dest="ops_cmd", metavar="COMMAND", required=True)

    def about(a, extra=None) -> int:
        res = Api.from_args(a).json("GET", "/api/v1/it-operations/about")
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
    p.add_argument("kind", help="a kind of the module (for example service)")
    p.add_argument("id", help="the record's id (for example SVC-PAYMENTS)")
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
