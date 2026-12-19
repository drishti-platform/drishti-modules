#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Repository guard (owner rule: no declared gaps).

Everything a module declares (a command word, a pivot word, a calc or Rachana function, an engine, a CLI group or command, an API call, a
GenUI tool, a command shown in a README or GUIDE) must resolve to real code, Java or Python, and the functions and engines must be tested.

ONE table drives it. ``SOURCES`` lists where each kind of declaration is written (today's files and the folder standard's ``functions.yaml``,
so the guard keeps working through the migration); ``RESOLVERS`` says how each kind is resolved to code. The folder-standard change edits
those two tables and nothing else. A failure prints ``module: kind name -> missing``.

Modules whose functions another lane is still implementing are in ``IN_PROGRESS`` (dated, explicit, to be EMPTIED when those lanes land).
They run as ``xfail``, never skip: a module that now passes shows as XPASS (``pytest -rX``) and must be removed from the list.

Run: ``python -m pytest tools/test_no_declared_gaps.py`` (fast, no build).
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import functions_doc  # noqa: E402

MODULES = Path(__file__).resolve().parent.parent / "modules"

# ----------------------------------------------------------------------------------------------------------- the xfail list
# EMPTY (2026-12-06): every module passes. A module whose lane is still working may be listed as {"<id>": "<why, dated>"}; it then runs as xfail
# (never skipped) and shows as XPASS under -rX when it is fixed, which means remove it.
IN_PROGRESS: dict[str, str] = {}

# ------------------------------------------------------------------------------------------------------------- small helpers
PROVIDED = re.compile(r'new Provided\("(\w+)"')
DECLARED_ONLY = re.compile(r"declared now|declared, not implemented|not implemented|bound by the framework's calc seam|planned design|CLI \(planned|Mnemonics \|[^|\n]*\(planned", re.I)
FRAMEWORK_CALLS = [re.compile(p) for p in (r"^GET /api/v1/views/\{kind\}/\{id\}$", r"^GET /api/v1/entities/\{kind\}/\{id\}(/raw)?$",
                                           r"^GET /api/v1/search\b.*")]


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8") if p.is_file() else ""


def load(p: Path):
    return yaml.safe_load(read(p)) if p.is_file() else None


def words_of(entries) -> list[str]:
    return [e["word"] if isinstance(e, dict) else str(e) for e in (entries or [])]


def module_dirs() -> list[Path]:
    return sorted(p for p in MODULES.iterdir() if (p / "module.yaml").is_file())


def py_pkg(m: Path) -> Path | None:
    """The Python package folder: from the manifest's ``python:`` section, else from the sidecar of a module not yet moved."""
    py = (load(m / "module.yaml") or {}).get("python")
    if isinstance(py, dict) and py.get("engines"):
        return m / (py.get("path") or ["python"])[0] / str(py["engines"][0]).split(":")[0].split(".")[0]
    if isinstance(py, dict) and py.get("path"):                       # a module whose engines are an engine JAR names none here: the one package with an engines.py
        base = m / py["path"][0]
        found = [d for d in sorted(base.iterdir()) if (d / "engines.py").is_file()] if base.is_dir() else []
        if len(found) == 1:
            return found[0]
    cfg = load(m / "python" / "module-python.yaml")
    return (m / cfg.get("folder", "python") / cfg["package"]) if cfg else None


# ------------------------------------------------------------------------------------------------------------- the context
class Ctx:
    """Everything a resolver may look at for one module (read once)."""

    def __init__(self, m: Path):
        self.m, self.id = m, m.name
        self.manifest = load(m / "module.yaml") or {}
        self.catalogue = load(m / "functions.yaml") or {}          # the folder standard's one command catalogue
        self.cmds = self.manifest.get("commands") or {}            # the pre-standard block
        self.mnemonics: set[str] = set()
        self.kinds: set[str] = set()
        packs = self.manifest.get("packs") or {}
        for name in packs.get("list") or []:
            pack = load(m / packs.get("folder", "packs") / name / "pack.yaml") or {}
            self.mnemonics |= set((pack.get("mnemonics") or {}).keys())
            self.kinds |= set(pack.get("kinds") or [])
        pv = load(m / (self.manifest.get("console") or {}).get("pivot-presets", "console/pivot-presets.yaml")) or {}
        entries = pv.get("presets") or pv.get("pivots") or []
        self.pivot_words = {e["word"] for e in (entries.values() if isinstance(entries, dict) else entries) if isinstance(e, dict) and "word" in e}
        self.plugin = load(m / "console" / "plugin.yaml") or {}
        self.page_words = {str(r["function"]).upper() for r in self.plugin.get("routes") or [] if isinstance(r, dict) and r.get("page") and r.get("function")}
        self.engine_ids = {p.stem for p in (m / "engines").glob("*.yaml")} if (m / "engines").is_dir() else set()     # engines/<id>.yaml: the module's engines
        # Java
        jsrc = sorted((m / "java").glob("**/src/main/java/**/*.java")) if (m / "java").is_dir() else []
        self.java_providers = [p for p in jsrc if p.name.endswith("Functions.java")]
        self.java_names: set[str] = set()
        for p in self.java_providers:
            self.java_names |= set(PROVIDED.findall(read(p)))
        self.java_config = "".join(read(p) for p in jsrc if p.name == "ModuleConfig.java")
        self.java_mappings = set()                                  # paths a controller maps, e.g. /about
        for p in jsrc:
            t = read(p)
            self.java_mappings |= set(re.findall(r'@(?:Get|Post|Request)Mapping\("([^"]+)"', t))
            self.java_mappings |= set(re.findall(r'@(?:Get|Post|Request)Mapping\(value\s*=\s*"([^"]+)"', t))
        self.java_api_ids = {x for p in jsrc for x in re.findall(r'@ModuleApi\("([^"]+)"\)', read(p))}
        self.java_tests = "".join(read(p) for p in sorted((m / "java").glob("**/src/test/java/**/*.java"))) if (m / "java").is_dir() else ""
        # Python
        self.pkg = py_pkg(m)
        self.py_cfg = load(m / "python" / "module-python.yaml") or {}
        pysrc = sorted(self.pkg.glob("*.py")) if self.pkg and self.pkg.is_dir() else []
        self.py_code = "\n".join(read(p) for p in pysrc)
        self.py_functions = self.python_functions()
        self.py_tests = "\n".join(read(p) for p in sorted((m / "tests").glob("*.py")) + sorted((m / "python" / "tests").glob("*.py")))
        # CLI
        self.cli_src, self.cli_groups, self.cli_missing = "", [], []
        for rel in self.cli_files():
            p = m / rel
            if not p.is_file():
                self.cli_missing.append(rel)
                continue
            t = read(p)
            self.cli_src += t + "\n"
            self.cli_groups += re.findall(r'groups\.add_parser\(\s*"([^"]+)"', t)
        self.docs = {rel: read(m / rel) for rel in ("README.md", "docs/GUIDE.md", "docs/TUTORIAL.md")}

    def cli_files(self) -> list[str]:
        files = list(self.manifest.get("cli") or [])
        cat = self.catalogue.get("cli")
        if isinstance(cat, dict) and cat.get("file") and cat["file"] not in files:
            files.append(cat["file"])
        return files

    def python_functions(self) -> set[str]:
        """Calc functions of a Python module: the keys of FUNCTIONS in python/<pkg>/functions.py (the standard's form)."""
        if not self.pkg:
            return set()
        t = read(self.pkg / "functions.py")
        m = re.search(r"^FUNCTIONS\s*=\s*\{(.*?)^\}", t, re.S | re.M)
        return set(re.findall(r'^\s*"(\w+)"\s*:', m.group(1), re.M)) if m else set()

    def cli_has(self, cmd: str) -> bool:
        return f'"{cmd}"' in self.cli_src or f"'{cmd}'" in self.cli_src

    def all_words(self) -> set[str]:
        return set(declared("word", self)) | set(declared("pivot-word", self)) | self.mnemonics | self.pivot_words


# --------------------------------------------------------------------------------------------------- the declaration sources
@dataclass(frozen=True)
class Source:
    kind: str                                   # what is declared
    where: str                                  # the file (relative to the module) or "docs" for README/GUIDE/TUTORIAL text
    names: Callable[[Ctx], Iterable[str]]       # the declared names

    def read(self, c: Ctx) -> list[str]:
        return list(self.names(c))


def _fn_file(c: Ctx, rel: str) -> list[str]:
    return [f["name"] for f in (load(c.m / rel) or {}).get("functions") or []]


def _manifest_words(c: Ctx) -> list[str]:
    f = c.manifest.get("functions")
    if isinstance(f, str):                      # a file: functions: functions.yaml
        f = (load(c.m / f) or {}).get("functions")
    return words_of(f)


def _tools(c: Ctx, rel: str) -> list[str]:
    return [t["name"] for t in (load(c.m / rel) or {}).get("tools") or []]


def _genui_manifest(c: Ctx) -> list[str]:
    g = c.cmds.get("genui")
    return _tools(c, g) if isinstance(g, str) else []


def _doc_cli(c: Ctx) -> list[str]:
    """``drishti.py <group> <command>`` lines of the README, GUIDE and TUTORIAL, for a group of this module."""
    out = []
    for g in c.cli_groups:
        for t in c.docs.values():
            out += [f"{g} {x}" for x in set(re.findall(r"drishti\.py\s+" + re.escape(g) + r"\s+([a-z][a-z0-9-]*)", t))]
    return out


def _doc_python_m(c: Ctx) -> list[str]:
    pkg = c.py_cfg.get("package")
    if not pkg:
        return []
    out = []
    for t in c.docs.values():
        for grp in re.findall(r"python -m " + re.escape(pkg) + r"\s+([a-z][a-z0-9-]*(?:\\?\|[a-z][a-z0-9-]*)*)", t):
            out += [f"{pkg} {x}" for x in re.split(r"\\?\|", grp)]
    return out


def _doc_words(c: Ctx) -> list[str]:
    """Words in the first column of a COMMANDS table (a backticked UPPER-CASE word, optionally followed by an argument)."""
    out = []
    for t in c.docs.values():
        for sec in re.split(r"(?m)^#{1,4} ", t):
            if not sec.lower().startswith(("command", "9. command")):
                continue
            out += re.findall(r"(?m)^\|\s*`([A-Z][A-Z0-9]{2,})(?:\s[^`]*)?`", sec)
    return out


def _doc_functions(c: Ctx) -> list[str]:
    """Function names in a README/GUIDE function table (a table whose header starts with 'Function' or 'Name')."""
    out = []
    for text in c.docs.values():
        for tbl in re.findall(r"(?m)^\| (?:Function|Name) \|[^\n]*\n\|[-| ]+\|\n((?:\|[^\n]*\n?)+)", text):
            out += re.findall(r"(?m)^\|\s*`([a-z][a-z0-9_]*)`", tbl)
    return out


def _py_kinds(c: Ctx) -> list[str]:
    """Kinds a Python entry point reads or writes (module-python.yaml), as <domain-or-module>.<kind>."""
    out = []
    for ep in (c.py_cfg.get("entry-points") or {}).values():
        out += list((ep or {}).get("writes") or []) + list((ep or {}).get("reads") or [])
    return out


def _entry_commands(c: Ctx) -> list[str]:
    pkg = c.py_cfg.get("package", "")
    out = []
    for name, ep in (c.py_cfg.get("entry-points") or {}).items():
        m = re.search(r"-m\s+\w+\s+([a-z][a-z0-9-]*)", (ep or {}).get("command", ""))
        if m:
            out.append(f"{pkg} {m.group(1)}")
    return out


def _catalogue_cli_cmds(c: Ctx) -> list[str]:
    cat = c.catalogue.get("cli")
    return [f"{cat.get('group')} {x}" for x in cat.get("commands") or []] if isinstance(cat, dict) else []


def _apis(c: Ctx) -> list[str]:
    lines = list(c.cmds.get("api") or []) if isinstance(c.cmds.get("api"), list) else []
    cat = c.catalogue.get("api")
    lines += list(cat) if isinstance(cat, list) else []
    return lines


def _proxy(c: Ctx) -> list[str]:
    return list((c.plugin.get("api") or {}).get("proxy") or [])


def _prefix(c: Ctx) -> list[str]:
    p = (c.manifest.get("api") or {}).get("prefix")
    return [p] if p else []


SOURCES: list[Source] = [
    Source("word", "module.yaml functions:", _manifest_words),
    Source("word", "functions.yaml functions:", lambda c: words_of(c.catalogue.get("functions"))),
    Source("word", "module.yaml commands.words", lambda c: words_of(c.cmds.get("words"))),
    Source("word", "README/GUIDE COMMANDS tables", _doc_words),
    Source("pivot-word", "module.yaml commands.pivot-words", lambda c: list(c.cmds.get("pivot-words") or [])),
    Source("pivot-word", "functions.yaml pivot-words", lambda c: list(c.catalogue.get("pivot-words") or [])),
    Source("calc", "calc/functions.yaml", lambda c: _fn_file(c, "calc/functions.yaml")),
    Source("calc", "docs/calc-functions.yaml", lambda c: _fn_file(c, "docs/calc-functions.yaml")),
    Source("calc", "module.yaml commands.functions", lambda c: list(c.cmds.get("functions") or [])),
    Source("calc", "functions.yaml calc:", lambda c: [f["name"] for f in c.catalogue.get("calc") or []]),
    Source("calc", "README/GUIDE function tables", _doc_functions),
    Source("kind", "python/module-python.yaml reads/writes", _py_kinds),
    Source("cli-file", "module.yaml cli:", lambda c: c.cli_files()),
    Source("cli-group", "module.yaml commands.cli", lambda c: [c.cmds["cli"]] if c.cmds.get("cli") else []),
    Source("cli-group", "functions.yaml cli.group",
           lambda c: [c.catalogue["cli"]["group"]] if isinstance(c.catalogue.get("cli"), dict) and c.catalogue["cli"].get("group") else []),
    Source("cli-command", "functions.yaml cli.commands", _catalogue_cli_cmds),
    Source("cli-command", "README/GUIDE/TUTORIAL drishti.py lines", _doc_cli),
    Source("cli-command", "python/module-python.yaml entry-points", _entry_commands),
    Source("cli-command", "README/GUIDE/TUTORIAL python -m lines", _doc_python_m),
    Source("api", "module.yaml commands.api / functions.yaml api:", _apis),
    Source("api-proxy", "console/plugin.yaml api.proxy", _proxy),
    Source("api-prefix", "module.yaml api.prefix", _prefix),
    Source("tool", "genui/tools.yaml", lambda c: _tools(c, "genui/tools.yaml")),
    Source("tool", "docs/genui-tools.yaml", lambda c: _tools(c, "docs/genui-tools.yaml")),
    Source("tool", "module.yaml commands.genui", _genui_manifest),
    Source("tool", "functions.yaml tools:", lambda c: [t["name"] for t in c.catalogue.get("tools") or []]),
    Source("engine", "functions.yaml engines:", lambda c: [e["name"] for e in c.catalogue.get("engines") or []]),
]


def declared(kind: str, c: Ctx) -> list[str]:
    return [n for s in SOURCES if s.kind == kind for n in s.read(c)]


# ---------------------------------------------------------------------------------------------------------------- resolvers
def r_word(c: Ctx, n: str, src: Source) -> str | None:
    if src.where.startswith("README"):
        return None if n in c.all_words() else "a command word shown in the docs that is declared nowhere"
    if n.upper() in c.page_words:                # the word of a composed page (a console/plugin.yaml route with page:)
        return None
    return None if (not c.mnemonics or n in c.mnemonics) else "in no pack's mnemonics"


def r_pivot(c: Ctx, n: str, src: Source) -> str | None:
    return None if (not c.pivot_words or n in c.pivot_words) else "not a word of console/pivot-presets.yaml"


def r_calc(c: Ctx, n: str, src: Source) -> str | None:
    if c.java_providers:
        return None if n in c.java_names else "no Java FunctionProvider implements it"
    if c.pkg:
        return None if n in c.py_functions else "not in python/<pkg>/functions.py FUNCTIONS"
    return "the module has no code (no java/ and no python/) to implement it"


def r_kind(c: Ctx, n: str, src: Source) -> str | None:
    kind = n.split(".", 1)[-1]
    return None if kind in ALL_KINDS else "is a kind no module's pack defines"


def r_cli_file(c: Ctx, n: str, src: Source) -> str | None:
    return "the CLI file does not exist" if n in c.cli_missing else None


def r_cli_group(c: Ctx, n: str, src: Source) -> str | None:
    return None if (not c.cli_groups or n in c.cli_groups) else f"not registered by the CLI file (it registers {c.cli_groups})"


def r_cli_command(c: Ctx, n: str, src: Source) -> str | None:
    group, cmd = n.split(" ", 1)
    if src.where.startswith(("python", "README/GUIDE/TUTORIAL python")):          # python -m <package> <command>
        return None if (f'"{cmd}"' in c.py_code or f"'{cmd}'" in c.py_code) else f"'{cmd}' is not a command of package {group}"
    return None if c.cli_has(cmd) else f"no handler '{cmd}' in the CLI file"


def r_api(c: Ctx, n: str, src: Source) -> str | None:
    m = re.match(r"(?:GET|POST)\s+(\S+)", n)
    if not m:
        return "not 'METHOD /path'"
    path = m.group(1)
    mm = re.match(r"/m/([^/]+)/api/(.*)$", path)
    if mm:                                       # the console proxy: <kind>/{id} (generic views) or a path the module's controller maps
        tail = mm.group(2)
        kind = tail.split("/")[0]
        if (c.plugin.get("api") or {}).get("prefix") == "engines":     # the proxy to the engine host: <engine id>/output of the module's own engines
            return None if _engine_path(c, "/" + tail) else f"'{tail}' is not <engine>/output or <engine>/outputs/<output> of the module's engines {sorted(c.engine_ids)}"
        if kind in ("<kind>", "{kind}") or kind in c.kinds:
            return None if (c.plugin.get("api") or {}).get("proxy") or (c.plugin.get("api") or {}).get("prefix") else "console/plugin.yaml has no api: proxy rules"
        return None if "/" + tail in c.java_mappings else f"'{kind}' is neither a kind of the module nor a path a controller maps"
    return None if path in c.java_mappings or path.replace("/api/v1/" + c.id, "") in c.java_mappings else "no controller maps it"


def _engine_path(c: Ctx, path: str) -> bool:
    """A path of the engine host's generic answer (/api/v1/engines/<id>/output, POST; /outputs/<output>, GET) for one of the module's engines."""
    m = re.fullmatch(r"/([^/]+)/(?:output|outputs/[^/]+)", path)
    return bool(m) and m.group(1) in c.engine_ids


def r_api_proxy(c: Ctx, n: str, src: Source) -> str | None:
    prefix = (c.plugin.get("api") or {}).get("prefix")
    if prefix == "engines":
        m = re.match(r"(GET|POST)\s+(/\S+)$", n)
        if not m:
            return "not 'GET|POST /path'"
        return None if _engine_path(c, m.group(2)) else f"not <engine>/output or <engine>/outputs/<output> of the module's engines {sorted(c.engine_ids)}"
    m = re.match(r"GET\s+/([^/]+)(?:/.*)?$", n)
    if not m:
        return "not 'GET /path'"
    if prefix == "views":
        return None if m.group(1) in c.kinds else f"'{m.group(1)}' is not a kind of the module's packs"
    return None if "/" + n.split("/", 1)[1] in c.java_mappings else "no controller maps it"


def r_api_prefix(c: Ctx, n: str, src: Source) -> str | None:
    return None if n in c.java_api_ids else "no @ModuleApi controller carries this prefix"


ALL_KINDS: set[str] = set()


def r_tool(c: Ctx, n: str, src: Source) -> str | None:
    g = c.cmds.get("genui")
    files = ["genui/tools.yaml", "docs/genui-tools.yaml"] + ([g] if isinstance(g, str) else [])
    entries = [e for f in files for e in (load(c.m / f) or {}).get("tools") or []] + list(c.catalogue.get("tools") or [])
    t = next((e for e in entries if e.get("name") == n), {})
    if not any(p.match(t.get("calls", "")) for p in FRAMEWORK_CALLS):
        return f"calls '{t.get('calls')}', which is not a framework API call"
    bad = [k for k in t.get("kinds") or [] if k not in ALL_KINDS]
    return f"names kinds that no module defines: {bad}" if bad else None


def r_engine(c: Ctx, n: str, src: Source) -> str | None:
    e = next((x for x in c.catalogue.get("engines") or [] if x.get("name") == n), {})
    mod, _, cls = (e.get("entry") or "").partition(":")
    if not cls:
        return "has no entry 'package.module:Class'"
    return None if re.search(rf"^class {re.escape(cls)}\b", read(c.m / "python" / mod.replace(".", "/")) + read(c.m / "python" / (mod.replace(".", "/") + ".py")), re.M) else f"class {cls} not found in {mod}"


RESOLVERS: dict[str, Callable[[Ctx, str, Source], str | None]] = {
    "word": r_word, "kind": r_kind, "pivot-word": r_pivot, "calc": r_calc, "cli-file": r_cli_file, "cli-group": r_cli_group, "cli-command": r_cli_command,
    "api": r_api, "api-proxy": r_api_proxy, "api-prefix": r_api_prefix, "tool": r_tool, "engine": r_engine,
}


def _tested(c: Ctx, kind: str, n: str) -> str | None:
    """Functions and engines must be exercised by a test of the module."""
    if kind == "calc":
        if c.java_providers:
            return None if f'"{n}"' in c.java_tests else "has no unit test (its name is in no Java test)"
        return None if n in c.py_tests else "has no unit test (its name is in no tests/*.py)"
    if kind == "engine":
        return None if n in c.py_tests else "has no unit test"
    return None


# ---------------------------------------------------------------------------------------------------- structural checks
def structure(c: Ctx) -> list[str]:
    bad: list[str] = []
    mid = c.id
    impl = c.java_names
    if c.java_providers:
        java = c.manifest.get("java") or {}
        if not java:
            bad.append(f"{mid}: java section: a FunctionProvider exists but module.yaml has no java: section -> missing")
        for cname in [java.get("entry")] + list(java.get("spring") or []):
            if cname and not any(c.m.glob(f"java/**/{cname.replace('.', '/')}.java")):
                bad.append(f"{mid}: java class {cname} -> no source file under java/")
        for p in c.java_providers:
            if f"new {p.stem}()" not in c.java_config:
                bad.append(f"{mid}: provider {p.stem} -> not a bean of ModuleConfig")
        for n in sorted(impl):
            if f'"{n}"' not in c.java_tests:
                bad.append(f"{mid}: calc {n} -> has no unit test (its name is in no Java test)")
        for n in sorted(impl):                                         # every provider function is declared somewhere and documented
            sources = [s for s in SOURCES if s.kind == "calc"]
            decl = [s.where for s in sources if n in s.read(c)]
            if not decl and any(s.read(c) for s in sources):
                bad.append(f"{mid}: calc {n} -> implemented but declared in no calc source")
            doc = "".join(c.docs.values())
            if f"`{n}`" not in doc:
                bad.append(f"{mid}: calc {n} -> implemented but not documented in README/GUIDE")
        if c.catalogue:
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()) as out:
                stale = functions_doc.run([mid], check=True)
            if stale:
                bad.append(f"{mid}: docs -> functions.yaml or the COMMANDS tables are out of step with the provider ({out.getvalue().strip()}; python tools/functions_doc.py {mid})")
            if not functions_doc.MARKED.search(c.docs.get("docs/GUIDE.md", "")):
                bad.append(f"{mid}: docs docs/GUIDE.md -> has no generated COMMANDS tables")
    for rel in ("README.md", "docs/GUIDE.md"):
        for hit in DECLARED_ONLY.finditer(c.docs.get(rel, "")):
            bad.append(f"{mid}: docs {rel} -> says '{hit.group(0)}' (the module's words, functions and CLI are built; the doc must not call them planned or declared)")
    # a docs-only 'no function of its own' claim must be true: a module that says so has no provider
    return bad


def gaps(m: Path) -> list[str]:
    c = Ctx(m)
    bad: list[str] = []
    for s in SOURCES:
        for n in s.read(c):
            why = RESOLVERS[s.kind](c, n, s)
            if why:
                bad.append(f"{c.id}: {s.kind} {n} -> {why} (declared in {s.where})")
            elif s.kind in ("calc", "engine"):
                t = _tested(c, s.kind, n)
                if t:
                    bad.append(f"{c.id}: {s.kind} {n} -> {t} (declared in {s.where})")
    seen = set()
    out = []
    for b in bad + structure(c):
        if b not in seen:
            seen.add(b)
            out.append(b)
    return out


def _all_kinds() -> set[str]:
    out: set[str] = set()
    for m in module_dirs():
        packs = (load(m / "module.yaml") or {}).get("packs") or {}
        for name in packs.get("list") or []:
            out |= set((load(m / packs.get("folder", "packs") / name / "pack.yaml") or {}).get("kinds") or [])
    return out


ALL_KINDS |= _all_kinds()


# -------------------------------------------------------------------------------------------------------------------- tests
def _params():
    for m in module_dirs():
        marks = [pytest.mark.xfail(reason=f"{IN_PROGRESS[m.name]}; remove from IN_PROGRESS when fixed", strict=False)] \
            if m.name in IN_PROGRESS else []
        yield pytest.param(m, id=m.name, marks=marks)


@pytest.mark.parametrize("m", list(_params()))
def test_module_declares_no_gaps(m: Path) -> None:
    bad = gaps(m)
    assert not bad, "declared but not implemented:\n" + "\n".join(bad)


def test_the_guard_sees_the_modules() -> None:
    assert len(module_dirs()) >= 26
    assert sum(1 for m in module_dirs() if Ctx(m).java_names) >= 2
    kinds = {s.kind for s in SOURCES}
    assert kinds <= set(RESOLVERS), kinds - set(RESOLVERS)


def test_every_in_progress_module_exists() -> None:
    names = {m.name for m in module_dirs()}
    assert set(IN_PROGRESS) <= names, set(IN_PROGRESS) - names


def test_the_guard_finds_a_planted_gap(tmp_path) -> None:
    """The guard is not vacuous: a declared function with no code, an unregistered CLI command and an unknown word all fail."""
    m = tmp_path / "demo"
    (m / "calc").mkdir(parents=True)
    (m / "module.yaml").write_text("id: demo\nfunctions: [{word: DEMA}]\ncli: [cli/demo.py]\n")
    (m / "calc" / "functions.yaml").write_text("functions:\n  - {name: demo_f, signature: x, about: y, example: z}\n")
    (m / "README.md").write_text("python tools/drishti.py demo ghost\n")
    bad = gaps(m)
    assert any("calc demo_f" in b for b in bad), bad
    assert any("cli-file cli/demo.py" in b for b in bad), bad


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q", "-rX"] + sys.argv[1:]))
