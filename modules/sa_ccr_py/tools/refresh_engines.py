# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the module's engine build from its one source, the Python package and the kind contracts: ``python/sa_ccr/schema.py`` (the columns and
types of the output kind), and under ``engines/``: the engine's descriptor (``engines/descriptors/sa-ccr.engine.yaml``) and the host's settings
(``engines/sa-ccr.yaml``). The engine is named with its class in module.yaml (``engines.python``); nothing is Java. Run
``python modules/sa_ccr_py/tools/refresh_engines.py`` after changing the engine, a contract or a parameter; ``--check`` fails when a generated file
is not what this script writes (the module's test runs it)."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parent.parent
DESCRIPTORS = MODULE / "engines" / "descriptors"
sys.path.insert(0, str(MODULE / "python"))
from sa_ccr import engines as E, playground as P  # noqa: E402
from sa_ccr.records import SET_FIELDS, TRADE_FIELDS, field  # noqa: E402
from sa_ccr.version import VERSION  # noqa: E402

ENGINE_ID = "sa-ccr"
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
OWN = MODULE / "packs" / "sa_ccr_py" / "contracts"
SKIP = {"loaded_at"}                                       # set by the loader, never by an engine
WHAT_IF_LIMITS = {"alpha": (1, 3), "multiplier-floor": (0, 1), "supervisory-duration-rate": (0.0001, 0.5)}
NUMBERS = {"NOTIONAL", "START_YEARS", "END_YEARS", "MATURITY_YEARS", "EXERCISE_YEARS", "STRIKE", "UNDERLYING_PRICE", "SHIFT", "ATTACHMENT",
           "DETACHMENT", "MTM", "THRESHOLD", "MTA", "NICA", "VM_HELD", "MPOR_DAYS", "MARGIN_FREQUENCY_DAYS", "DISPUTES", "LIFE_YEARS", "DELTA"}
FLAGS = {"IS_INDEX", "MARGINED", "CLEARED", "ILLIQUID_COLLATERAL"}


def contract(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def columns(c: dict) -> list[tuple[str, str, bool]]:
    return [(f["name"], TYPES[f["type"]], f.get("presence") == "required") for f in c["fields"] if f["name"] not in SKIP]


def q(v) -> str:
    return yaml.safe_dump(v, default_flow_style=True, width=10_000).strip().removesuffix("...").strip()


def records(fields) -> str:
    return "{ " + ", ".join(f"{field(f)}: {{ type: {'number' if f in NUMBERS else 'bool' if f in FLAGS else 'text'} }}" for f in fields) + " }"


def used(c: dict) -> list[tuple[str, str, bool]]:
    """The columns of an input contract the package's code reads: the key, the dating column, and each column its code names."""
    text = "".join(f.read_text(encoding="utf-8") for f in sorted((MODULE / "python" / "sa_ccr").glob("*.py")))
    keep = set(c["key"]) | {"business_date"}
    return [(n, t, r) for n, t, r in columns(c) if n in keep or (n != "source" and (f'"{n}"' in text or f"'{n}'" in text))]


BASE = [("as-of", "text", ""), ("parameters-file", "text", "")]


def what_if_params() -> list[tuple[str, str]]:
    return [(n, f"{{ type: number, min: {lo}, max: {hi}, label: {n}, help: \"a what-if value of {P.WHAT_IF_PARAMS[n]}; absent: the parameter file's\" }}")
            for n, (lo, hi) in WHAT_IF_LIMITS.items()]


def out_columns(L: list, cols, required=("ROW_ID", "LEVEL", "PARAMS_VERSION", "source")) -> None:
    L.append("    columns:")
    for n, t in cols:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if n in required else 'true'}, label: {n} }}")


def descriptor() -> str:
    e = E.SaCcr
    kind_c = contract(OWN / f"{e.kind}.contract.yaml")
    ins = {k: contract(OWN / f"{k}.contract.yaml") for k in e.reads}
    types = [f"{k}.{n}:{t}" for k, c in ins.items() for n, t, _ in used(c) if t != "string"]
    about = e.__doc__.strip() + " Computed from supplied data under OSFI CAR Chapter 7: nothing is priced here. Written in Python and hosted by the worker shell."
    L = [HEADER.rstrip("\n"), "engine: 1", f"id: {ENGINE_ID}", f"version: {VERSION}", f"title: {q(e.__doc__.strip().split(' (')[0])}", f"about: {q(about)}",
         "publisher: { id: drishti, name: Ashutosh Sinha }", "product: drishti-engines", 'api: "0.1.3"', "snapshot:", "  dimensions: []", "inputs:"]
    for k, c in ins.items():
        L += [f"  {k}:", f"    contract: sa-ccr-py/{k}@1", f"    about: {q('The ' + k + ' rows of the sa_ccr_py module, read as the person who asks.')}",
              f"    key: {q(list(c['key']))}", f"    columns: {q([n for n, _, _ in used(c)])}", "    mode: session", "    per: []",
              "    required: false"]                 # the EAD, book and explain outputs need them; the Playground and the proxy are answered without them
    L += ["options:", f"  column-types: {{ type: list, items: text, default: {q(types)}, label: Column types, help: \"INPUT.COLUMN:type of the columns that are not text.\" }}",
          "params:"]
    L += [f"  {n}: {{ type: {t}, default: {q(d)}, label: {n} }}" for n, t, d in BASE]
    L += ["  netting-set: { type: text, default: '', label: Netting set, help: \"the netting set a book or an explanation is read from the lake for\" }",
          "  book-from: { type: enum, options: [demo, given], default: demo, label: Book, help: \"demo: the demo book; given: the terms and rows of the request\" }",
          f"  terms: {{ type: records, fields: {records(SET_FIELDS)}, label: Netting set terms, help: \"one row: the netting set's margin terms (book-from: given)\" }}",
          f"  book: {{ type: records, fields: {records(TRADE_FIELDS)}, label: Trades, help: \"the trades of the netting set, at most {P.MAX_ROWS} (book-from: given)\" }}",
          f"  candidates: {{ type: records, fields: {records(('ID', 'ASSET_CLASS', 'NOTIONAL', 'DELTA', 'LIFE_YEARS'))}, label: Candidates, "
          f"help: \"the what-if's candidate trades, at most {P.MAX_CANDIDATES}: the asset class in words, the notional, the delta and the life in years\" }}"]
    L += [f"  {n}: {decl}" for n, decl in what_if_params()]
    base = [n for n, _, _ in BASE]
    wi = list(WHAT_IF_LIMITS)
    L += ["outputs:", f"  {e.kind}:", f"    title: {q(kind_c['title'])}", f"    about: {q(e.__doc__.strip())}", f"    params: {q(base)}",
          f"    needs: {q(list(e.reads))}", "    optional: []", f"    key: {q(list(kind_c['key']))}", "    columns:"]
    for n, t, req in columns(kind_c):
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if req else 'true'}, label: {n} }}")
    L += [f"  {P.OUTPUT}:", "    title: SA-CCR Playground", f"    about: {q(e.play.__doc__.strip())}",
          f"    params: {q(base + ['book-from', 'terms', 'book'] + wi)}", "    needs: []", "    optional: []", "    key: [ROW_ID]"]
    out_columns(L, P.PLAY_COLUMNS)
    L += [f"  {P.BOOK}:", "    title: SA-CCR Playground book from the lake", f"    about: {q(' '.join(e.lake_book.__doc__.split()))}",
          f"    params: {q(['as-of', 'netting-set'])}", f"    needs: {q(list(e.reads))}", "    key: [ROW_ID]"]
    out_columns(L, P.BOOK_COLUMNS, ("ROW_ID", "LEVEL", "ROW_NO", "source"))
    L += [f"  {P.DEMO_BOOK}:", "    title: SA-CCR Playground demo book", f"    about: {q(' '.join(e.demo_book.__doc__.split()))}",
          "    params: []", "    needs: []", "    optional: []", "    key: [ROW_ID]"]
    out_columns(L, P.BOOK_COLUMNS, ("ROW_ID", "LEVEL", "ROW_NO", "source"))
    L += [f"  {P.EXPLAIN}:", "    title: SA-CCR explanation of a netting set", f"    about: {q(e.explain.__doc__.strip())}",
          f"    params: {q(base + ['netting-set'] + wi)}", f"    needs: {q(list(e.reads))}", "    key: [ROW_ID]"]
    out_columns(L, P.EXPLAIN_COLUMNS, ("ROW_ID", "NETTING_SET_ID", "STEP", "PARAMS_VERSION", "source"))
    L += [f"  {P.PROXY}:", "    title: SA-CCR scale of the exposure what-if's candidates", f"    about: {q(' '.join(e.scales.__doc__.split()))}",
          f"    params: {q(['parameters-file', 'candidates'])}", "    needs: []", "    optional: []", "    key: [ROW_ID]"]
    out_columns(L, P.PROXY_COLUMNS, ("ROW_ID", "ROW_NO", "SCALE", "PARAMS_VERSION", "source"))
    return "\n".join(L) + "\n"


def settings() -> str:
    """The module layer's engine file (``engines/sa-ccr.yaml``): the host reads it when the module is on, with the descriptor in ``engines/descriptors/``."""
    e = E.SaCcr
    return (HEADER + f"# engines/{ENGINE_ID}.yaml: the host's settings of this engine, read while the module is on (its descriptor is in descriptors/; a site's\n"
            f"# config/engines/{ENGINE_ID}.yaml sits above it). The output is stored as the kind {e.kind} of the module.\n"
            f"drishti:\n  engines:\n    {ENGINE_ID}:\n      enabled: true\n      inputs:\n        " + "\n        ".join(f"{k}: {{ kinds: [ {k} ] }}" for k in e.reads)
            + f"\n      asks:\n        refresh: {{ outputs: [ {e.kind} ], as: system }}\n"
            f"      outputs:\n        {e.kind}: {{ store: {{ lake: \"${{lake.{MODULE.name}.root:${{lake.data.dir:${{drishti.data.dir}}}}/delta/{MODULE.name}}}/{MODULE.name}\", table: {e.kind}, mode: by-snapshot }} }}\n"
            f"      triggers:\n        - {{ on: data-version, ask: refresh }}\n      access:\n        visibility: row-rules\n")


def schema_py() -> str:
    L = [HEADER + '"""The columns and Data Protocol types of the output kind, written by tools/refresh_engines.py from the kind contract (one source): the engine\n'
         'hands the host the columns of its contract in order, with the host carriers (dates as ISO text, numbers float64), whatever route stores the kind."""', "", "OUTPUTS = {"]
    for k in ("saccr-ead",):
        L.append(f'    "{k}": [')
        L += [f'        ("{n}", "{t}"),' for n, t, _ in columns(contract(OWN / f"{k}.contract.yaml"))]
        L.append("    ],")
    L.append("}")
    return "\n".join(L) + "\n"


def wanted() -> dict[Path, str]:
    return {MODULE / "python" / "sa_ccr" / "schema.py": schema_py(), DESCRIPTORS / f"{ENGINE_ID}.engine.yaml": descriptor(),
            MODULE / "engines" / f"{ENGINE_ID}.yaml": settings()}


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
