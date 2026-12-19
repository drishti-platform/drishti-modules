#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The shared command-catalogue generator: each module's ``functions.yaml`` (calc and engines rows) and the generated part of the COMMANDS section of its
README and GUIDE, both written from the ONE source, the code.

Sources (read without running anything):

* Java: ``java/<id>/src/main/java/**/<Cls>Functions.java``: the ``Provided`` entries (name, arguments, description), ``EXAMPLES`` and ``WORKED``
  (the reading is ``calcjava.load``, which the Java lanes already use);
* Python calc functions: ``python/<pkg>/functions.py``: ``FUNCTIONS`` (name -> function; the signature is the ``def``, the description the first
  docstring line), ``EXAMPLES`` (name -> expression) and ``WORKED`` (``name(arguments) = result`` lines, run by ``tests/test_<id>_functions.py``);
* Python engines: ``python/<pkg>/engines.py``: the classes of ``ENGINES``; each carries ``kind``, ``word``, ``reads`` and ``worked`` (``name(arguments) = result``) as literals and its first
  docstring line as the description.

Output: the ``calc:`` and ``engines:`` sections of ``functions.yaml`` (``rows(<id>)``; the other sections are authored and kept), and, between
``<!-- commands:begin ... -->`` and ``<!-- commands:end -->`` under the ``## COMMANDS`` heading, the tables drawn from ``functions.yaml``.

    python tools/functions_doc.py                 # write every module that has code (README.md and docs/GUIDE.md)
    python tools/functions_doc.py <id>...         # only these
    python tools/functions_doc.py --check         # compare only; exit 1 on a difference (tools/test_functions_doc.py runs this)

How another module adopts it: give the code its ``EXAMPLES`` and ``WORKED`` (Java: constants of ``<Cls>Functions``; Python: ``functions.py``),
put the two markers under ``## COMMANDS`` in the README and the GUIDE, run the tool, and add a test that
runs every WORKED line (Java: ``<Cls>FunctionsDocsTest`` and ``WorkedCheck`` from ``calcjava.py scaffold``; Python: see
``energy_analytics_py/tests``). ``--check`` then fails whenever code and docs differ.
"""
from __future__ import annotations

import ast
import json
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calcjava  # noqa: E402

MODULES = calcjava.MODULES
BEGIN = "<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->"
END = "<!-- commands:end -->"
MARKED = re.compile(re.escape(BEGIN.split(" (")[0]) + r".*?" + re.escape(END), re.S)
HEADING = "## COMMANDS"
TARGETS = ("README.md", "docs/GUIDE.md")
HEADER = """# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

# The command catalogue of this module (docs/MODULE_STANDARD.md, section 4). The calc: and engines: sections are GENERATED from the code
# (python tools/functions_doc.py <id>) and never edited; the other sections are authored.
"""
SECTIONS = ("functions", "pivot-words", "cli", "api", "calc", "engines", "tools")


# ----------------------------------------------------------------------------------------------------------- readers
def py_package(mid: str) -> Path | None:
    """The module's Python package folder: from the manifest's ``python:`` section (the first engine's package under the first ``path`` folder, or, with no
    ``engines:`` listed, the one package of that folder that has an ``engines.py``), else from the sidecar ``python/module-python.yaml`` of a module not yet moved."""
    manifest = MODULES / mid / "module.yaml"
    m = (yaml.safe_load(manifest.read_text(encoding="utf-8")) if manifest.is_file() else None) or {}
    py = m.get("python")
    if isinstance(py, dict) and py.get("engines"):
        folder = (py.get("path") or ["python"])[0]
        return MODULES / mid / folder / str(py["engines"][0]).split(":")[0].split(".")[0]
    if isinstance(py, dict) and py.get("path"):          # a module whose engines run on the engine host (an engine JAR) names none in the manifest
        base = MODULES / mid / py["path"][0]
        found = [d for d in sorted(base.iterdir()) if (d / "engines.py").is_file()] if base.is_dir() else []
        if len(found) == 1:
            return found[0]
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
                    "reads": attrs.get("reads") or [], "worked": attrs.get("worked") or "", "about": (ast.get_docstring(c) or "").split("\n\n")[0].replace("\n", " ").strip()})
    return out


def rows(mid: str) -> dict:
    """What the folder standard's ``functions.yaml`` ``calc:`` and ``engines:`` sections hold, from the code."""
    calc = calcjava.load(mid) or py_functions(mid)
    return {"calc": [{"name": f["name"], "signature": f"{f['name']}({f['args']})", "about": f["about"], "example": f["example"],
                      "worked": (f["worked"] or [""])[0]} for f in calc],
            "engines": [{k: e[k] for k in ("name", "entry", "kind", "word", "reads", "worked", "about")} for e in py_engines(mid)]}


# ----------------------------------------------------------------------------------------------------- the catalogue file
def _flow(v) -> str:
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}: {_flow(x)}" for k, x in v.items()) + "}"
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(_flow(x) for x in v) + "]"
    if isinstance(v, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.-]*", v) and v not in ("true", "false", "null", "yes", "no"):
        return v
    return json.dumps(v, ensure_ascii=False)


def render(doc: dict) -> str:
    """The text of a functions.yaml: fixed section order, one flow-style row per line."""
    out = [HEADER, "format: 1"]
    for s in SECTIONS:
        v = doc.get(s)
        if not v:
            continue
        if isinstance(v, dict):
            out.append(f"{s}: {_flow(v)}")
        elif s == "pivot-words":
            out.append(f"{s}: {_flow(v)}")
        else:
            out.append(f"{s}:")
            out += [f"  - {_flow(r)}" for r in v]
    return "\n".join(out) + "\n"


def catalogue(mid: str) -> dict:
    p = MODULES / mid / "functions.yaml"
    return (yaml.safe_load(p.read_text(encoding="utf-8")) or {}) if p.is_file() else {}


def _class_of(mid: str) -> str:
    f = calcjava.provider_file(mid)
    return f"java:com.ash.drishtiplatform.modules.{calcjava.pkg(mid)}.{f.stem}" if f else f"python:{mid}"


def sync(mid: str, authored: dict | None = None, check: bool = False) -> bool:
    """Writes functions.yaml (the authored sections, then calc and engines from the code); True when the file changed (check: would change)."""
    doc = dict(authored if authored is not None else catalogue(mid))
    r = rows(mid)
    impl = _class_of(mid)
    doc["calc"] = [{**c, "implemented-by": impl} for c in r["calc"]]
    doc["engines"] = r["engines"]
    text = render(doc)
    p = MODULES / mid / "functions.yaml"
    old = p.read_text(encoding="utf-8") if p.is_file() else None
    if old == text:
        return False
    if not check:
        p.write_text(text, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------------------------------------- tables
def _calc_table(doc: dict) -> list[str]:
    if not doc.get("calc"):
        return []
    t = ["| Function | Arguments | What it does | Example | Worked value |", "|---|---|---|---|---|"]
    for c in doc["calc"]:
        args = c["signature"][c["signature"].index("(") + 1:-1]
        t.append(f"| `{c['name']}` | `{args}` | {c['about']} | `{c['example']}` | " + (f"`{c['worked']}`" if c.get("worked") else "") + " |")
    return t


def _engines_table(doc: dict) -> list[str]:
    if not doc.get("engines"):
        return []
    t = ["| Engine | Word | Kind it writes | Reads | What it does | Worked example |", "|---|---|---|---|---|---|"]
    for e in doc["engines"]:
        t.append(f"| `{e['name']}` | `{e.get('word')}` | `{e.get('kind')}` | {', '.join('`' + r + '`' for r in e.get('reads') or [])} | {e['about']} | " + (f"`{e['worked']}`" if e.get("worked") else "") + " |")
    return t


def _tools_table(doc: dict) -> list[str]:
    if not doc.get("tools"):
        return []
    t = ["| Tool | What | Kinds |", "|---|---|---|"]
    for x in doc["tools"]:
        t.append(f"| `{x['name']}` | {x['about']} | " + ", ".join(f"`{k}`" for k in x.get("kinds") or []) + " |")
    return t


def _surface(mid: str, doc: dict) -> list[str]:
    words = [w["word"] if isinstance(w, dict) else w for w in doc.get("functions") or []]
    cli = doc.get("cli") or {}
    s = ["| Surface | What |", "|---|---|"]
    if words:
        s.append("| Command-bar words | " + ", ".join(f"`{w}`" for w in words) + " |")
    if doc.get("pivot-words"):
        s.append("| Pivot words | " + ", ".join(f"`{w}`" for w in doc["pivot-words"]) + " |")
    if cli:
        s.append(f"| CLI group | `python tools/drishti.py {cli.get('group')} <command>`: " + ", ".join(f"`{c}`" for c in cli.get("commands") or []) + " |")
    for a in doc.get("api") or []:
        s.append(f"| API | `{a}` |")
    if doc.get("calc"):
        s.append("| Calc functions | " + ", ".join(f"`{c['name']}`" for c in doc["calc"]) + " |")
    if doc.get("engines"):
        s.append("| Engines | " + ", ".join(f"`{e['name']}`" for e in doc["engines"]) + " |")
    if doc.get("tools"):
        s.append("| GenUI / MCP tools | " + ", ".join(f"`{x['name']}`" for x in doc["tools"]) + " |")
    return s


def block(mid: str, rel: str) -> str:
    """The generated part of the COMMANDS section: README gets the surface table and the tables, GUIDE the function and engine tables."""
    doc = catalogue(mid)
    parts = []
    if rel == "README.md":
        parts.append(_surface(mid, doc))
    parts += [_calc_table(doc), _engines_table(doc)]
    if rel == "README.md":
        parts.append(_tools_table(doc))
    elif not any(parts):
        parts.append(["This module has no calc functions and no engines of its own."])
    return BEGIN + "\n\n" + "\n\n".join("\n".join(p) for p in parts if p) + "\n\n" + END


def patched(text: str, mid: str, rel: str) -> str | None:
    """The text with the block between the markers replaced; None when the text has no markers."""
    if not MARKED.search(text):
        return None
    new = block(mid, rel)
    return MARKED.sub(lambda _: new, text, count=1)


def module_ids() -> list[str]:
    return sorted(p.name for p in MODULES.iterdir() if (p / "module.yaml").is_file())


def run(ids: list[str], check: bool) -> int:
    bad = 0
    for mid in ids:
        if not (MODULES / mid / "functions.yaml").is_file():
            continue                                   # not yet on the standard (the layout guard says so)
        if sync(mid, check=check):
            print(f"{mid}: functions.yaml is out of step with the code (run: python tools/functions_doc.py {mid})" if check else f"{mid}: wrote functions.yaml")
            bad += 1 if check else 0
        for rel in TARGETS:
            p = MODULES / mid / rel
            if not p.is_file():
                continue
            t = p.read_text(encoding="utf-8")
            new = patched(t, mid, rel)
            if new is not None and new != t:
                if check:
                    print(f"{mid}: {rel} is out of step with functions.yaml (run: python tools/functions_doc.py {mid})")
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
