#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Builds and conformance-checks modules (validate, pack, C1 to C18) in a staged copy of the repository, in dependency order. First, every link of
a page Help shows of the module stays in its package (guide_links): a link to a repository file outside the module is a dead link in Help.

    python tools/conformance.py --home <Drishti home> [--m2 <maven repository>] [module ...]     # no module: all of them

Run it through the machine's heavy-job gate; it never writes the repository (the copy is in a temporary folder, ``--keep`` leaves it).
A module with a hard ``requires:`` is checked with the required package beside it: the packages of the modules it requires are put in its ``target/dmod`` folder
(the framework offers the packages beside the checked one), so the module loads in the runtime of C11, C13 and C14 together with what it needs. Optional
requirements are not installed, as in the framework's check. Exit code 0 only when every module passed.

``--doors`` also opens every door of each module that passed (``drishti.py doors``: landing, Home, View as, lens, menus, words, playgrounds) on the kit's one
running server: the modules folder is put back as it was given (so one module's packs never meet another's), the module and what it requires are installed into
it, each one's test data is loaded into its lake (``drishti.py <module> build``), the stack is restarted, and any red door fails the module. It needs
``--settings`` (the kit stack's .ini), ``--modules-home`` (its modules folder), ``--data-dir`` (its data folder) and DRISHTI_TOKEN_SECRET. A kit stack, never
a live one: its modules and data folders are written."""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent


def requires(module: Path) -> list[str]:
    doc = yaml.safe_load((module / "module.yaml").read_text(encoding="utf-8")) or {}
    return [k for k in (doc.get("requires") or {}) if k != "optional"]


LINK = re.compile(r"(?<!\!)\[[^\]\n]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|!\[[^\]\n]*\]\(([^)\s]+)\)|<img\b[^>]*\bsrc=\"([^\"]+)\"")


def help_pages(module: Path) -> list[Path]:
    """The pages Help shows of a module, as places in its package: help.yaml's pages, the manifest's guides, tutorials and readme."""
    docs = (yaml.safe_load((module / "module.yaml").read_text(encoding="utf-8")) or {}).get("docs") or {}
    pages = {(module / docs["readme"]).resolve()} if docs.get("readme") else set()
    if docs.get("help") and (module / docs["help"]).is_file():
        help_file = module / docs["help"]
        for section in (yaml.safe_load(help_file.read_text(encoding="utf-8")) or {}).get("sections") or []:
            pages.update((help_file.parent / p["file"]).resolve() for p in section.get("pages") or [] if p.get("file"))
    for key in ("guides", "tutorials"):
        pages.update((module / g).resolve() for g in docs.get(key) or [])
    return sorted(p for p in pages if p.suffix == ".md")


def guide_links(module: Path) -> list[str]:
    """Every link of a page Help shows that leaves the module's package (a dead link in Help): a guide links only to files of its own package
    (content.yaml's copies included, read where the package puts them) or to a Help address (/help/<slug>)."""
    root = module.resolve()
    spec = yaml.safe_load((module / "content.yaml").read_text(encoding="utf-8")) or {} if (module / "content.yaml").is_file() else {}
    copied = {(module / c["to"]).resolve(): (module / c["from"]).resolve() for c in spec.get("copy") or []}
    bad = []
    for page in help_pages(module):
        source = copied.get(page, page)
        shown = page.relative_to(root)
        if not source.is_file():
            bad.append(f"{shown}: the page the module names is not there")
            continue
        text = re.sub(r"(?s)```.*?```", "", source.read_text(encoding="utf-8"))
        for m in LINK.finditer(text):
            t = m.group(1) or m.group(2) or m.group(3)
            if re.match(r"[a-z][a-z0-9+.-]*:", t) or t.startswith(("#", "/help/")):
                continue
            dest = (page.parent / t.partition("#")[0]).resolve()
            if not dest.is_relative_to(root):
                bad.append(f"{shown}: {t} leaves the module")
            elif not (dest.is_file() or dest in copied):
                bad.append(f"{shown}: {t} names no file of the package")
    return bad


def order(ids: list[str], all_ids: set[str]) -> list[str]:
    """The modules in dependency order (a module's hard requirements first; requirements outside the repository are not ours to build)."""
    out: list[str] = []

    def visit(i: str, trail: tuple = ()) -> None:
        if i in out or i in trail:
            return
        for r in requires(REPO / "modules" / i):
            if r in all_ids:
                visit(r, trail + (i,))
        out.append(i)
    for i in ids:
        visit(i)
    return out


def server_version(home: Path) -> list[str]:
    """``-Ddrishti.server.version=<the version of the home's server jar>``: a module's own engine project packs with that jar and has no Drishti parent
    that names it (a module with the parent gets the same version from it); nothing when the home has no versioned jar, or more than one."""
    jars = sorted((home / "lib").glob("drishti-server-*-exec.jar"))
    return [f"-Ddrishti.server.version={jars[0].name[len('drishti-server-'):-len('-exec.jar')]}"] if len(jars) == 1 else []


def packing_project(module: Path) -> Path:
    """The project of a module that packs it: the Java project of a Java module, the engine project of a module with its own engines (engines/<id>/pom.xml),
    else the module (an all-Python module has no pom: the server's own pack and verify commands check it). The package goes to its ``target/dmod``, and the framework offers the packages beside it to the checked module."""
    for own in (module / "java" / module.name, module / "engines" / module.name):
        if (own / "pom.xml").is_file():
            return own
    return module


def server_jar(home: Path) -> Path:
    """The home's server jar: the versioned one; the plain ``drishti-server-exec.jar`` alias, which a build writes beside it, only when it is the only jar."""
    lib = home / "lib"
    jars = sorted(lib.glob("drishti-server-*-exec.jar")) or sorted(lib.glob("drishti-server-exec.jar"))
    if len(jars) != 1:
        raise SystemExit(f"{home / 'lib'} must hold one drishti-server exec jar (found {len(jars)})")
    return jars[0]


def server_checks(home: Path, folder: Path, out: Path, required: list[Path], env: dict) -> str:
    """Packs an all-Python module with the server's own command and runs the package rules and the conformance checks on the package: the same two
    steps a module's pom runs, with no Maven and no compiler."""
    java = [str(Path(env["JAVA_HOME"]) / "bin" / "java"), "-jar", str(server_jar(home)), "module"]
    out.mkdir(parents=True, exist_ok=True)
    packed = subprocess.run([*java, "pack", str(folder), "--out", str(out)], env=env, capture_output=True, text=True, check=False)
    text = packed.stdout + packed.stderr
    mine = sorted(out.glob(f"{folder.name}-*.dmod"))
    if packed.returncode != 0 or not mine:
        return text + "\nrefused: the module did not pack"
    withs = [x for p in required for x in ("--with", str(p))]
    done = subprocess.run([*java, "verify", str(mine[-1]), "--conformance", *withs], env=env, capture_output=True, text=True, check=False)
    return text + done.stdout + done.stderr + ("" if done.returncode == 0 else "\nrefused: the checks failed")


def load_command(cli: list[str], module: str, data_dir: Path) -> list[str] | None:
    """The command that loads a module's committed test data into its own lake, or None (no ``build`` command, or no lake of its own). The lake is given as
    its folder, <data folder>/delta/<lake>, where the server reads a module's lake: ``lake build`` knows no module's lake by its name."""
    folder = REPO / "modules" / module
    source = "".join(f.read_text(encoding="utf-8") for f in sorted((folder / "cli").glob("*.py")))
    lakes = sorted((folder / "lakes").glob("*.yaml"))
    if 'add_parser("build"' not in source or not lakes:
        return None
    name = yaml.safe_load(lakes[0].read_text(encoding="utf-8"))["lake"]
    data = ["--data", str(folder / "data" / "testdata")] if 'add_argument("--data"' in source else []    # such a loader reads no data out of a package
    return [*cli, module, "build", "--lake", str(data_dir / "delta" / name), *data]


def restore(folder: Path, kept: Path) -> None:
    """The kit's modules folder as it was before the first module: what was installed since is removed, what was changed is put back."""
    for f in folder.iterdir():
        if not (kept / f.name).exists():
            shutil.rmtree(f) if f.is_dir() else f.unlink()
    shutil.copytree(kept, folder, dirs_exist_ok=True)


def doors(a, home: Path, module: str, packages: list[Path], stage: Path, env: dict, needed: list[str] = ()) -> tuple[bool, str]:
    """Installs the module's packages into the kit server's modules folder, loads their test data, restarts the stack and opens every door;
    (passed, what was red)."""
    staged = stage / "doors" / module
    staged.mkdir(parents=True, exist_ok=True)
    for p in packages:
        shutil.copy2(p, staged / p.name)
    cli = [sys.executable, str(home / "tools" / "drishti.py"), "--settings", str(Path(a.settings).resolve())]
    table = stage / f"doors-{module}.json"
    loads = [(f"load {m}", load_command(cli, m, Path(a.data_dir).resolve())) for m in needed]
    steps = [("stop", [*cli, "stop", "all"]),
             ("restore", None),
             ("install", [str(Path(env["JAVA_HOME"]) / "bin" / "java"), "-jar", str(server_jar(home)), "module", "install", str(staged), "--into", a.modules_home]),
             *[(name, command) for name, command in loads if command],
             ("start", [*cli, "start", "all", "--background"]),
             ("doors", [*cli, "doors", "--console", a.console, "--server", a.server, "--json", str(table)])]
    for name, command in steps:
        if name == "restore":
            if (stage / "modules-as-given").is_dir():
                restore(Path(a.modules_home), stage / "modules-as-given")
            continue
        # a module with a loader of its own writes Delta with delta-rs: the Java loader would need the Lake product's class path, which a kit does not have
        at = {**env, "LAKE_ENGINE": env.get("LAKE_ENGINE") or "python"} if name.startswith("load ") else env
        done = subprocess.run(command, env=at, capture_output=True, text=True, check=False)
        if done.returncode != 0 and name != "stop":                  # nothing to stop before the first module
            lines = (done.stdout + done.stderr).splitlines()
            red = [line for line in lines if line.startswith("[RED]")]
            return False, f"{name} exit {done.returncode}\n" + "\n".join(red or lines[-20:])
    return (True, "") if table.is_file() else (False, "the doors check wrote no table")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("modules", nargs="*")
    ap.add_argument("--home", required=True, help="a Drishti home with lib/ and sdk/ (python tools/drishti.py build sdk)")
    ap.add_argument("--m2", help="the Maven repository folder (maven.repo.local)")
    ap.add_argument("--java-home", default=os.environ.get("JAVA_HOME", "/usr/lib/jvm/java-25-openjdk-amd64"))
    ap.add_argument("--keep", action="store_true", help="keep the staged copy and print where it is")
    ap.add_argument("--doors", action="store_true", help="also open every door of each module on the kit's running server")
    ap.add_argument("--settings", help="--doors: the kit stack's settings file")
    ap.add_argument("--modules-home", help="--doors: the kit server's modules folder (drishti.modules.home of --settings)")
    ap.add_argument("--data-dir", help="--doors: the kit stack's data folder (drishti.data.dir of --settings); the modules' test data is loaded under it")
    ap.add_argument("--console", default="http://127.0.0.1:17480", help="--doors: the kit console")
    ap.add_argument("--server", default="http://127.0.0.1:18480", help="--doors: the kit server")
    a = ap.parse_args(argv)
    if a.doors and not (a.settings and a.modules_home and a.data_dir and os.environ.get("DRISHTI_TOKEN_SECRET")):
        print("--doors needs --settings, --modules-home, --data-dir and DRISHTI_TOKEN_SECRET (without it only the administrator's doors are opened)", file=sys.stderr)
        return 2
    home = Path(a.home).resolve()
    all_ids = {p.name for p in (REPO / "modules").iterdir() if (p / "module.yaml").is_file()}
    wanted = a.modules or sorted(all_ids)
    unknown = [m for m in wanted if m not in all_ids]
    if unknown:
        print(f"no such module: {', '.join(unknown)}", file=sys.stderr)
        return 2
    chain = order(wanted, all_ids)
    env = dict(os.environ, JAVA_HOME=a.java_home, DRISHTI_HOME=str(home), PATH=f"{a.java_home}/bin:{os.environ['PATH']}")
    if a.m2:
        env["MAVEN_OPTS"] = f"-Dmaven.repo.local={a.m2}"
    stage = Path(tempfile.mkdtemp(prefix="drishti-conformance-"))
    (stage / "modules").mkdir()
    shutil.copy2(REPO / "pom.xml", stage / "pom.xml")
    if a.doors:
        shutil.copytree(a.modules_home, stage / "modules-as-given")
    ignore = shutil.ignore_patterns("__pycache__", "target")
    for m in chain:
        shutil.copytree(REPO / "modules" / m, stage / "modules" / m, ignore=ignore)
    packages: dict[str, Path] = {}
    failed: list[str] = []
    checked: list[str] = []                                              # the modules whose doors were opened
    for m in chain:
        folder = stage / "modules" / m
        links = guide_links(REPO / "modules" / m)
        if links:
            print(f"{m}: FAILED (a Help page links out of the module)\n" + "\n".join(links))
            failed.append(m)
            continue
        build = packing_project(folder)
        for r in requires(REPO / "modules" / m):
            if r in packages:
                (build / "target" / "dmod").mkdir(parents=True, exist_ok=True)
                shutil.copy2(packages[r], build / "target" / "dmod" / packages[r].name)
        if not (folder / "pom.xml").is_file():                          # an all-Python module (engines.python, no java/): no Maven step, the server's own commands
            text = server_checks(home, folder, build / "target" / "dmod", [packages[r] for r in requires(REPO / "modules" / m) if r in packages], env)
            checks = re.findall(r"^(C\d+ .*: (?:passed|failed).*)$", text, re.M)
            ok = "conformance checks passed" in text and "refused" not in text
        else:
            done = subprocess.run(["mvn", "-B", "-ntp", "-T", "1", "-s", str(home / "sdk" / "settings.xml"), "-f", "pom.xml", "verify",
                                   f"-Ddrishti.home={home}", *server_version(home)], cwd=folder, env=env, capture_output=True, text=True, check=False)
            text = done.stdout + done.stderr
            checks = re.findall(r"^(?:\[INFO\] )?(C\d+ .*: (?:passed|failed).*)$", text, re.M)
            ok = done.returncode == 0 and "BUILD SUCCESS" in text
        print(f"{m}: {'passed' if ok else 'FAILED'} ({len([c for c in checks if 'passed' in c])} checks passed)")
        if not ok:
            failed.append(m)
            print("\n".join(l for l in text.splitlines() if re.search(r"ERROR|refused|failed|C\d+ ", l))[-3000:])
        mine = sorted((build / "target" / "dmod").glob(f"{m}-*.dmod"))
        if mine:
            packages[m] = mine[-1]
        if a.doors and ok:
            need = [packages[r] for r in order([m], all_ids) if r in packages]        # the module and everything it requires
            opened, why = doors(a, home, m, need, stage, env, [r for r in order([m], all_ids) if r in packages])
            print(f"{m}: doors {'passed' if opened else 'FAILED'}" + ("" if opened else f": {why}"))
            checked.append(m)
            if not opened:
                failed.append(m)
    if a.doors:
        skipped = [m for m in chain if m not in checked]
        print(f"doors opened for {len(checked)} of {len(chain)} modules: {', '.join(checked)}" + (f"; NOT opened: {', '.join(skipped)}" if skipped else ""))
        failed += [m for m in skipped if m not in failed]
    print(f"{len(chain) - len(failed)} of {len(chain)} modules passed" + (f"; failed: {', '.join(failed)}" if failed else ""))
    if a.keep:
        print(f"staged copy: {stage}")
    else:
        shutil.rmtree(stage, ignore_errors=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
