# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Every module of the catalogue can be switched on together: the packs of all of them pass the server's claim rules at once.

The server merges the packs it loads one name at a time (its pack loader): a kind belongs to one pack; a mnemonic, a graph field, a badge, the
columns or pivot of a kind, a role, a connector and a route are each claimed under one name ("field COUNTERPARTY_ID"; a field with
``scope: pack`` under the pack's own, "field COUNTERPARTY_ID@<pack>"). Two packs that do not
extend each other and declare one name differently refuse the later pack, so a module that loads alone can fail beside another. This test
applies the same rule to the packs of every module in modules/ (the catalogue's built and code-written modules) and names each clash.
"""
from __future__ import annotations

from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
MODULES = REPO / "modules"

#: clashes that were there when this guard came, each between any two of the modules named; this list only shrinks (an entry that no longer
#: clashes fails the test too). The same target with different labels: one label to agree on. Different target kinds: a field name two
#: domains both use; give the field ``scope: pack``.
KNOWN = {
    "field COUNTRY_ISO2": ({"climate_and_emissions", "geography", "it_operations", "public_finance", "retail_sales", "supply_chain", "workforce"},
                           "one target (country), labels differ"),
    "field ADMIN1_ISO": ({"climate_and_emissions", "geography", "public_finance", "retail_sales", "supply_chain", "workforce"},
                         "one target (admin1), labels differ"),
    "field CITY_ID": ({"retail_sales", "supply_chain"}, "one target (city), labels differ"),
    "field FACILITY_ID": ({"credit_portfolio", "hospital_operations"}, "two domains' facilities"),
    "field FUND_ID": ({"asset_management", "private_markets"}, "two domains' funds"),
    "field CUSTOMER_ID": ({"aml", "retail_sales"}, "two domains' customers"),
    "field ACCOUNT_ID": ({"aml", "treasury_liquidity"}, "two domains' accounts"),
}


def _packs() -> list[tuple[str, str, dict]]:
    """(module, pack name, manifest) of every pack of every module."""
    out = []
    for y in sorted(MODULES.glob("*/packs/*/pack.yaml")):
        m = yaml.safe_load(y.read_text(encoding="utf-8")) or {}
        out.append((y.parents[2].name, str(m.get("pack") or y.parent.name), m))
    return out


def _flat(prefix: str, value, out: dict) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _flat(f"{prefix}{k}.", v, out)
    else:
        out[prefix.rstrip(".")] = value


def claims(manifest: dict) -> list[tuple[str, object]]:
    """(claim name, what the pack declares under it), as the server's pack loader names and compares them."""
    owned = list(manifest.get("kinds") or [])
    graph = manifest.get("graph") or {}
    out: list[tuple[str, object]] = []
    for word, d in (manifest.get("mnemonics") or {}).items():
        d = d or {}
        out.append((f"mnemonic {word}", (d.get("kind"), d.get("label", word))))
    for name, f in (graph.get("fields") or {}).items():
        f = f or {}
        if f.get("scope") == "pack":                                  # this pack's own claim: no other pack's can clash with it
            out.append((f"field {name}@{manifest.get('pack')}", (f.get("kind"), f.get("label"), tuple(owned))))
        else:
            out.append((f"field {name}", (f.get("kind"), f.get("label"))))
    for kind, expr in (graph.get("badges") or {}).items():
        out.append((f"badge {kind}", expr))
    for kind, cols in (manifest.get("columns") or {}).items():
        out.append((f"columns {kind}", tuple(map(str, cols or []))))
    for kind, v in (manifest.get("pivot") or {}).items():
        out.append((f"pivot {kind}", repr(v)))
    for role, r in (manifest.get("roles") or {}).items():
        out.append((f"role {role}", repr(r)))
    for name, c in (manifest.get("connectors") or {}).items():
        flat: dict = {}
        _flat("", c or {}, flat)
        out.append((f"connector {name}", repr(sorted(flat.items(), key=lambda kv: kv[0]))))
    for kind, conn in (manifest.get("routes") or {}).items():
        out.append((f"route {kind}", str(conn)))
    return out


def _ancestors(name: str, parents: dict[str, list[str]], seen: set | None = None) -> set[str]:
    seen = set() if seen is None else seen
    for p in parents.get(name, []):
        if p not in seen:
            seen.add(p)
            _ancestors(p, parents, seen)
    return seen


def clashes(packs: list[tuple[str, str, dict]]) -> list[tuple[str, str, str, str]]:
    """(claim name, one module, the other module, in words) of every name two unrelated packs declare differently, and every kind two packs own."""
    parents = {p: [str(x) for x in (m.get("extends") or [])] for _, p, m in packs}
    related = lambda a, b: a in _ancestors(b, parents) or b in _ancestors(a, parents)   # noqa: E731
    kinds: dict[str, tuple[str, str]] = {}
    seen: dict[str, list[tuple[str, str, object]]] = {}
    out: list[tuple[str, str, str, str]] = []
    for module, pack, m in packs:
        for k in m.get("kinds") or []:
            prev = kinds.setdefault(str(k), (module, pack))
            if prev[1] != pack:
                out.append((f"kind {k}", prev[0], module, f"owned by pack {prev[1]} (module {prev[0]}) and pack {pack} (module {module})"))
        for name, value in claims(m):
            for pm, pp, pv in seen.get(name, []):
                if pp != pack and pv != value and not related(pp, pack):
                    out.append((name, pm, module, f"pack {pp} (module {pm}) declares {pv!r}, pack {pack} (module {module}) declares {value!r}"))
            seen.setdefault(name, []).append((module, pack, value))
    return out


def _known(name: str, a: str, b: str) -> bool:
    return name in KNOWN and {a, b} <= KNOWN[name][0]


def test_every_module_can_be_switched_on_with_every_other():
    packs = _packs()
    assert len({m for m, _, _ in packs}) >= 26, "the modules folder looks empty"
    found = [c for c in clashes(packs) if not _known(*c[:3])]
    assert not found, ("packs of different modules claim one name differently; the server refuses the later pack when both modules are on. "
                       "Declare it identically, or drop it:\n  " + "\n  ".join(f"{n}: {w}" for n, _, _, w in found))


def test_the_known_clashes_only_shrink():
    left = {n for n, a, b, _ in clashes(_packs()) if _known(n, a, b)}
    gone = sorted(set(KNOWN) - left)
    assert not gone, f"no longer clashing, remove from KNOWN: {gone}"


def test_the_rule_finds_the_clash_that_refused_a_module():
    a = {"pack": "a", "kinds": ["a-exposures"], "graph": {"fields": {"COUNTERPARTY_ID": {"kind": "a-exposures", "label": "Counterparty id"}}}}
    b = {"pack": "b", "kinds": ["b-counterparties"], "graph": {"fields": {"COUNTERPARTY_ID": {"kind": "b-counterparties", "label": "Counterparty id"}}}}
    found = clashes([("ma", "a", a), ("mb", "b", b)])
    assert [c[:3] for c in found] == [("field COUNTERPARTY_ID", "ma", "mb")]
    assert not clashes([("ma", "a", a), ("ma2", "a2", dict(a, pack="a2", kinds=["a2-x"]))])          # declared identically: one claim
    assert not clashes([("ma", "a", a), ("mb", "b", dict(b, extends=["a"]))])                       # a child overrides its parent
    assert clashes([("ma", "a", a), ("mb", "b", dict(a, pack="b", kinds=["a-exposures"]))])[0][0] == "kind a-exposures"
    own = lambda m: dict(m, graph={"fields": {"COUNTERPARTY_ID": dict(m["graph"]["fields"]["COUNTERPARTY_ID"], scope="pack")}})   # noqa: E731
    assert not clashes([("ma", "a", own(a)), ("mb", "b", own(b))]) and not clashes([("ma", "a", own(a)), ("mb", "b", b)])
