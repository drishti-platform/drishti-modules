# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the module's engine build from its one source, the Python package and the kind contracts: ``python/energy_analytics/schema.py`` (the
columns and types of each output), and under ``engines/``: one engine descriptor per analytic, one generated line of Java per descriptor
(``class <Id>Engine extends WorkerEngine``, whose constructor names the worker class), the services file, the author's package index and the host's
settings sample. Run ``python modules/energy_analytics_py/tools/refresh_engines.py`` after changing an engine, a contract or a parameter;
``--check`` fails when a generated file is not what this script writes (the module's test runs it)."""
from __future__ import annotations

import sys
from dataclasses import fields
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parent.parent
PROJECT = MODULE / "engines" / "energy_analytics_py"                  # the Maven project of the engine JAR (engines/<project>/); engines/ itself holds the settings <id>.yaml and the JAR
sys.path.insert(0, str(MODULE / "python"))
from energy_analytics import engines as E  # noqa: E402
from energy_analytics.base import Params  # noqa: E402

VERSION = "0.1.0"
PREFIX = "energy-analytics-"
PACKAGE = "com.ash.drishtiplatform.modules.energyanalyticspy.engines"
HEADER = """# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""
JAVA_HEADER = """/*
 * Project Drishti · Any data. Any domain. One grammar.
 *
 * Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
 * All rights reserved.
 *
 * PROPRIETARY AND CONFIDENTIAL.
 *
 * See the LICENSE file in the root of this repository for the full terms.
 */
"""
TYPES = {"id": "string", "text": "string", "date": "date", "timestamp": "timestamp", "amount": "number", "integer": "integer", "boolean": "boolean",
         "average": "number"}
ENERGY_MARKETS = MODULE.parent / "energy_markets" / "packs" / "energy_markets" / "contracts"
OWN = MODULE / "packs" / "energy_analytics_py" / "contracts"
SKIP = {"loaded_at"}                                       # set by the loader, never by an engine


def contract(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def columns(c: dict) -> list[tuple[str, str, bool]]:
    return [(f["name"], TYPES[f["type"]], f.get("presence") == "required") for f in c["fields"] if f["name"] not in SKIP]


def camel(kind: str) -> str:
    return "".join(p.capitalize() for p in kind.split("-"))


def engine_id(kind: str) -> str:
    return PREFIX + kind


def class_name(kind: str) -> str:
    return "EnergyAnalytics" + camel(kind) + "Engine"


def params() -> list[tuple[str, str, object]]:
    out = []
    for f in fields(Params):
        d = f.default
        if isinstance(d, tuple):
            continue
        out.append((f.name.replace("_", "-"), "text" if isinstance(d, str) else "int" if isinstance(d, int) else "number", d))
    return [("as-of", "text", "")] + out


def q(v) -> str:
    return yaml.safe_dump(v, default_flow_style=True, width=10_000).strip().removesuffix("...").strip()


def used(e, c: dict) -> list[tuple[str, str, bool]]:
    """The columns of an input contract the package's code reads: the key and the dating column every input has, and each column its module names (a
    column nobody reads is not asked of the lake: a nullable one the data never fills is not a column there, and its absence must not stop the engine)."""
    text = "".join(f.read_text(encoding="utf-8") for f in sorted((MODULE / "python" / "energy_analytics").glob("*.py")) if f.name != "schema.py")   # the helpers the analytics share too
    keep = set(c["key"]) | {"business_date"}
    return [(n, t, r) for n, t, r in columns(c) if n in keep or (n != "source" and (f'"{n}"' in text or f"'{n}'" in text))]   # `source` is what the engines stamp on their own rows, never an input they read


def descriptor(e) -> str:
    out = columns(contract(OWN / f"{e.kind}.contract.yaml"))
    ins = {k: contract(ENERGY_MARKETS / f"{k}.contract.yaml") for k in e.reads}
    optional = set(e.optional)
    needs = [k for k in e.reads if k not in optional]
    types = [f"{k}.{n}:{t}" for k, c in ins.items() for n, t, _ in used(e, c) if t != "string"]
    L = [HEADER.rstrip("\n"), "engine: 1", f"id: {engine_id(e.kind)}", f'version: {VERSION}', f"title: {q(e.__doc__.strip().split(':')[0])}",
         f"about: {q(e.__doc__.strip() + ' A statistic of supplied data: nothing is priced or forecast. Written in Python and hosted by the worker shell.')}",
         "publisher: { id: drishti, name: Ashutosh Sinha }", "product: drishti-engines", 'api: "0.1.3"', "snapshot:", "  dimensions: []", "inputs:"]
    for k, c in ins.items():
        cols = [n for n, _, _ in used(e, c)]
        L += [f"  {k}:", f"    contract: energy/{k}@1", f"    about: {q('The ' + k + ' rows of the energy_markets module, read as the person who asks.')}",
              f"    key: {q(list(c['key']))}", f"    columns: {q(cols)}", "    mode: session", "    per: []"] + ([] if k in needs else ["    required: false"])
    L += ["options:", f"  column-types: {{ type: list, items: text, default: {q(types)}, label: Column types, help: \"INPUT.COLUMN:type of the columns that are not text.\" }}",
          "params:"]
    for n, t, d in params():
        L.append(f"  {n}: {{ type: {t}, default: {q(d)}, label: {n} }}")
    L += ["outputs:", f"  {e.kind}:", f"    title: {q(contract(OWN / f'{e.kind}.contract.yaml')['title'])}", f"    about: {q(e.__doc__.strip())}",
          f"    params: {q([n for n, _, _ in params()])}", f"    needs: {q(needs)}", f"    optional: {q(sorted(optional))}",
          f"    key: {q(list(contract(OWN / f'{e.kind}.contract.yaml')['key']))}", "    columns:"]
    for n, t, req in out:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if req else 'true'}, label: {n} }}")
    return "\n".join(L) + "\n"


def java(e) -> str:
    return (JAVA_HEADER + f"package {PACKAGE};\n\nimport com.ash.drishtiplatform.api.engine.Descriptors;\n"
            "import com.ash.drishtiplatform.engines.worker.WorkerEngine;\n\n"
            f"/** The generated class of the engine {engine_id(e.kind)}: its descriptor and the Python class it runs ({e.__name__}). */\n"
            f"public final class {class_name(e.kind)} extends WorkerEngine {{\n\n    public {class_name(e.kind)}() {{\n"
            f"        super(Descriptors.of({class_name(e.kind)}.class, \"{engine_id(e.kind)}\"), {class_name(e.kind)}.class.getClassLoader(),\n"
            f"                \"python:energy_analytics.engines:{e.__name__}\");\n    }}\n}}\n")


def settings(e) -> str:
    """The module layer's engine file (``engines/<id>.yaml``): the host reads it when the module is on, with the engine JAR the module ships in the
    same folder. ``asks.refresh`` is what ``feeds.refresh`` runs; the output is stored as the kind of the module (its lake table), by business date."""
    eid = engine_id(e.kind)
    return (HEADER + f"# engines/{eid}.yaml: the host's settings of this engine, read while the module is on (the engine JAR the module ships is in this folder; a site's\n"
            f"# config/engines/{eid}.yaml sits above it). The output is stored as the kind {e.kind} of the module.\n"
            f"drishti:\n  engines:\n    {eid}:\n      enabled: true\n      inputs:\n        " + "\n        ".join(f"{k}: {{ kinds: [ {k} ] }}" for k in e.reads)
            + f"\n      asks:\n        refresh: {{ outputs: [ {e.kind} ], as: system }}\n"
            f"      outputs:\n        {e.kind}: {{ store: {{ lake: \"${{lake.root}}/{MODULE.name}\", table: {e.kind}, mode: by-snapshot }} }}\n"
            f"      triggers:\n        - {{ on: data-version, ask: refresh }}\n      access:\n        visibility: row-rules\n")


def package_index() -> str:
    root = MODULE / "python"
    files = sorted(p.relative_to(root).as_posix() for p in (root / "energy_analytics").rglob("*.py"))
    return "\n".join(files) + "\n"


def schema_py() -> str:
    L = [HEADER + '"""The columns and Data Protocol types of each output kind, written by tools/refresh_engines.py from the kind contracts (one source): the engine\n'
         'hands the host the columns of its contract in order, with the host carriers (dates as ISO text, numbers float64), whatever route stores the kind."""', "", "OUTPUTS = {"]
    for e in E.ENGINES:
        L.append(f'    "{e.kind}": [')
        L += [f'        ("{n}", "{t}"),' for n, t, _ in columns(contract(OWN / f"{e.kind}.contract.yaml"))]
        L.append("    ],")
    L.append("}")
    return "\n".join(L) + "\n"


def wanted() -> dict[Path, str]:
    out = {MODULE / "python" / "energy_analytics" / "schema.py": schema_py(), PROJECT / "src" / "main" / "resources" / "engine-code" / "index.txt": package_index()}
    services = []
    for e in E.ENGINES:
        out[PROJECT / "src" / "main" / "resources" / "META-INF" / "drishti-engine" / f"{engine_id(e.kind)}.engine.yaml"] = descriptor(e)
        out[PROJECT / "src" / "main" / "java" / Path(*PACKAGE.split(".")) / f"{class_name(e.kind)}.java"] = java(e)
        out[MODULE / "engines" / f"{engine_id(e.kind)}.yaml"] = settings(e)
        services.append(f"{PACKAGE}.{class_name(e.kind)}")
    out[PROJECT / "src" / "main" / "resources" / "META-INF" / "services" / "com.ash.drishtiplatform.api.engine.Engine"] = "\n".join(services) + "\n"
    return out


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    for path, text in wanted().items():
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            stale.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8", newline="\n")
    for p in stale:
        print(("stale: " if check else "wrote: ") + str(p.relative_to(MODULE)))
    return 1 if check and stale else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
