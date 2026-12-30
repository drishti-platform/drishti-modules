#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""Checks the Module Developer's Guide in docs/guide/: contents, navigation, links, headers, size and public wording.

    python -m pytest tools/test_guide.py
"""
import re
from pathlib import Path

import pytest

GUIDE = Path(__file__).resolve().parent.parent / "docs" / "guide"
LINE_CAP = 2500
CHAPTERS = [f"{n:02d}-" for n in range(20)]
REFERENCE = [f"R{n}-" for n in range(1, 10)]
COPYRIGHT = "Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>."
# Public wording: no internal stage or process names, no assistant or model names, no paths or unfinished-text phrases.
BANNED = [
    (re.compile(r"\bS\d{1,2}\b"), "internal stage name"),
    (re.compile(r"\blanes?\b", re.I), "process word"),
    (re.compile(r"\bsprints?\b", re.I), "process word"),
    (re.compile(r"not available yet|coming next|coming soon", re.I), "unfinished wording"),
    (re.compile(r"\b(Claude|Anthropic|Fable|Opus|Sonnet|Haiku)\b"), "assistant or model name"),
    (re.compile(r"/home/|~/IdeaProjects|drishti-lanes|drishti-bench-scratch"), "internal path"),
    (re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b"), "email address"),
]
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$", re.M)


def pages():
    return sorted(p for p in GUIDE.glob("*.md"))


def chapter_pages():
    return [p for p in pages() if p.name != "README.md"]


def strip_code(text):
    return re.sub(r"```.*?```", "", text, flags=re.S)


def slug(heading):
    s = heading.strip().lower()
    s = re.sub(r"[^\w\- ]", "", s)
    return s.replace(" ", "-")


def test_readme_lists_every_page_in_order():
    readme = (GUIDE / "README.md").read_text(encoding="utf-8")
    listed = [m.group(1) for m in LINK.finditer(readme) if m.group(1).endswith(".md")]
    expected = [p.name for p in chapter_pages()]
    assert listed == expected, "contents must list every page once, in reading order"
    names = [p.name for p in chapter_pages()]
    for prefix in CHAPTERS + REFERENCE:
        assert any(n.startswith(prefix) for n in names), f"missing page {prefix}*"


def test_navigation_lines_match_order():
    names = [p.name for p in chapter_pages()]
    for i, name in enumerate(names):
        text = (GUIDE / name).read_text(encoding="utf-8")
        navs = [ln for ln in text.splitlines() if ln.startswith("Guide › ")]
        assert len(navs) == 2, f"{name}: navigation line must start the page and end it"
        for ln in navs:
            if i > 0:
                assert f"]({names[i-1]})" in ln, f"{name}: previous link wrong"
            if i + 1 < len(names):
                assert f"]({names[i+1]})" in ln, f"{name}: next link wrong"
            assert "](README.md)" in ln, f"{name}: contents link missing"


@pytest.mark.parametrize("page", pages(), ids=lambda p: p.name)
def test_links_resolve(page):
    text = strip_code(page.read_text(encoding="utf-8"))
    for target in LINK.findall(text):
        if re.match(r"^(https?:|mailto:)", target):
            continue
        file_part, _, anchor = target.partition("#")
        dest = (page.parent / file_part).resolve() if file_part else page
        assert dest.exists(), f"{page.name}: broken link {target}"
        if anchor and dest.suffix == ".md":
            headings = {slug(h) for _, h in HEADING.findall(dest.read_text(encoding="utf-8"))}
            assert anchor in headings, f"{page.name}: no heading #{anchor} in {dest.name}"


@pytest.mark.parametrize("page", pages(), ids=lambda p: p.name)
def test_line_cap(page):
    lines = sum(1 for _ in page.open(encoding="utf-8"))
    assert lines <= LINE_CAP, f"{page.name} has {lines} lines (cap {LINE_CAP})"


@pytest.mark.parametrize("page", pages(), ids=lambda p: p.name)
def test_header_and_front_matter(page):
    text = page.read_text(encoding="utf-8")
    head = "\n".join(text.splitlines()[:25])
    assert COPYRIGHT in head, f"{page.name}: copyright header missing"
    assert text.startswith("---\n"), f"{page.name}: front matter missing"
    fm = text.split("---", 2)[1]
    for key in ("title:", "audience:", "summary:"):
        assert key in fm, f"{page.name}: front matter lacks {key}"
    if page.name != "README.md":
        assert len(re.findall(r"^# ", strip_code(text), re.M)) == 1, f"{page.name}: exactly one H1"


@pytest.mark.parametrize("page", pages(), ids=lambda p: p.name)
def test_public_wording(page):
    text = strip_code(page.read_text(encoding="utf-8"))
    text = text.replace(COPYRIGHT, "")
    for pattern, what in BANNED:
        found = pattern.search(text)
        assert not found, f"{page.name}: {what}: {found.group(0)!r}"
