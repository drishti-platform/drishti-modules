# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""An engine stores where its module's lake reads, on an install that sets nothing but the data folder.

Every ``outputs.<name>.store: {lake:, table:}`` of a module's ``engines/*.yaml`` is resolved with only ``drishti.data.dir`` set and must be
the folder of that table in the module's ``lakes/*.yaml``; a site's ``[lake.<name>] root=`` moves both."""
from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
INNER = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_.-]*)(?::([^${}]*))?\}")


def stores(node, name=""):
    """Every ``(output, store)`` anywhere in an engine file that names a ``lake:``."""
    if isinstance(node, dict):
        store = node.get("store")
        if isinstance(store, dict) and "lake" in store:
            yield name, store
        for k, v in node.items():
            yield from stores(v, str(k))
    elif isinstance(node, list):
        for v in node:
            yield from stores(v, name)


STORES = [(f, name, store) for f in sorted(REPO.glob("modules/*/engines/*.yaml"))
          for name, store in stores(yaml.safe_load(f.read_text(encoding="utf-8")))]


def resolve(text: str, settings: dict[str, str]) -> str:
    """``${name}`` and ``${name:default}``, the innermost first, as the server resolves them; a name with no value and no default fails."""
    def one(m: re.Match) -> str:
        value = settings.get(m.group(1), m.group(2))
        if value is None:
            raise AssertionError(f"{m.group(1)} is not set and has no default")
        return value
    while INNER.search(text):
        text = INNER.sub(one, text)
    return text


def read_folder(module: Path, folder: str, table: str, settings: dict[str, str]) -> str:
    """Where the module's lake reads the table an engine stores as ``folder``/``table`` (the folder's name is the table's domain)."""
    domain = folder.rsplit("/", 1)[-1]
    for f in sorted(module.glob("lakes/*.yaml")):
        lake = yaml.safe_load(f.read_text(encoding="utf-8"))
        entry = lake.get("tables", {}).get(f"{domain}.{table}")
        if entry:
            name = lake["lake"]
            root = settings.get(f"lake.{name}.root") or resolve(lake.get("root", "${lake.data.dir:${drishti.data.dir}}/delta/" + name), settings)
            return resolve(entry["uri"], {**settings, "lake.root": root})
    raise AssertionError(f"{module.name}: no lake table {domain}.{table}")


def test_the_modules_have_engine_stores():
    assert STORES


@pytest.mark.parametrize("site", [{}, {"lake.data.dir": "/srv/lakes"}, "named"], ids=["bare", "data-folder", "named-lake"])
@pytest.mark.parametrize("file,name,store", STORES, ids=[f"{f.parent.parent.name}-{n}" for f, n, _ in STORES])
def test_an_engine_stores_where_its_lake_reads(file, name, store, site):
    module = file.parent.parent
    if site == "named":
        site = {f"lake.{yaml.safe_load(f.read_text(encoding='utf-8'))['lake']}.root": "/mnt/site" for f in module.glob("lakes/*.yaml")}
    settings = {"drishti.data.dir": "/data", **site}
    folder = resolve(store["lake"], settings)
    assert f"{folder}/{store['table']}" == read_folder(module, folder, store["table"], settings)
