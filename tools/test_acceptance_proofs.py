# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Every kind a module provides has one acceptance proof (``acceptance.proofs`` of module.yaml: what ``drishti.py doctor --acceptance`` asks),
and it is the proof its pack calls for (modlib.proofs: a search where the store indexes the kind, else its DATA count, or ``computed``)."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modlib  # noqa: E402

MODULES = [modlib.MODULES / i for i in modlib.module_ids()]


def problems(manifest: dict, packs: list[dict]) -> list[str]:
    """What is wrong with a manifest's proofs, in words; empty when each provided kind has exactly the proof its pack calls for."""
    provided = [k for kinds in ((manifest.get("provides") or {}).get("kinds") or {}).values() for k in kinds]
    declared = (manifest.get("acceptance") or {}).get("proofs") or []
    called_for = {p["kind"]: p for pack in packs for p in modlib.proofs(pack)}
    out = [f"the kind {k} has no proof" for k in provided if k not in {d.get("kind") for d in declared}]
    seen: set[str] = set()
    for d in declared:
        kind = d.get("kind")
        if kind not in provided:
            out.append(f"a proof names {kind}, a kind the module does not provide")
        elif kind in seen:
            out.append(f"the kind {kind} is proved twice")
        elif d != called_for.get(kind):
            out.append(f"the proof of {kind} is {d}, its pack calls for {called_for.get(kind)}")
        seen.add(kind)
    return out


def _yaml(p: Path) -> dict:
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


@pytest.mark.parametrize("module", MODULES, ids=lambda m: m.name)
def test_every_kind_has_its_proof(module: Path) -> None:
    manifest = _yaml(module / "module.yaml")
    packs = [_yaml(module / "packs" / p / "pack.yaml") for p in manifest["packs"]["list"]]
    assert not problems(manifest, packs), f"{module.name}: " + "; ".join(problems(manifest, packs))


PACK = {"kinds": ["a", "b", "c"], "mnemonics": {"AA": {"kind": "a"}, "BB": {"kind": "b"}},
        "connectors": {"s": {"kinds": ["a", "b"], "settings": {"layout": {"a": {"search": True}, "b": {"search": False}}}}}}


def test_the_proof_follows_from_the_pack() -> None:
    assert modlib.proofs(PACK) == [{"kind": "a", "query": "search AA"}, {"kind": "b", "data": True},
                                   {"kind": "c", "computed": "computed when asked: no connector of the pack carries it"}]


def test_a_kind_without_a_proof_fails_the_guard() -> None:
    manifest = {"provides": {"kinds": {"m": ["a", "b", "c"]}}, "acceptance": {"proofs": modlib.proofs(PACK)[:2]}}
    assert problems(manifest, [PACK]) == ["the kind c has no proof"]
    assert problems({"provides": manifest["provides"]}, [PACK]) == [f"the kind {k} has no proof" for k in "abc"]
