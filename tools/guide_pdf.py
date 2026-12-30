# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Builds the one PDF of the Module Developer's Guide from the pages of docs/guide/, in the order of the contents.

Offline: Python-Markdown renders each page to HTML (the front matter, the comment header and the navigation lines are dropped), the
pages are joined in contents order, and the local Chromium of Playwright (the one the browser tests already install) prints the joined
HTML with page.pdf(). Nothing is fetched from the network.

    python tools/guide_pdf.py [--out <file.pdf>]

Needs: the `markdown` and `playwright` Python packages and an installed Playwright Chromium (`playwright install chromium`, done once by the browser tests).
"""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

import markdown

REPO = Path(__file__).resolve().parent.parent
GUIDE = REPO / "docs" / "guide"
DEFAULT_OUT = GUIDE / "Module-Developer-Guide.pdf"
CSS = """
body { font-family: DejaVu Sans, Arial, sans-serif; font-size: 10pt; line-height: 1.4; }
h1 { font-size: 20pt; page-break-before: always; } h2 { font-size: 14pt; } h3 { font-size: 11.5pt; }
table { border-collapse: collapse; width: 100%; } th, td { border: 1px solid #888; padding: 3px; vertical-align: top; }
pre, code { font-family: DejaVu Sans Mono, monospace; font-size: 8.5pt; }
pre { background: #f4f4f4; padding: 6px; white-space: pre-wrap; }
"""
FRONT = re.compile(r"\A---\n.*?\n---\n", re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
NAV = re.compile(r"^Guide › .*$", re.M)


def pages_in_order() -> list[Path]:
    """The contents of README.md decide the order: every chapter link in the order it is written."""
    readme = (GUIDE / "README.md").read_text(encoding="utf-8")
    names = [m.group(1) for m in re.finditer(r"\]\(([^)\s#]+\.md)\)", readme)]
    seen: list[Path] = []
    for n in names:
        p = GUIDE / n
        if p not in seen:
            seen.append(p)
    return seen


def body_html(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    text = FRONT.sub("", text, count=1)
    text = COMMENT.sub("", text)
    text = NAV.sub("", text)
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def build(out: Path) -> None:
    from playwright.sync_api import sync_playwright

    parts = [body_html(p) for p in pages_in_order()]
    doc = ("<!DOCTYPE html><html><head><meta charset=\"utf-8\"><title>" + html.escape("Module Developer's Guide")
           + "</title><style>" + CSS + "</style></head><body>" + "\n".join(parts) + "</body></html>")
    out.parent.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page()
            page.set_content(doc, wait_until="load")
            page.pdf(path=str(out), format="A4", print_background=True,
                     margin={"top": "18mm", "bottom": "18mm", "left": "16mm", "right": "16mm"})
        finally:
            browser.close()
    print(f"wrote {out}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    a = ap.parse_args(argv)
    build(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
