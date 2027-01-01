# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``ops`` command group of the it_operations module: ``python tools/drishti.py it_operations <command>``.

Every command reads the server through its public API (the search and entity calls) as the person whose token or login the CLI uses;
nothing is read from a file. The two exceptions work on the module's own test data and need no server: ``build`` loads it into a Delta lake and
``verify`` checks it against the pack's contracts (the Drishti Lake wheel must be importable; nothing is installed here). Data generation is the
module's tool ``tools/generate_data.py`` (see docs/DATA_GUIDE.md).
"""
import contextlib
import glob
import gzip
import json
import math
import os
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
DOMAIN = "ops"
# kind -> (id column, latest-by column or None)
KINDS = {"service": ("SERVICE_ID", None), "machine": ("HOST_ID", None), "slo": ("SLO_ID", None), "metric-sample": ("ROW_ID", None), "incident": ("INCIDENT_ID", "VERSION"),
         "change": ("CHANGE_ID", "VERSION"), "slo-result": ("ROW_ID", None), "cloud-cost": ("ROW_ID", None), "capacity-observation": ("ROW_ID", None),
         "capacity-plan": ("PLAN_ID", None), "metric-daily": ("ROW_ID", None)}
DERIVED = ("metric-daily",)
VERIFIED = [k for k in KINDS if k not in DERIVED]
UNIQ = {"incident": ("INCIDENT_ID", "VERSION"), "change": ("CHANGE_ID", "VERSION")}
REFS = {"machine": [("SERVICE_ID", "service")], "metric-sample": [("HOST_ID", "machine")], "incident": [("SERVICE_ID", "service")], "change": [("SERVICE_ID", "service")],
        "slo": [("SERVICE_ID", "service")], "slo-result": [("SLO_ID", "slo")], "cloud-cost": [("SERVICE_ID", "service")]}

def _derive_daily(data: Path, out: Path) -> None:
    """Rolls metric-sample up into <out>/ops/metric-daily/metric-daily.<date>.jsonl.gz: min, max, average and 95th percentile per host, metric and day."""
    target = out / DOMAIN / "metric-daily"
    target.mkdir(parents=True, exist_ok=True)
    for path in sorted(glob.glob(str(data / DOMAIN / "metric-sample" / "*.jsonl.gz"))):
        groups: dict = {}
        day = None
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                day = r["business_date"]
                groups.setdefault((r["HOST_ID"], r["METRIC"], r["UNIT"]), []).append(r["VALUE"])
        with gzip.open(target / f"metric-daily.{day}.jsonl.gz", "wt", encoding="utf-8") as g:
            for (host, metric, unit), vs in sorted(groups.items()):
                vs.sort()
                p95 = vs[min(len(vs) - 1, int(0.95 * len(vs)))]
                g.write(json.dumps({"ROW_ID": f"MTD-{host[5:]}-{metric}-{day.replace('-', '')}", "HOST_ID": host, "METRIC": metric, "UNIT": unit, "MIN": min(vs), "MAX": max(vs),
                                    "AVG": round(sum(vs) / len(vs), 3), "P95": p95, "business_date": day, "source": "derived"}, separators=(",", ":")) + "\n")


@contextlib.contextmanager
def _home():
    """The module's folder; installed as a package (``<x>.dmod!/cli/...``), its test data and packs unpacked into a folder removed after."""
    head, packed, _ = str(__file__).partition(".dmod!")
    if not packed:
        yield MODULE
        return
    with tempfile.TemporaryDirectory(prefix="it_operations-module-") as tmp, zipfile.ZipFile(head + ".dmod") as z:
        z.extractall(tmp, [n for n in z.namelist() if n.startswith(("data/testdata/", "packs/")) and not n.endswith("/")])
        yield Path(tmp)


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
    g = groups.add_parser("it_operations", help="ops: services, hosts, incidents, changes, SLOs, cloud cost, capacity (reads the server)", description=__doc__.split("\n\n")[0])
    sub = g.add_subparsers(dest="ops_cmd", metavar="COMMAND", required=True)

    def about(a, extra=None) -> int:
        res = Api.from_args(a).json("GET", "/api/v1/it_operations/about")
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

    def _rows(path):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)

    def load(a, data: Path) -> int:
        """Loads the JSONL test data into Delta tables, one table per kind, with the Lake Python loader (``python -m drishti_lake load``)."""
        kinds = a.only or list(KINDS)
        with tempfile.TemporaryDirectory(prefix="it_operations-derived-") as tmp:
            if "metric-daily" in kinds and not a.dry_run:
                _derive_daily(data, Path(tmp))        # metric-daily is derived, never committed: written to a folder removed on exit
            for kind in kinds:
                key, latest = KINDS[kind]
                folder = Path(tmp) if kind in DERIVED else data
                cmd = [sys.executable, "-m", "drishti_lake", "load", "--quiet", "--set", f"source.files={folder / DOMAIN / kind / '*.jsonl.gz'}",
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
    p.add_argument("--lake", required=True, help="the lake's root folder (the [lake.ops] root of the app's .ini)")
    p.add_argument("--data", help="folder holding ops/<kind>/<kind>.<date>.jsonl.gz (default: the module's data/testdata)")
    p.add_argument("--only", action="append", choices=list(KINDS), help="a kind to load (repeat for several; default all)")
    p.add_argument("--dry-run", action="store_true", help="print the load commands, run nothing")
    p.set_defaults(func=build)

    def check(data: Path, contract_folder: Path) -> int:
        """Checks every row of the test data with the Lake contract checker, then the module's own relationship checks; exit 1 on any problem."""
        from drishti_lake import contracts
        bad, ids = 0, {"service": set(), "machine": set(), "slo": set()}
        key_of = {"service": "SERVICE_ID", "machine": "HOST_ID", "slo": "SLO_ID"}
        for kind in VERIFIED:
            c = contracts.load(str(contract_folder / f"{kind}.contract.yaml"))
            con = contracts.reader.Contract(c) if hasattr(contracts.reader, "Contract") else c
            n, seen = 0, set()
            for path in sorted(glob.glob(str(data / DOMAIN / kind / "*.jsonl.gz"))):
                for r in _rows(path):
                    n += 1
                    for p in contracts.record(con, r)[:3]:
                        print(f"{kind} {os.path.basename(path)}: {p}")
                        bad += 1
                    key = (r["ROW_ID"] if "ROW_ID" in r else tuple(r[k] for k in UNIQ.get(kind, c["key"])), r["business_date"])
                    if key in seen:
                        print(f"{kind}: duplicate key {key}")
                        bad += 1
                    seen.add(key)
                    if kind in key_of:
                        ids[kind].add(r[key_of[kind]])
                    if kind == "incident":
                        if not 1 <= r["SEVERITY"] <= 4:
                            print(f"incident {r['INCIDENT_ID']}: SEVERITY outside 1 to 4")
                            bad += 1
                        if r.get("RESOLVED_AT") and r["RESOLVED_AT"] < r["OPENED_AT"]:
                            print(f"incident {r['INCIDENT_ID']}: RESOLVED_AT before OPENED_AT")
                            bad += 1
                    if kind == "cloud-cost" and (not math.isfinite(r["COST"]) or not r.get("CURRENCY")):
                        print(f"cloud-cost {r['ROW_ID']}: COST not finite or no currency")
                        bad += 1
                    if kind == "slo-result":
                        if not 0 <= r["ATTAINMENT"] <= 1 or abs(r["GOOD_EVENTS"] / r["TOTAL_EVENTS"] - r["ATTAINMENT"]) > 1e-6:
                            print(f"slo-result {r['ROW_ID']}: ATTAINMENT outside 0 to 1 or not good over total")
                            bad += 1
            print(f"{kind:22s} {n:>8,d} rows")
        for kind, refs in REFS.items():
            for path in sorted(glob.glob(str(data / DOMAIN / kind / "*.jsonl.gz"))):
                for r in _rows(path):
                    for field, ref in refs:
                        if r.get(field) is not None and r[field] not in ids[ref]:
                            print(f"{kind}: {field} {r[field]} is not in {ref}")
                            bad += 1
        print(f"{bad} problem(s)")
        return 1 if bad else 0

    def verify(a, extra=None) -> int:
        with _home() as home:
            return check(Path(a.data) if a.data else home / "data" / "testdata", home / "packs" / "it_operations" / "contracts")

    p = sub.add_parser("verify", help="check the module's test data against the pack's contracts and its own relationship rules")
    p.add_argument("--data", help="folder holding ops/<kind>/<kind>.<date>.jsonl.gz (default: the module's data/testdata)")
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
