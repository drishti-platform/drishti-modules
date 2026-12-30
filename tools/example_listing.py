# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes the reference page docs/guide/R9-book-library-files.md: every text file of examples/book_library, in full, in the order of the folder.

    python tools/example_listing.py            # rewrite the listing
    python tools/example_listing.py --check    # exit 1 when the listing differs from the folder
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "book_library"
OUT = REPO / "docs" / "guide" / "R9-book-library-files.md"
LANG = {".md": "markdown", ".yaml": "yaml", ".py": "python", ".xml": "xml"}
HEAD = """---
title: R9 The files of the book_library example
audience: module developers
summary: "Every file of examples/book_library, in full, in the order of the folder"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › R9 Example book_library files · [‹ previous](R8-versions-and-compatibility.md) · [contents](README.md)

# R9 The files of the `book_library` example

The complete content of `examples/book_library/`, as [the tutorials chapter](18-tutorials.md) builds it. The data files
under `data/testdata/library/` are gzip-compressed JSONL (`<kind>.<date>.jsonl.gz`) and are not listed; `python tools/generate_data.py` writes them.
"""


def text() -> str:
    out = [HEAD]
    for p in sorted(EXAMPLE.rglob("*")):
        if not p.is_file() or p.suffix not in LANG or {"testdata", "__pycache__", "target"} & set(p.parts):
            continue
        body = p.read_text(encoding="utf-8").rstrip("\n")
        fence = "`" * max(3, max((len(m) for m in re.findall(r"`{3,}", body)), default=0) + 1)
        out.append(f"\n## `{p.relative_to(EXAMPLE).as_posix()}`\n\n{fence}{LANG[p.suffix]}\n{body}\n{fence}\n")
    out.append("\n---\n\nGuide › R9 Example book_library files · [‹ previous](R8-versions-and-compatibility.md) · [contents](README.md)\n")
    return "".join(out)


def main(argv: list[str]) -> int:
    t = text()
    if "--check" in argv:
        return 0 if OUT.read_text(encoding="utf-8") == t else 1
    OUT.write_text(t, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
