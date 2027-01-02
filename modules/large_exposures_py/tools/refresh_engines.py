# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the module's engine build from its one source, the Python package and the kind contracts: ``python/large_exposures/schema.py`` (the
columns and types of the output kind), and under ``engines/``: the engine's descriptor (``engines/descriptors/large-exposures.engine.yaml``) and the
host's settings (``engines/large-exposures.yaml``). The engine is named with its class in module.yaml (``engines.python``); nothing is Java. Run
``python modules/large_exposures_py/tools/refresh_engines.py`` after changing the engine, a contract or a parameter; ``--check`` fails when a
generated file is not what this script writes (the module's test runs it)."""
from __future__ import annotations

import sys
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parent.parent
DESCRIPTORS = MODULE / "engines" / "descriptors"
OWN = MODULE / "packs" / "large_exposures_py" / "contracts"
SACCR_CONTRACT = MODULE.parent / "sa_ccr_py" / "packs" / "sa_ccr_py" / "contracts" / "saccr-ead.contract.yaml"
ENGINE_ID = "large-exposures"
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
SKIP = {"loaded_at"}                                       # set by the loader, never by an engine
WHAT_IF_LIMITS = {"reporting-threshold": (0.01, 0.5), "limit-general": (0.01, 1)}
#: the columns of the SA-CCR engine's saccr-ead this engine reads (its optional input; the SA-CCR module's contract when it is beside this one)
SACCR_USED = [("ROW_ID", "string", True), ("LEVEL", "string", True), ("NETTING_SET_ID", "string", False), ("EAD", "number", False),
              ("business_date", "date", True)]


def contract(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def columns(c: dict) -> list[tuple[str, str, bool]]:
    return [(f["name"], TYPES[f["type"]], f.get("presence") == "required") for f in c["fields"] if f["name"] not in SKIP]


def q(v) -> str:
    return yaml.safe_dump(v, default_flow_style=True, width=10_000).strip().removesuffix("...").strip()


def _package():
    sys.path.insert(0, str(MODULE / "python"))
    from large_exposures import engines as E, playground as P, report as R  # noqa: E402
    from large_exposures.records import CAPITAL_FIELDS, COUNTERPARTY_FIELDS, EXPOSURE_FIELDS, FLAGS, NUMBERS, field  # noqa: E402
    from large_exposures.version import VERSION  # noqa: E402
    return E, P, R, CAPITAL_FIELDS, COUNTERPARTY_FIELDS, EXPOSURE_FIELDS, FLAGS, NUMBERS, field, VERSION


def used(c: dict, fields) -> list[tuple[str, str, bool]]:
    """The columns of an input contract the package's code reads: the key, the dating column, and the fields its record reader takes
    (``records.COUNTERPARTY_FIELDS``, ``EXPOSURE_FIELDS``, ``CAPITAL_FIELDS``)."""
    keep = set(c["key"]) | {"business_date"} | set(fields)
    return [(n, t, r) for n, t, r in columns(c) if n in keep]


def out_columns(L: list, cols, required) -> None:
    L.append("    columns:")
    for n, t in cols:
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if n in required else 'true'}, label: {n} }}")


def descriptor() -> str:
    E, P, R, CAP, CPF, XF, FLAGS, NUMBERS, field, VERSION = _package()

    def records(fields) -> str:
        return "{ " + ", ".join(f"{field(f)}: {{ type: {'number' if f in NUMBERS else 'bool' if f in FLAGS else 'text'} }}" for f in fields) + " }"
    e = E.LargeExposures
    kind_c = contract(OWN / f"{e.kind}.contract.yaml")
    reads = {"le-counterparties": CPF, "le-exposures": XF, "le-capital": CAP}
    ins = {k: used(contract(OWN / f"{k}.contract.yaml"), reads[k]) for k in e.reads}
    ins["saccr-ead"] = SACCR_USED
    types = [f"{k}.{n}:{t}" for k, cols in ins.items() for n, t, _ in cols if t != "string"]
    about = e.__doc__.strip() + " Computed from supplied data under OSFI Guideline B-2: nothing is valued or filed here. Written in Python and hosted by the worker shell."
    L = [HEADER.rstrip("\n"), "engine: 1", f"id: {ENGINE_ID}", f"version: {VERSION}", "title: Large exposures under OSFI Guideline B-2", f"about: {q(about)}",
         "publisher: { id: drishti, name: Ashutosh Sinha }", "product: drishti-engines", 'api: "0.1.3"', "snapshot:", "  dimensions: []", "inputs:"]
    for k, cols in ins.items():
        saccr = k == "saccr-ead"
        L += [f"  {k}:", f"    contract: {'sa-ccr-py' if saccr else 'large-exposures-py'}/{k}@1",
              f"    about: {q(('The SA-CCR engine' + chr(39) + 's EAD by netting set (the sa_ccr_py module, when installed)') if saccr else ('The ' + k + ' rows of the large_exposures_py module'))}, read as the person who asks.",
              f"    key: {q(['ROW_ID'] if saccr else list(contract(OWN / f'{k}.contract.yaml')['key']))}", f"    columns: {q([n for n, _, _ in cols])}",
              "    mode: session", "    per: []", "    required: false"]       # the kind, the explanation and the return need the three; the Playground none
    L += ["options:", f"  column-types: {{ type: list, items: text, default: {q(types)}, label: Column types, help: \"INPUT.COLUMN:type of the columns that are not text.\" }}",
          "params:", "  as-of: { type: text, default: '', label: as-of, help: \"the business date; blank: the latest the exposures hold\" }",
          "  parameters-file: { type: text, default: '', label: parameters-file }",
          "  largest: { type: number, min: 1, max: 500, label: Largest, help: \"the length of the largest-exposures list (default: the parameter file's, 20)\" }",
          "  entity: { type: text, default: '', label: Entity, help: \"the group (GRP-CP-001) or counterparty (CP-007) to explain\" }",
          "  book-from: { type: enum, options: [demo, given], default: demo, label: Book, help: \"demo: the demo book; given: the rows of the request\" }",
          f"  capital: {{ type: records, fields: {records(CAP)}, label: Tier 1, help: \"one row: Tier 1 and the bank's kind (book-from: given)\" }}",
          f"  counterparties: {{ type: records, fields: {records(CPF)}, label: Counterparties, help: \"at most {P.MAX_ROWS} (book-from: given)\" }}",
          f"  exposures: {{ type: records, fields: {records(XF)}, label: Exposures, help: \"at most {P.MAX_ROWS} (book-from: given)\" }}"]
    L += [f"  {n}: {{ type: number, min: {lo}, max: {hi}, label: {n}, help: \"a what-if value of {P.WHAT_IF_PARAMS[n]}; absent: the parameter file's\" }}"
          for n, (lo, hi) in WHAT_IF_LIMITS.items()]
    day = ["as-of", "parameters-file", "largest"]
    wi = list(WHAT_IF_LIMITS)
    L += ["outputs:", f"  {e.kind}:", f"    title: {q(kind_c['title'])}", f"    about: {q(e.__doc__.strip())}", f"    params: {q(day)}",
          f"    needs: {q(list(e.reads))}", f"    optional: {q(list(e.optional))}", f"    key: {q(list(kind_c['key']))}", "    columns:"]
    for n, t, req in columns(kind_c):
        L.append(f"      - {{ name: {n}, type: {t}, nullable: {'false' if req else 'true'}, label: {n} }}")
    L += [f"  {P.EXPLAIN}:", "    title: Large exposures explanation of a group or counterparty", f"    about: {q(e.explain.__doc__.strip())}",
          f"    params: {q(day + ['entity'] + wi)}", f"    needs: {q(list(e.reads))}", f"    optional: {q(list(e.optional))}", "    key: [ROW_ID]"]
    out_columns(L, R.EXPLAIN_COLUMNS, ("ROW_ID", "ENTITY_ID", "STEP", "PARAMS_VERSION", "source"))
    L += [f"  {P.OSFI930}:", "    title: OSFI930-shaped worksheets", "    about: \"The two worksheets of the OSFI930 Large Exposures Return (Connected Counterparties, Individual Counterparties) for the bank's own review: amounts in thousands, shares in percent; nothing is filed.\"",
          f"    params: {q(day)}", f"    needs: {q(list(e.reads))}", f"    optional: {q(list(e.optional))}", "    key: [ROW_ID]"]
    out_columns(L, R.OSFI930_COLUMNS, ("ROW_ID", "SHEET", "ROW_NO", "source"))
    L += [f"  {P.OUTPUT}:", "    title: Large exposures Playground", f"    about: {q(e.play.__doc__.strip())}",
          f"    params: {q(['as-of', 'parameters-file', 'largest', 'entity', 'book-from', 'capital', 'counterparties', 'exposures'] + wi)}",
          "    needs: []", "    optional: []", "    key: [ROW_ID]"]
    out_columns(L, P.PLAY_COLUMNS, ("ROW_ID", "LEVEL", "PARAMS_VERSION", "source"))
    L += [f"  {P.DEMO_BOOK}:", "    title: Large exposures Playground demo book", f"    about: {q(' '.join(e.demo_book.__doc__.split()))}",
          "    params: []", "    needs: []", "    optional: []", "    key: [ROW_ID]"]
    out_columns(L, P.BOOK_COLUMNS, ("ROW_ID", "LEVEL", "ROW_NO", "source"))
    return "\n".join(L) + "\n"


def settings() -> str:
    """The module layer's engine file (``engines/large-exposures.yaml``): the host reads it when the module is on, with the descriptor in ``engines/descriptors/``."""
    E = _package()[0]
    e = E.LargeExposures
    return (HEADER + f"# engines/{ENGINE_ID}.yaml: the host's settings of this engine, read while the module is on (its descriptor is in descriptors/; a site's\n"
            f"# config/engines/{ENGINE_ID}.yaml sits above it). The output is stored as the kind {e.kind} of the module. saccr-ead is the SA-CCR\n"
            "# module's: absent when that module is not installed, and the derivatives then use the EAD supplied.\n"
            f"drishti:\n  engines:\n    {ENGINE_ID}:\n      enabled: true\n      inputs:\n        "
            + "\n        ".join(f"{k}: {{ kinds: [ {k} ] }}" for k in list(e.reads) + list(e.optional))
            + f"\n      asks:\n        refresh: {{ outputs: [ {e.kind} ], as: system }}\n"
            f"      outputs:\n        {e.kind}: {{ store: {{ lake: \"${{lake.{MODULE.name}.root:${{lake.data.dir:${{drishti.data.dir}}}}/delta/{MODULE.name}}}/{MODULE.name}\", table: {e.kind}, mode: by-snapshot }} }}\n"
            f"      triggers:\n        - {{ on: data-version, ask: refresh }}\n      access:\n        visibility: row-rules\n")


def schema_py() -> str:
    L = [HEADER + '"""The columns and Data Protocol types of the output kind, written by tools/refresh_engines.py from the kind contract (one source): the engine\n'
         'hands the host the columns of its contract in order, with the host carriers (dates as ISO text, numbers float64), whatever route stores the kind."""', "", "OUTPUTS = {"]
    for k in ("large-exposures",):
        L.append(f'    "{k}": [')
        L += [f'        ("{n}", "{t}"),' for n, t, _ in columns(contract(OWN / f"{k}.contract.yaml"))]
        L.append("    ],")
    L.append("}")
    return "\n".join(L) + "\n"


def main(argv: list[str]) -> int:
    check = "--check" in argv
    stale = []
    schema = MODULE / "python" / "large_exposures" / "schema.py"
    for path, make in ((schema, schema_py), (DESCRIPTORS / f"{ENGINE_ID}.engine.yaml", descriptor), (MODULE / "engines" / f"{ENGINE_ID}.yaml", settings)):
        text = make()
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
