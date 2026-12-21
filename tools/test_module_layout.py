# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The layout guard of the module folder standard (docs/MODULE_STANDARD.md): rules L01 to L14 over what git tracks (and what is not ignored).

The rules are in tools/module-standard.yaml; tools/module-standard-allowances.yaml is empty: no module may fail a rule.

    python tools/test_module_layout.py --report      # the table module x rule, with totals
    python tools/test_module_layout.py --fix-plan    # the git mv / delete commands; changes nothing
    pytest tools/test_module_layout.py               # one test per module and rule (ids such as aml-L03)

Set DRISHTI_MODULE_LAYOUT to the kernel's module-layout.yaml to also check that the standard's top names are inside it (L02).
"""
from __future__ import annotations

import fnmatch
import gzip
import json
import os
import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import calcjava  # noqa: E402
import modlib  # noqa: E402

REPO, MODULES = modlib.REPO, modlib.MODULES
RULES_FILE = Path(__file__).resolve().parent / "module-standard.yaml"
ALLOW_FILE = Path(__file__).resolve().parent / "module-standard-allowances.yaml"
RULE_IDS = [f"L{n:02d}" for n in range(1, 15)]


def _yaml(p: Path):
    try:
        return yaml.safe_load(p.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return None


@lru_cache(maxsize=1)
def rules() -> dict:
    return _yaml(RULES_FILE)


def allowances() -> dict:
    return _yaml(ALLOW_FILE) or {}


@lru_cache(maxsize=1)
def tracked() -> frozenset[str]:
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "--", "modules"], cwd=REPO, capture_output=True, text=True, check=True).stdout
    return frozenset(f for f in out.splitlines() if (REPO / f).is_file())


def files_of(mid: str) -> list[str]:
    pre = f"modules/{mid}/"
    return sorted(f[len(pre):] for f in tracked() if f.startswith(pre))


def module_ids() -> list[str]:
    return sorted({f.split("/")[1] for f in tracked() if f.count("/") >= 2})


class P(tuple):
    """(rule, path, message, fix)"""


def fmt(s: str, mid: str, dom: str = "") -> str:
    return s.format(id=mid, code=modlib.code(mid), camel=modlib.camel(mid), domain=dom)


def check(mid: str) -> list[P]:
    R, out = rules(), []
    base = MODULES / mid
    fl = files_of(mid)
    fs = set(fl)
    tops = {f.split("/")[0] for f in fl}
    man = _yaml(base / "module.yaml") if "module.yaml" in fs else None

    def add(rule, path, msg, fix=""):
        out.append(P((rule, f"modules/{mid}/{path}" if path else f"modules/{mid}", msg, fix)))

    if man is None:
        add("L04", "module.yaml", "no readable module.yaml")
        man = {}
    dom = str(man.get("domain", ""))
    ver = str(man.get("version", ""))
    mod_id = str(man.get("id", ""))
    ids = R["ids"]
    pat = ids["pattern"] if ids["underscores-only"] else ids["pattern-until-rename"]
    code = modlib.code(mid)
    py = mid.endswith(ids["python-suffix"]) or mid.endswith("-py")
    has_java, has_py = "java" in tops, "python" in tops

    # L01
    if not re.match(pat, mid):
        add("L01", "", f"the id does not match {pat}", "rename the module")
    if mod_id != mid:
        add("L01", "module.yaml", f"id {mod_id!r} differs from the folder name {mid!r}", f"set id: {mid}")
    if ids["underscores-only"] and "-" in mid:
        add("L01", "", "a hyphen in the id")
    # L02
    T = R["top"]
    allowed = set(T["always"]) | set(T["java"]) | set(T["python"]) | set(T["when-it-has-the-part"])
    for t in sorted(tops - allowed - set(T["forbidden"])):
        add("L02", t, "not a top name of the standard", f"move or delete {t}")
    layout = os.environ.get("DRISHTI_MODULE_LAYOUT")
    if layout and Path(layout).is_file() and mid == module_ids()[0]:
        k = _yaml(Path(layout)) or {}
        kernel = set(k.get("content", [])) | set(k.get("build", []))
        for t in sorted(allowed - kernel):
            add("L02", "", f"top name {t} of the standard is not in the kernel's module-layout.yaml")
    # L03
    for t in sorted(tops & set(T["forbidden"])):
        fix = {"calc": "move calc rows into functions.yaml calc:", "genui": "move tools into functions.yaml tools:"}.get(t, "delete or move")
        add("L03", t, "not in the module layout (the packer drops it)", fix)
    for f in fl:
        parts = f.split("/")
        for g in T["forbidden-tracked"]:
            if fnmatch.fnmatch(parts[-1], g) or g in parts[:-1]:
                add("L03", f, f"tracked {g}", "delete")
                break
    # L04
    RQ = R["required"]
    free = modlib.pom_free(base)                                    # engines.python and no java/: no Maven build, no pom
    need = [n for n in RQ["files"] if not (free and n == "pom.xml")] + [fmt(x, mid, dom) for x in RQ["per-id"]] + [fmt(x, mid, dom) for x in RQ["per-domain"]]
    for n in need:
        if n not in fs:
            add("L04", n, "required file is missing")
    pp = (man.get("console") or {}).get("pivot-presets")
    if pp and pp not in fs:
        add("L04", pp, "named by module.yaml console.pivot-presets but missing")
    # L05
    if has_java and has_py:
        add("L05", "", "both java/ and python/")
    if py and not has_py:
        add("L05", "python", "a _py id has no python/")
    if has_py and not py:
        add("L05", "python", "python/ in a module whose id does not end in _py")
    if py and has_java:
        add("L05", "java", "a _py id has java/")
    cat = next((r for r in (_yaml(REPO / "catalogue.yaml") or {}).get("modules", []) if r.get("id") == mid), None)
    if cat is None:
        add("L05", "", "no row in catalogue.yaml")
    elif py != (cat.get("language") == "python"):
        add("L05", "", "the catalogue row's language: disagrees with the id")
    # L06
    if has_java:
        J = R["java"]
        jtop = {f.split("/")[1] for f in fl if f.startswith("java/") and f.count("/") >= 2}
        if jtop != {mid}:
            add("L06", "java", f"java/ must hold exactly java/{mid}/ (found {sorted(jtop)})")
        if f"java/{mid}/pom.xml" not in fs:
            add("L06", f"java/{mid}/pom.xml", "missing")
        pk = fmt(J["package"], mid).replace(".", "/")
        main = [f for f in fl if f.startswith(f"java/{mid}/src/main/java/")]
        if not main:
            add("L06", f"java/{mid}/src/main/java", "no main source")
        if main and not all(f.startswith(f"java/{mid}/src/main/java/{pk}/") for f in main):
            add("L06", f"java/{mid}/src/main/java", f"every source must be in package {fmt(J['package'], mid)}")
        for c in J["classes"]:
            if f"java/{mid}/src/main/java/{pk}/{fmt(c, mid)}.java" not in fs:
                add("L06", f"java/{mid}/src/main/java/{pk}/{fmt(c, mid)}.java", "missing")
        if not any(re.search(r"(Functions|Controller|Engine)[A-Za-z]*\.java$", f) for f in main):
            add("L06", f"java/{mid}/src/main/java", "no provider, controller or engine: a module with none is a content module")
        for c in J["tests"]:
            if f"java/{mid}/src/test/java/{pk}/{fmt(c, mid)}.java" not in fs:
                add("L06", f"java/{mid}/src/test/java/{pk}/{fmt(c, mid)}.java", "missing")
        if (man.get("java") or {}).get("jars") != [fmt(J["jar"], mid)]:
            add("L06", "module.yaml", f"java.jars must be [{fmt(J['jar'], mid)}]")
        ent = (man.get("java") or {}).get("entry")
        if ent != f"{fmt(J['package'], mid)}.{modlib.camel(mid)}Module":
            add("L06", "module.yaml", f"java.entry {ent!r} is not {fmt(J['package'], mid)}.{modlib.camel(mid)}Module")
        for h, tmpl in (("main", calcjava.FIGURES), ("test", calcjava.WORKED_CHECK)):
            name = "Figures" if h == "main" else "WorkedCheck"
            p = f"java/{mid}/src/{h}/java/{pk}/{name}.java"
            if p in fs and (base / p).read_text(encoding="utf-8") != calcjava.JAVA_HEADER + calcjava.fill(tmpl, mid):
                add("L06", p, "differs from the template helper", "python tools/calcjava.py scaffold " + mid)
    # L07
    if has_py:
        Y = R["python"]
        pkg = code[:-3] if code.endswith("_py") else code
        for n in Y["required"]:
            if f"python/{pkg}/{n}" not in fs:
                add("L07", f"python/{pkg}/{n}", "missing")
        for n in Y["forbidden"]:
            if any(f == f"python/{n}" or f.startswith(f"python/{n}/") for f in fl):
                add("L07", f"python/{n}", "not allowed (tests are in tests/; a module's Python is declared in the manifest's python: section, not beside it)")
        for f in fl:
            if f.startswith("python/") and re.search(r"\.(so|pyd|dll|dylib)$", f):
                add("L07", f, "native file")
    # L08
    if free and "pom.xml" in fs:
        add("L08", "pom.xml", "a module whose engines are engines.python and that has no java/ has no pom", "python tools/modlib.py")
    elif "pom.xml" in fs:
        want = modlib.module_pom(mid, ver, has_java, (base / "engines" / mid / "pom.xml").is_file())
        if (base / "pom.xml").read_text(encoding="utf-8") != want:
            add("L08", "pom.xml", "differs from the module pom template", "python tools/modlib.py")
    if has_java and f"java/{mid}/pom.xml" in fs and (base / f"java/{mid}/pom.xml").read_text(encoding="utf-8") != modlib.java_pom(mid, ver):
        add("L08", f"java/{mid}/pom.xml", "differs from the Java pom template", "python tools/modlib.py")
    if mid == module_ids()[0]:
        rp = REPO / "pom.xml"
        if not rp.is_file() or rp.read_text(encoding="utf-8") != modlib.root_pom(modlib.sdk_pin(), modlib.pom_ids()):
            out.append(P(("L08", "pom.xml", "the root pom is missing or is not the template for the modules and sdk.pin", "python tools/modlib.py")))
    # L09
    D = R["docs"]
    for f in fl:
        if f.startswith("docs/"):
            top = f.split("/")[1]
            if top not in D["allowed"]:
                add("L09", f, "not a document of the standard", "delete or move")
            elif top == "knowledge" and f not in (f"docs/knowledge/{mid}.md", "docs/knowledge/glossary.yaml"):
                add("L09", f, "knowledge holds only <id>.md and glossary.yaml")
    for rel in ("README.md", "docs/GUIDE.md"):
        if rel in fs:
            t = (base / rel).read_text(encoding="utf-8")
            if not re.search(r"(?m)^" + re.escape(D["commands-heading"]) + r"\s*$", t):
                add("L09", rel, f"no '{D['commands-heading']}' heading")
            elif D["begin"] not in t or D["end"] not in t:
                add("L09", rel, "the COMMANDS section has no generated markers")
    landing = str(man.get("landing", ""))
    if not landing.startswith("home:"):
        add("L09", "module.yaml", "no landing: home:<id>")
    elif f"homes/{landing[5:]}.home.yaml" not in fs:
        add("L09", "module.yaml", f"landing {landing} names no Home file homes/{landing[5:]}.home.yaml")
    # L10
    for f in fl:
        parts = f.split("/")
        if parts[0] == "packs" and len(parts) > 1 and not (parts[1] == mid or parts[1].startswith(mid + "_")):
            add("L10", f, f"a pack folder is packs/{mid}/ (a second pack packs/{mid}_<part>/)")
        elif parts[0] == "lenses" and f != f"lenses/{mid}.yaml":
            add("L10", f, f"the lens is lenses/{mid}.yaml")
        elif parts[0] == "homes" and not (len(parts) == 2 and re.match(re.escape(mid) + r"\.(home|measures|panels)\.yaml$", parts[1])):
            add("L10", f, f"homes are flat: homes/{mid}.home|measures|panels.yaml")
        elif parts[0] == "lakes" and f != f"lakes/{dom}.yaml":
            add("L10", f, f"the lake form is lakes/{dom}.yaml")
        elif parts[0] == "tables" and len(parts) > 2 and parts[1] != dom:
            add("L10", f, f"tables are in tables/{dom}/")
        elif parts[0] == "cli" and f != f"cli/{code}_cli.py":
            add("L10", f, f"the CLI file is cli/{code}_cli.py")
        elif parts[:2] == ["tests", "kit"] and not (len(parts) == 4 and parts[3].endswith(".yaml")):
            add("L10", f, "an engine's kit cases are tests/kit/<engine id>/<case>.yaml")
        elif parts[0] == "tests" and parts[1:2] != ["kit"] and not re.match(fmt(R["names"]["pytest"], mid, dom).replace("{id}", re.escape(mid)), parts[-1]):
            add("L10", f, f"tests are test_{code}_<topic>.py, conftest.py and {mid}.acceptance.yaml")
    # L11
    N = R["names"]
    kinds = {k for v in ((man.get("provides") or {}).get("kinds") or {}).values() for k in (v or [])}
    for f in fl:
        if not f.startswith("data/testdata/"):
            if f.startswith("data/") and f != "data/needs.yaml":
                add("L11", f, "data holds needs.yaml and testdata only")
            continue
        parts = f.split("/")
        m = re.match(N["testdata"], parts[-1])
        if len(parts) != 5 or parts[2] != dom:
            add("L11", f, f"test data is data/testdata/{dom}/<kind>/<kind>.<date>.jsonl.gz")
            continue
        if not m:
            kind = parts[3]
            nm = re.match(r"(\d{4}-\d{2}-\d{2})\.jsonl\.gz$", parts[-1])
            add("L11", f, "no kind in the name", f"-> {kind}.{nm.group(1)}.jsonl.gz" if nm else "rename to <kind>.<date>.jsonl.gz")
            continue
        if m.group("kind") != parts[3] or (kinds and parts[3] not in kinds):
            add("L11", f, "the kind folder, the kind in the name and provides.kinds must agree")
        try:
            with gzip.open(base / f, "rt", encoding="utf-8") as fh:
                n = 0
                for line in fh:
                    if line.strip():
                        json.loads(line)
                        n += 1
            if n >= N["max-rows"]:
                add("L11", f, f"{n} rows (limit {N['max-rows']})")
        except (OSError, ValueError, EOFError) as e:
            add("L11", f, f"not valid gzip JSONL ({e})")
    # L12
    tl = [f for f in fl if f.startswith("tools/")]
    for f in tl:
        nm = f[len("tools/"):]
        if "/" in nm or not any(re.match(p, nm) for p in N["tools"]):
            add("L12", f, "tools are build_content.py, generate_data.py, refresh_<source>.py", "rename, merge into the CLI, or move to the repository's tools/")
    if "tools/build_content.py" not in fs:
        add("L12", "tools/build_content.py", "missing")
    data = str((cat or {}).get("data", ""))
    if "synthetic" in data and "tools/generate_data.py" not in fs:
        add("L12", "tools/generate_data.py", "the data is synthetic: the generator is missing")
    if "public" in data and not any(f.startswith("tools/refresh_") for f in tl):
        add("L12", "tools", "the data is public: a refresh_<source>.py is missing")
    # L13
    cf = _yaml(base / "functions.yaml") if "functions.yaml" in fs else None
    if cf is None:
        if "functions.yaml" in fs:
            add("L13", "functions.yaml", "does not parse")
    else:
        fw = [e["word"] if isinstance(e, dict) else str(e) for e in cf.get("functions") or []]
        mw = [e["word"] if isinstance(e, dict) else str(e) for e in man.get("functions") or [] if not isinstance(man.get("functions"), str)]
        if fw != mw:
            add("L13", "functions.yaml", "its words differ from module.yaml functions:", "make the two lists equal")
        names = set(calcjava.load(mid)) if False else {f["name"] for f in calcjava.load(mid)}
        if not names and has_py:
            import functions_doc
            names = {f["name"] for f in functions_doc.py_functions(mid)}
        for r in cf.get("calc") or []:
            if r.get("name") not in names:
                add("L13", "functions.yaml", f"calc row {r.get('name')} names no code", "python tools/functions_doc.py " + mid)
        eng = (base / "python").rglob("engines.py") if has_py else []
        etext = "".join(p.read_text(encoding="utf-8") for p in eng)
        for r in cf.get("engines") or []:
            if f"class {r.get('name')}" not in etext:
                add("L13", "functions.yaml", f"engine row {r.get('name')} names no class")
        for w in set(fw):
            if w in _all_words().get(mid, set()) and any(w in ws for o, ws in _all_words().items() if o != mid):
                add("L13", "functions.yaml", f"word {w} is also used by another module")
    # L14
    import functions_doc
    import io
    from contextlib import redirect_stdout
    buf = io.StringIO()
    with redirect_stdout(buf):
        bad = functions_doc.run([mid], check=True)
    if bad:
        add("L14", "", "generated function docs are out of step with the code: " + buf.getvalue().strip().replace("\n", "; "), "python tools/functions_doc.py " + mid)
    return out


@lru_cache(maxsize=1)
def _all_words() -> dict:
    res = {}
    for mid in module_ids():
        m = _yaml(MODULES / mid / "module.yaml") or {}
        res[mid] = {e["word"] if isinstance(e, dict) else str(e) for e in m.get("functions") or [] if isinstance(m.get("functions"), list)}
    return res


@lru_cache(maxsize=None)
def problems(mid: str) -> tuple:
    return tuple(check(mid))


def matrix() -> dict:
    return {m: {r: [p for p in problems(m) if p[0] == r] for r in RULE_IDS} for m in module_ids()}


def allowed(mid: str) -> set[str]:
    return set((allowances().get("allow") or {}).get(mid) or [])


def report() -> int:
    mx, al = matrix(), allowances().get("allow") or {}
    print("module".ljust(24) + " ".join(r[1:] for r in RULE_IDS) + "   fail/allowed")
    tot_fail = tot_allow = 0
    for m, row in mx.items():
        cells, f, a = [], 0, 0
        for r in RULE_IDS:
            n = len(row[r])
            if n and r in allowed(m):
                cells.append("a ")
                a += 1
            elif n:
                cells.append("F ")
                f += 1
            else:
                cells.append(". ")
        tot_fail, tot_allow = tot_fail + f, tot_allow + a
        print(m.ljust(24) + " ".join(cells) + f"   {f}/{a}")
    print(f"\nrule x module failing: {tot_fail} not allowed, {tot_allow} allowed; allowance ceiling {allowances().get('ceiling')}")
    return 1 if tot_fail else 0


def fix_plan() -> int:
    for m in module_ids():
        for p in problems(m):
            if p[3]:
                print(f"{p[0]} {p[1]}: {p[2]} -> {p[3]}")
    return 0


def main(argv: list[str]) -> int:
    if "--fix-plan" in argv:
        return fix_plan()
    if "--list" in argv:
        for m in module_ids():
            for p in problems(m):
                print(f"{p[1]}: {p[0]} {p[2]}" + (f" -> {p[3]}" if p[3] else ""))
        return 0
    return report()


# ------------------------------------------------------------------------------------------------------------------ pytest
try:
    import pytest
except ImportError:  # the script runs without pytest
    pytest = None

if pytest is not None:
    @pytest.mark.parametrize("mid,rule", [pytest.param(m, r, id=f"{m}-{r}") for m in module_ids() for r in RULE_IDS])
    def test_rule(mid: str, rule: str) -> None:
        found = [p for p in problems(mid) if p[0] == rule]
        ok = rule in allowed(mid)
        if ok:
            assert found, f"{mid} {rule}: the allowance is no longer needed; remove it from tools/module-standard-allowances.yaml"
        else:
            assert not found, "\n".join(f"{p[1]}: {p[0]} {p[2]}" + (f" -> {p[3]}" if p[3] else "") for p in found)

    def test_allowances_only_shrink() -> None:
        al = allowances()
        n = sum(len(v) for v in (al.get("allow") or {}).values())
        assert n <= int(al.get("ceiling", 0)), f"{n} allowances above the ceiling {al.get('ceiling')}: the list may only shrink"
        assert n == int(al.get("ceiling", 0)) or n < int(al.get("ceiling", 0)), "unreachable"

    def test_allowances_name_real_modules_and_rules() -> None:
        for m, rs in (allowances().get("allow") or {}).items():
            assert m in module_ids() and all(r in RULE_IDS for r in rs), m

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
