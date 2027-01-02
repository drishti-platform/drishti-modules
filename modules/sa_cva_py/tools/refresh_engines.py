# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. Writes the module's engine build from its one source, the Python package and the kind contracts: ``python/sa_cva/schema.py`` (the
columns and types of each output), and under ``engines/``: one engine descriptor per engine (``engines/descriptors/<id>.engine.yaml``) and the
host's settings (``engines/<id>.yaml``). The engines are named with their classes in module.yaml (``engines.python``); nothing is Java. Run ``python modules/sa_cva_py/tools/refresh_engines.py`` after changing an engine, a contract or a parameter;
``--check`` fails when a generated file is not what this script writes (the module's test runs it)."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parent.parent
DESCRIPTORS = MODULE / "engines" / "descriptors"
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import engines as E, playground as P  # noqa: E402
from sa_cva.version import VERSION  # noqa: E402

ENGINE_IDS = {"sacva-capital": "sa-cva-sacva", "bacva-capital": "sa-cva-bacva"}
HEADER = """# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""
TYPES = {"id": "string", "text": "string", "date": "date", "timestamp": "timestamp", "amount": "number", "integer": "integer", "boolean": "boolean",
         "average": "number"}
OWN = MODULE / "packs" / "sa_cva_py" / "contracts"
SKIP = {"loaded_at"}                                       # set by the loader, never by an engine


def contract(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def columns(c: dict) -> list[tuple[str, str, bool]]:
    return [(f["name"], TYPES[f["type"]], f.get("presence") == "required") for f in c["fields"] if f["name"] not in SKIP]


def engine_id(kind: str) -> str:
    return ENGINE_IDS[kind]


def params() -> list[tuple[str, str, object]]:
    """The request's parameters: the business date and the optional parameter file."""
    return [("as-of", "text", ""), ("parameters-file", "text", "")]


WHAT_IF_LIMITS = {"m-cva": (0, 10), "hedging-disallowance-r": (0, 1), "ir-gamma": (0, 1), "fx-gamma": (0, 1)}
RECORD_TYPES = {"SENSITIVITY": "number", "EAD": "number", "EFFECTIVE_MATURITY": "number"}


def play_params(e) -> list[tuple[str, str]]:
    """The Playground output's own parameters as descriptor lines (name, the YAML of its declaration), after the two of ``params()``."""
    fields = P.BOOK_FIELDS if e is E.SaCva else P.EXPOSURE_FIELDS
    rec = "{ " + ", ".join(f"{P.field(f)}: {{ type: {RECORD_TYPES.get(f, 'text')} }}" for f in fields) + " }"
    out = [("book-from", f"{{ type: enum, options: {q(list(P.BOOK_FROM))}, default: demo, label: Book, help: \"demo: the demo book; given: the rows of the request\" }}"),
           ("book" if e is E.SaCva else "exposures", f"{{ type: records, fields: {rec}, label: {'Sensitivities' if e is E.SaCva else 'Netting sets'}, "
            f"help: \"the rows of the book, at most {P.MAX_ROWS} (book-from: given)\" }}")]
    if e is E.BaCva:
        out.append(("sacva-total", "{ type: number, label: SA-CVA of the book, help: \"the SA-CVA capital of the same book, for the ratio\" }"))
    for name, (lo, hi) in WHAT_IF_LIMITS.items():
        out.append((name, f"{{ type: number, min: {lo}, max: {hi}, label: {name}, help: \"a what-if value of {P.WHAT_IF_PARAMS[name]}; absent: the parameter file's\" }}"))
    return out


def q(v) -> str:
    return yaml.safe_dump(v, default_flow_style=True, width=10_000).strip().removesuffix("...").strip()


def used(c: dict) -> list[tuple[str, str, bool]]:
    """The columns of an input contract the package's code reads: the key, the dating column, and each column its code names (a column nobody reads is
    not asked of the lake: a nullable one the data never fills is not a column there, and its absence must not stop the engine)."""
    text = "".join(f.read_text(encoding="utf-8") for f in sorted((MODULE / "python" / "sa_cva").glob("*.py")))
    keep = set(c["key"]) | {"business_date"}
    return [(n, t, r) for n, t, r in columns(c) if n in keep or (n != "source" and (f'"{n}"' in text or f"'{n}'" in text))]


def descriptor(e) -> str:
    out = columns(contract(OWN / f"{e.kind}.contract.yaml"))
    ins = {k: contract(OWN / f"{k}.contract.yaml") for k in e.reads}
    optional: set = set()
    needs = list(e.reads)
    types = [f"{k}.{n}:{t}" for k, c in ins.items() for n, t, _ in used(c) if t != "string"]
    L = [HEADER.rstrip("\n"), "engine: 1", f"id: {engine_id(e.kind)}", f'version: {VERSION}', f"title: {q(e.__doc__.strip().split(' (')[0])}",
         f"about: {q(e.__doc__.strip() + ' Computed from supplied data under OSFI CAR 2027 Chapter 8: nothing is priced here. Written in Python and hosted by the worker shell. SAMPLE.')}",
         "publisher: { id: drishti, name: Ashutosh Sinha }", "product: drishti-engines", 'api: "0.1.3"', "snapshot:", "  dimensions: []", "inputs:"]
    for k, c in ins.items():
        cols = [n for n, _, _ in used(c)]
        # read in the session, every date the table holds (per: []): the engine picks the business date (as-of, or the latest for a lake book)
        L += [f"  {k}:", f"    contract: sa-cva-py/{k}@1", f"    about: {q('The ' + k + ' rows of the sa_cva_py module, read as the person who asks.')}",
              f"    key: {q(list(c['key']))}", f"    columns: {q(cols)}", "    mode: session", "    per: []",
              "    required: false"]                 # the capital and book outputs need it; the Playground output is answered without it
    L += ["options:", f"  column-types: {{ type: list, items: text, default: {q(types)}, label: Column types, help: \"INPUT.COLUMN:type of the columns that are not text.\" }}",
          "  worker-inputs: { type: enum, options: [files, mapped], default: mapped, label: Worker inputs, help: \"mapped: the engine reads through the SDK's columns, so a hot date is read in place when the caller sees all of it; files: always a written copy.\" }",
          "params:"]
    for n, t, d in params():
        L.append(f"  {n}: {{ type: {t}, default: {q(d)}, label: {n} }}")
    L += [f"  {n}: {decl}" for n, decl in play_params(e)]
    L += ["outputs:", f"  {e.kind}:", f"    title: {q(contract(OWN / f'{e.kind}.contract.yaml')['title'])}", f"    about: {q(e.__doc__.strip())}",
          f"    params: {q([n for n, _, _ in params()])}", f"    needs: {q(needs)}", f"    optional: {q(sorted(optional))}",
          f"    key: {q(list(contract(OWN / f'{e.kind}.contract.yaml')['key']))}", "    columns:"]
    for n, t, req in out:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if req else 'true'}, label: {n} }}")
    play = e.playground
    L.insert(L.index("outputs:"), "  netting-set: { type: text, default: '', label: Netting set, help: \"the netting set a book is read from the lake for (blank: every one, for the BA-CVA)\" }")
    L += [f"  {play}:", f"    title: {q(('SA-CVA' if e is E.SaCva else 'BA-CVA') + ' Playground')}",
          f"    about: {q(e.play.__doc__.strip())}",
          f"    params: {q([n for n, _, _ in params()] + [n for n, _ in play_params(e)])}", "    needs: []", "    optional: []",
          "    key: [ROW_ID]", "    columns:"]
    for n, t in P.COLUMNS[play]:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if n in ('ROW_ID', 'LEVEL', 'PARAMS_VERSION', 'source') else 'true'}, label: {n} }}")
    L += [f"  {e.book}:", f"    title: {q(('SA-CVA' if e is E.SaCva else 'BA-CVA') + ' Playground book from the lake')}", f"    about: {q(e.lake_book.__doc__.strip())}",
          f"    params: {q(['as-of', 'netting-set'])}", f"    needs: {q(list(e.reads))}", "    key: [ROW_ID]", "    columns:"]
    for n, t in P.COLUMNS[e.book]:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if n in ('ROW_ID', 'ROW_NO', 'source') else 'true'}, label: {n} }}")
    return "\n".join(L) + "\n"


def settings(e) -> str:
    """The module layer's engine file (``engines/<id>.yaml``): the host reads it when the module is on, with the descriptor in ``engines/descriptors/``. ``asks.refresh`` is what ``feeds.refresh`` runs; the output is stored as the kind of the module (its lake table), by business date."""
    eid = engine_id(e.kind)
    return (HEADER + f"# engines/{eid}.yaml: the host's settings of this engine, read while the module is on (its descriptor is in descriptors/; a site's\n"
            f"# config/engines/{eid}.yaml sits above it). The output is stored as the kind {e.kind} of the module.\n"
            f"drishti:\n  engines:\n    {eid}:\n      enabled: true\n      inputs:\n        " + "\n        ".join(f"{k}: {{ kinds: [ {k} ] }}" for k in e.reads)
            + f"\n      asks:\n        refresh: {{ outputs: [ {e.kind} ], as: system }}\n"
            f"      outputs:\n        {e.kind}: {{ store: {{ lake: \"${{lake.{MODULE.name}.root:${{lake.data.dir:${{drishti.data.dir}}}}/delta/{MODULE.name}}}/{MODULE.name}\", table: {e.kind}, mode: by-snapshot }} }}\n"
            f"      triggers:\n        - {{ on: data-version, ask: refresh }}\n      access:\n        visibility: row-rules\n")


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
    out = {MODULE / "python" / "sa_cva" / "schema.py": schema_py()}
    for e in E.ENGINES:
        out[DESCRIPTORS / f"{engine_id(e.kind)}.engine.yaml"] = descriptor(e)
        out[MODULE / "engines" / f"{engine_id(e.kind)}.yaml"] = settings(e)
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
