#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""One-pass rename of module ids to the owner standard: ids contain only [a-z0-9_], at least one letter (i9f).

APPLIED to drishti-modules on 2026-12-06; kept for the other repositories. --apply refuses until the SDK's id rule (ModuleIds, from i9e) allows underscores.

    rename_ids.py --root <repo root> [--plan]                     print every change (default); changes nothing
    rename_ids.py --root <repo root> --apply --i-know-the-framework-accepts-underscores [--sdk-root <framework checkout>]

Matching is on whole ids: a token not preceded by [A-Za-z0-9_-] and not followed by [A-Za-z0-9_] or by a hyphen (a hyphen followed by a digit, < or $ is a
version suffix such as energy-markets-1.0.0.dmod and is allowed). Contexts that may be ordinary English (plain markdown prose, free-text yaml values)
are AMBIGUOUS: reported, and renamed only with --include-prose. Ids embedded in longer tokens (pack-energy-markets) are reported too; map them under
derived: in id-renames.yaml to rename them. Stdlib only. Run once per repository root."""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_MAP = HERE / "id-renames.yaml"
SKIP_DIRS = {".git", "target", "__pycache__", "node_modules", ".idea", ".pytest_cache"}
# the tool, its map and its test hold the old ids on purpose (the map is old: new, the test plants old ids as fixtures)
SKIP_FILES = {"tools/id-renames.yaml", "tools/rename_ids.py", "tools/test_rename_ids.py"}
NEW_ID = re.compile(r"(?=.*[a-z])[a-z0-9_]+")
PROSE_SUFFIX = {".md", ".txt", ".rst"}
FREE_TEXT_KEYS = {"title", "about", "summary", "description", "text", "body", "note", "label", "help", "intro", "tagline"}
LINE_KEY = re.compile(r"^\s*(?:-\s*)?([A-Za-z_][\w-]*)\s*:")


def load_map(path: Path) -> dict[str, str]:
    """Reads renames: and derived: (old: new lines; trailing # comments ignored). unchanged: is documentation only."""
    out: dict[str, str] = {}
    section = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        if not line.startswith(" "):
            section = line.rstrip(":").strip()
            continue
        if section in ("renames", "derived"):
            m = re.fullmatch(r"\s+([a-z0-9-]+):\s*([a-z0-9_]+)", line)
            if not m:
                sys.exit(f"{path}: cannot read line: {raw!r}")
            old, new = m.groups()
            if not NEW_ID.fullmatch(new):
                sys.exit(f"{path}: new id {new!r} breaks [a-z0-9_] with at least one letter")
            if old in out and out[old] != new:
                sys.exit(f"{path}: {old} mapped twice")
            out[old] = new
    return out


def token_regex(mapping: dict[str, str]) -> re.Pattern:
    alts = "|".join(re.escape(k) for k in sorted(mapping, key=lambda k: (-len(k), k)))
    return re.compile(rf"(?<![A-Za-z0-9_-])({alts})(?![A-Za-z0-9_]|-(?![0-9<$]))")


def embedded_regex(mapping: dict[str, str]) -> re.Pattern:
    alts = "|".join(re.escape(k) for k in sorted(mapping, key=lambda k: (-len(k), k)))
    return re.compile(rf"[A-Za-z0-9_-]*(?:{alts})[A-Za-z0-9_-]*", re.I)


def list_files(root: Path) -> list[Path]:
    files: list[Path] = []
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "-c", "-o", "--exclude-standard"], check=True, capture_output=True).stdout
        for rel in out.decode("utf-8", "surrogateescape").split("\0"):
            if rel and (root / rel).is_file() and not (set(Path(rel).parts) & SKIP_DIRS) and rel not in SKIP_FILES:
                files.append(Path(rel))
        return sorted(set(files))
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            files.append((Path(dp) / f).relative_to(root))
    return sorted(files)


def read_text(path: Path):
    data = path.read_bytes()
    if b"\0" in data[:8192]:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def odd_backticks(line: str, pos: int) -> bool:
    return line.count("`", 0, pos) % 2 == 1


def is_weak(rel: Path, line: str, start: int, in_fence: bool) -> bool:
    """True when the match may be ordinary English rather than a module id."""
    if rel.suffix in PROSE_SUFFIX:
        if in_fence or odd_backticks(line, start):
            return False
        before, after = line[:start], line[start:]
        if re.fullmatch(r"\s*(?:#+\s+|module:\s*)", before):
            return False   # a heading or front-matter line that starts with the id
        if before.endswith(("/", "(", "[", "<", "=", '"', "'")):
            return False
        if re.match(r"[A-Za-z0-9_-]+(?:-\d[\w.]*)?[/.](?:yaml|yml|md|dmod|jsonl|json|py)\b", after):
            return False
        return True
    if rel.suffix in (".yaml", ".yml"):
        m = LINE_KEY.match(line)
        if m and m.group(1) in FREE_TEXT_KEYS and start > m.end():
            return True
    return False


def scan_text(rel: Path, text: str, tok: re.Pattern, mapping, emb: re.Pattern):
    """-> (strong, weak, embedded, case) lists of (lineno, col, old, line); 1-based line numbers."""
    strong, weak, embedded, case = [], [], [], []
    in_fence = False
    for n, line in enumerate(text.split("\n"), 1):
        if rel.suffix in PROSE_SUFFIX and line.lstrip().startswith("```"):
            in_fence = not in_fence
        hits = {}
        for m in tok.finditer(line):
            hits[m.start()] = m.group(1)
            (weak if is_weak(rel, line, m.start(), in_fence) else strong).append((n, m.start(), m.group(1), line))
        for m in emb.finditer(line):
            word = m.group(0)
            if any(m.start() <= p < m.end() for p in hits):
                continue
            if word in mapping:
                continue
            kind = case if word.lower() in mapping and word not in mapping else embedded
            kind.append((n, m.start(), word, line))
    return strong, weak, embedded, case


def rewrite(text: str, rel: Path, tok: re.Pattern, mapping, include_prose: bool) -> str:
    out, in_fence = [], False
    for line in text.split("\n"):
        if rel.suffix in PROSE_SUFFIX and line.lstrip().startswith("```"):
            in_fence = not in_fence
        out.append(tok.sub(lambda m: mapping[m.group(1)] if (include_prose or not is_weak(rel, line, m.start(), in_fence)) else m.group(1), line))
    return "\n".join(out)


def new_name(name: str, tok: re.Pattern, mapping) -> str:
    return tok.sub(lambda m: mapping[m.group(1)], name)


def path_renames(root: Path, files, tok, mapping):
    """Folder and file renames, deepest first: list of (old_rel, new_rel_last_segment)."""
    paths = set()
    for f in files:
        for i in range(1, len(f.parts) + 1):
            paths.add(Path(*f.parts[:i]))
    ren = []
    for p in sorted(paths, key=lambda p: (-len(p.parts), str(p))):
        nn = new_name(p.name, tok, mapping)
        if nn != p.name:
            ren.append((p, nn))
    return ren


def sdk_allows_underscores(sdk_root: Path, new_ids) -> tuple[bool, str]:
    """The SDK's id rule: ModuleIds.PATTERN (i9e, with the one-letter rule in isValid), else the older id.matches(...) in DmodManifest."""
    src_file = sorted(sdk_root.rglob("ModuleIds.java"))
    letter = True
    if src_file:
        src = src_file[0].read_text(encoding="utf-8")
        m = re.search(r'PATTERN\s*=\s*Pattern\.compile\("([^"]+)"\)', src)
        letter = "[a-z]" in src and "isValid" in src
        where = src_file[0]
    else:
        cand = sorted(sdk_root.rglob("DmodManifest.java"))
        if not cand:
            return False, f"no ModuleIds.java or DmodManifest.java under {sdk_root}"
        src = cand[0].read_text(encoding="utf-8")
        m = re.search(r'id\.matches\("([^"]+)"\)', src)
        where = cand[0]
    if not m:
        return False, f"no id pattern found in {where}"
    pat = re.compile(m.group(1))
    bad = [i for i in new_ids if not pat.fullmatch(i) or (letter and not re.search("[a-z]", i))]
    return (not bad), f"{where}: id pattern {m.group(1)}" + (f"; rejects {len(bad)} new ids, e.g. {bad[0]}" if bad else "")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", required=True, help="one repository root")
    ap.add_argument("--map", default=str(DEFAULT_MAP))
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--plan", action="store_true", help="print every change; the default")
    mode.add_argument("--apply", action="store_true")
    ap.add_argument("--i-know-the-framework-accepts-underscores", dest="know", action="store_true")
    ap.add_argument("--sdk-root", default=os.environ.get("DRISHTI_SDK_ROOT", ""), help="a framework checkout, read for its id rule (default: DRISHTI_SDK_ROOT); --apply needs it")
    ap.add_argument("--include-prose", action="store_true", help="also rename ambiguous matches (plain markdown prose, free-text yaml values)")
    ap.add_argument("--lines", type=int, default=6, help="line numbers listed per file in the plan")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve()
    mapping = load_map(Path(a.map))
    tok, emb = token_regex(mapping), embedded_regex(mapping)
    if a.apply:
        if not a.know:
            print("refusing: --apply needs --i-know-the-framework-accepts-underscores", file=sys.stderr)
            return 2
        if not a.sdk_root:
            print("refusing: --apply needs --sdk-root <framework checkout> (or DRISHTI_SDK_ROOT)", file=sys.stderr)
            return 2
        ok, why = sdk_allows_underscores(Path(a.sdk_root), sorted(set(mapping.values())))
        if not ok:
            print(f"refusing: the pinned SDK manifest does not accept the new ids ({why})", file=sys.stderr)
            return 2
    files = list_files(root)
    plan, ambiguous, per_id = [], [], {}
    for rel in files:
        text = read_text(root / rel)
        if text is None:
            continue
        s, w, e, c = scan_text(rel, text, tok, mapping, emb)
        if s or (w and a.include_prose):
            plan.append((rel, s, w if a.include_prose else []))
        for lst, tag in ((w, "prose"), (e, "embedded"), (c, "case")):
            for n, col, word, line in lst:
                if tag == "prose" and a.include_prose:
                    continue
                ambiguous.append((rel, n, tag, word, line.strip()[:140]))
        for n, col, old, _ in s + (w if a.include_prose else []):
            per_id[old] = per_id.get(old, 0) + 1
    renames = path_renames(root, files, tok, mapping)
    # a pure-Python module (python/module-python.yaml) must end in _py after the rename
    for rel in files:
        if rel.name == "module-python.yaml" and rel.parent.name == "python":
            my = root / rel.parent.parent / "module.yaml"
            mt = read_text(my) if my.is_file() else None
            m = re.search(r"^id:\s*([A-Za-z0-9_-]+)", mt or "", re.M)
            if m and not mapping.get(m.group(1), m.group(1)).endswith("_py"):
                ambiguous.append((rel, 1, "python-suffix", m.group(1), "module has python/module-python.yaml but its new id does not end in _py"))
    total = sum(len(s) + len(w) for _, s, w in plan)
    head = "APPLY" if a.apply else "PLAN"
    print(f"{head} root={root} ids={len(set(mapping))} files-with-changes={len(plan)} text-changes={total} path-renames={len(renames)} ambiguous={len(ambiguous)}")
    print("\n== text changes (file: changes on lines) ==")
    for rel, s, w in plan:
        ls = sorted({n for n, *_ in s + w})
        more = f" ... +{len(ls) - a.lines}" if len(ls) > a.lines else ""
        print(f"{rel}: {len(s) + len(w)} on {len(ls)} lines [{','.join(map(str, ls[:a.lines]))}{more}]")
    print("\n== path renames (git mv, deepest first) ==")
    for old, nn in renames:
        print(f"{old} -> {old.with_name(nn)}")
    print("\n== per id ==")
    for k in sorted(per_id):
        print(f"{k} -> {mapping[k]}: {per_id[k]}")
    print("\n== ambiguous (not renamed; decide, then map under derived: or use --include-prose) ==")
    for rel, n, tag, word, line in ambiguous:
        print(f"{rel}:{n} [{tag}] {word} | {line}")
    if not a.apply:
        return 0
    for rel, s, w in plan:
        p = root / rel
        p.write_bytes(rewrite(p.read_bytes().decode("utf-8"), rel, tok, mapping, a.include_prose).encode("utf-8"))
    tracked = set(subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True).stdout.decode("utf-8", "surrogateescape").split("\0")) if (root / ".git").exists() else set()
    for old, nn in renames:
        src, dst = root / old, root / old.with_name(nn)
        if dst.exists():
            print(f"skip (target exists): {old}", file=sys.stderr)
            continue
        rel_tracked = any(t == str(old) or t.startswith(str(old) + "/") for t in tracked)
        if rel_tracked:
            subprocess.run(["git", "-C", str(root), "mv", str(old), str(old.with_name(nn))], check=True)
        else:
            src.rename(dst)
    print("applied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
