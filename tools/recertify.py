# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the kit certificates the modules ship again: a certificate names the digest of the module's Python code, so any change under
``python/`` makes it stale. For every module with ``engines/*.certificate.json`` the server's engine kit runs on the module folder
(docs/PYTHON_MODULE_DEVELOPER_GUIDE.md, section 10) and each shipped certificate is replaced by the new one.

    python tools/recertify.py --home <Drishti home> [--java <java>] [module ...]
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("modules", nargs="*", help="module ids (default: every module that ships a certificate)")
    ap.add_argument("--home", required=True, type=Path)
    ap.add_argument("--java", default="java")
    args = ap.parse_args(argv)
    jars = sorted((args.home / "lib").glob("drishti-server-*-exec.jar"))
    if not jars:
        print(f"no lib/drishti-server-*-exec.jar under {args.home}", file=sys.stderr)
        return 2
    ids = args.modules or sorted({p.parent.parent.name for p in REPO.glob("modules/*/engines/*.certificate.json")})
    failed = 0
    for mid in ids:
        folder = REPO / "modules" / mid
        if subprocess.run([args.java, "-jar", str(jars[-1]), "module", "kit", str(folder)], check=False).returncode != 0:
            print(f"{mid}: the kit failed; its certificates are unchanged", file=sys.stderr)
            failed += 1
            continue
        for shipped in sorted(folder.glob("engines/*.certificate.json")):
            made = folder / "target" / "kit" / shipped.name.removesuffix(".certificate.json") / shipped.name
            if not made.is_file():
                print(f"{mid}: the kit wrote no {shipped.name}", file=sys.stderr)
                failed += 1
                continue
            shutil.copyfile(made, shipped)
            print(f"{mid}: {shipped.name} written")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
