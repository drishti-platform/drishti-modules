#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The shared function-docs generator: each module's functions table, written into its README and GUIDE from the ONE source, the code.

Sources (read without running anything):

* Java: ``java/<id>/src/main/java/**/<Cls>Functions.java``: the ``Provided`` entries (name, arguments, description), ``EXAMPLES`` and ``WORKED``
  (the reading is ``calcjava.load``, which the Java lanes already use);
* Python calc functions: ``python/<pkg>/functions.py``: ``FUNCTIONS`` (name -> function; the signature is the ``def``, the description the first
  docstring line), ``EXAMPLES`` (name -> expression) and ``WORKED`` (``name(arguments) = result`` lines, run by ``tests/test_<id>_functions.py``);
* Python engines: ``python/<pkg>/engines.py``: the classes of ``ENGINES``; each carries ``kind``, ``word``, ``reads`` as literals and its first
  docstring line as the description.

Output, between markers (the heading stays the module's own COMMANDS section; the folder standard's ``functions.yaml`` ``calc:`` / ``engines:``
rows come from the same readers, ``rows(<id>)``):

    <!-- calc-functions:begin ... -->  the functions table   (Java or Python)
    <!-- engines:begin ... -->         the engines table     (Python)

    python tools/functions_doc.py                 # write every module that has code (README.md and docs/GUIDE.md)
    python tools/functions_doc.py <id>...         # only these
    python tools/functions_doc.py --check         # compare only; exit 1 on a difference (tools/test_functions_doc.py runs this)

How another module adopts it: give the code its ``EXAMPLES`` and ``WORKED`` (Java: constants of ``<Cls>Functions``; Python: ``functions.py``),
put the two markers (or the old function table, which is replaced once) in the README and the GUIDE, run the tool, and add a test that
runs every WORKED line (Java: ``<Cls>FunctionsDocsTest`` and ``WorkedCheck`` from ``calcjava.py scaffold``; Python: see
``energy-analytics-py/tests``). ``--check`` then fails whenever code and docs differ.
"""
from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calcjava  # noqa: E402

MODULES = calcjava.MODULES
CALC_BEGIN, CALC_END = calcjava.BEGIN, calcjava.END
ENG_BEGIN = "<!-- engines:begin (generated from the module's python/<package>/engines.py by tools/functions_doc.py; do not edit by hand) -->"
ENG_END = "<!-- engines:end -->"
ENG_MARKED = re.compile(re.escape(ENG_BEGIN.split(" (")[0]) + r".*?" + re.escape(ENG_END), re.S)
COMMANDS_HEADING = re.compile(r"(?im)^##\s+(?:\d+\.\s+)?(?:commands.*)$")
TARGETS = ("README.md", "docs/GUIDE.md")


# ----------------------------------------------------------------------------------------------------------- readers
def py_package(mid: str) -> Path | None:
    cfg = MODULES / mid / "python" / "module-python.yaml"
    if not cfg.is_file():
        return None
    y = yaml.safe_load(cfg.read_text(encoding="utf-8"))
    return MODULES / mid / y.get("folder", "python") / y["package"]


def _literal(node):
    try:
        return ast.literal_eval(node)
    except (ValueError, SyntaxError):
        return None


def py_functions(mid: str) -> list[dict]:
    """The Python calc functions of ``functions.py``: name, args, about, example, worked."""
    pkg = py_package(mid)
    f = pkg / "functions.py" if pkg else None
    if f is None or not f.is_file():
        return []
    tree = ast.parse(f.read_text(encoding="utf-8"))
    defs = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    consts = {t.id: n.value for n in tree.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    table = consts.get("FUNCTIONS")
    names = [k.value for k in table.keys] if isinstance(table, ast.Dict) else []
    impl = {k.value: v.id for k, v in zip(table.keys, table.values)} if isinstance(table, ast.Dict) else {}
    examples = _literal(consts["EXAMPLES"]) if "EXAMPLES" in consts else {}
    worked = _literal(consts["WORKED"]) if "WORKED" in consts else []
    out = []
    for n in names:
        d = defs.get(impl.get(n, n))
        args = ", ".join(a.arg for a in d.args.args) if d else ""
        about = (ast.get_docstring(d) or "").split("\n\n")[0].replace("\n", " ").strip() if d else ""
        out.append({"name": n, "args": args, "about": about, "example": (examples or {}).get(n, ""),
                    "worked": [w for w in worked or [] if w.startswith(n + "(")]})
    return out


def py_engines(mid: str) -> list[dict]:
    """The engine classes of ``engines.py`` listed in ``ENGINES``: name, kind, word, reads, about."""
    pkg = py_package(mid)
    f = pkg / "engines.py" if pkg else None
    if f is None or not f.is_file():
        return []
    tree = ast.parse(f.read_text(encoding="utf-8"))
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    listed = []
    for n in tree.body:
        if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "ENGINES" for t in n.targets) and isinstance(n.value, ast.List):
            listed = [e.id for e in n.value.elts if isinstance(e, ast.Name)]
    out = []
    for cname in listed or [c for c in classes if c != "Engine"]:
        c = classes[cname]
        attrs: dict = {}
        for s in c.body:
            if isinstance(s, ast.Assign):
                targets = s.targets[0].elts if isinstance(s.targets[0], ast.Tuple) else s.targets
                values = s.value.elts if isinstance(s.targets[0], ast.Tuple) else [s.value]
                for t, v in zip(targets, values):
                    if isinstance(t, ast.Name):
                        attrs[t.id] = _literal(v)
        out.append({"name": cname, "entry": f"{pkg.name}.engines:{cname}", "kind": attrs.get("kind"), "word": attrs.get("word"),
                    "reads": attrs.get("reads") or [], "about": (ast.get_docstring(c) or "").split("\n\n")[0].replace("\n", " ").strip()})
    return out


def rows(mid: str) -> dict:
    """What the folder standard's ``functions.yaml`` ``calc:`` and ``engines:`` sections hold, from the code."""
    calc = calcjava.load(mid) or py_functions(mid)
    return {"calc": [{"name": f["name"], "signature": f"{f['name']}({f['args']})", "about": f["about"], "example": f["example"],
                      "worked": (f["worked"] or [""])[0]} for f in calc],
            "engines": [{k: e[k] for k in ("name", "entry", "kind", "word", "reads", "about")} for e in py_engines(mid)]}


# ---------------------------------------------------------------------------------------------------------- tables
def calc_block(mid: str) -> str | None:
    if calcjava.load(mid):
        return calcjava.block(mid)
    fns = py_functions(mid)
    if not fns:
        return None
    t = ["| Function | Arguments | What it does | Example | Worked value |", "|---|---|---|---|---|"]
    for f in fns:
        t.append(f"| `{f['name']}` | `{f['args']}` | {f['about']} | `{f['example']}` | " + "; ".join(f"`{w}`" for w in f["worked"][:1]) + " |")
    return CALC_BEGIN.replace("Java FunctionProvider by tools/calcjava.py", "python/<package>/functions.py by tools/functions_doc.py") \
        + "\n\n" + "\n".join(t) + "\n\n" + CALC_END


def engines_block(mid: str) -> str | None:
    es = py_engines(mid)
    if not es:
        return None
    t = ["| Engine | Word | Kind it writes | Reads (energy-markets tables) | What it does |", "|---|---|---|---|---|"]
    for e in es:
        t.append(f"| `{e['name']}` | `{e['word']}` | `{e['kind']}` | {', '.join('`' + r + '`' for r in e['reads'])} | {e['about']} |")
    return ENG_BEGIN + "\n\n" + "\n".join(t) + "\n\n" + ENG_END


def _insert(text: str, block: str) -> str:
    """Puts a new block at the end of the COMMANDS section (before the next ``## `` heading), or at the end of the text."""
    m = COMMANDS_HEADING.search(text)
    if not m:
        return text.rstrip("\n") + "\n\n## COMMANDS\n\n" + block + "\n"
    nxt = re.search(r"(?m)^## ", text[m.end():])
    if not nxt:
        return text.rstrip("\n") + "\n\n" + block + "\n"
    at = m.end() + nxt.start()
    return text[:at].rstrip("\n") + "\n\n" + block + "\n\n" + text[at:]


def patched(text: str, mid: str) -> str:
    calc, eng = calc_block(mid), engines_block(mid)
    if calc:
        if calcjava.MARKED.search(text):
            text = calcjava.MARKED.sub(lambda _: calc, text, count=1)
        elif calcjava.LEGACY_TABLE.search(text):
            text = calcjava.patch(text, mid) if calcjava.load(mid) else calcjava.LEGACY_TABLE.sub(lambda _: calc + "\n", text, count=1)
        else:
            text = _insert(text, calc)
    if eng:
        text = ENG_MARKED.sub(lambda _: eng, text, count=1) if ENG_MARKED.search(text) else _insert(text, eng)
    return text


def module_ids() -> list[str]:
    return sorted(p.name for p in MODULES.iterdir()
                  if (p / "module.yaml").is_file() and (calcjava.load(p.name) or py_functions(p.name) or py_engines(p.name)))


def run(ids: list[str], check: bool) -> int:
    bad = 0
    for mid in ids:
        f = calcjava.provider_file(mid)
        if f is not None and "EXAMPLES" not in f.read_text(encoding="utf-8"):
            continue                                   # a provider that does not yet carry EXAMPLES / WORKED
        for rel in TARGETS:
            p = MODULES / mid / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            new = patched(t, mid)
            if new != t:
                if check:
                    print(f"{mid}: {rel} is out of step with the code (run: python tools/functions_doc.py {mid})")
                    bad += 1
                else:
                    p.write_text(new, encoding="utf-8")
                    print(f"{mid}: wrote {rel}")
    return bad


def main(argv: list[str]) -> int:
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    ids = [a for a in argv if not a.startswith("--")] or module_ids()
    return 1 if run(ids, "--check" in argv) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
