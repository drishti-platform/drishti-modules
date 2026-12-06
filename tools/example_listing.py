# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Writes docs/EXAMPLE_BOOK_LIBRARY_FILES.md: every text file of examples/book_library, in full, in the order of the folder.

    python tools/example_listing.py            # rewrite the listing
    python tools/example_listing.py --check    # exit 1 when the listing differs from the folder
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EXAMPLE = REPO / "examples" / "book_library"
OUT = REPO / "docs" / "EXAMPLE_BOOK_LIBRARY_FILES.md"
LANG = {".md": "markdown", ".yaml": "yaml", ".py": "python", ".xml": "xml"}
HEAD = """---
title: The files of the book_library example
audience: developers following the Module Developer Guide
summary: "Every file of examples/book_library, in full, in the order of the folder"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# The files of the `book_library` example

The complete content of `examples/book_library/`, as [chapter 16 of the Module Developer Guide](MODULE_DEVELOPER_GUIDE.md#16-worked-example-book_library) builds it. The data files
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
    return "".join(out)


def main(argv: list[str]) -> int:
    t = text()
    if "--check" in argv:
        return 0 if OUT.read_text(encoding="utf-8") == t else 1
    OUT.write_text(t, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
