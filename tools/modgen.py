# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Content generator of a module of this repository (build-time only; its output is committed).

A module keeps one small specification (``modules/<id>/tools/build_content.py``: a dict) and its DATA_GUIDE. This library reads the
field tables of the DATA_GUIDE (the documents are the spec: ``## <kind> (...)`` followed by a ``| Column | Type | Presence | Meaning |``
table) and writes, in the one module layout of the framework (docs/architecture/KERNEL_AND_MODULES.md section 8.10): the pack
(``pack.yaml``, ``contracts/``, ``sutras/``, ``config/about.yaml``), ``lakes/``, ``data/needs.yaml``, ``console/plugin.yaml``,
``console/pivot-presets.yaml``, ``lenses/``, ``homes/``, ``tables/``, ``docs/help.yaml``, ``docs/knowledge/``, ``tests/`` and
``module.yaml`` and ``pom.xml``.

    python modules/<id>/tools/build_content.py        # rewrites the generated files; hand-written files are never touched
"""
from __future__ import annotations

import gzip
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import modlib  # noqa: E402

HEADER = """# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""

TYPES = {"id": "id", "text": "text", "code": "text", "date": "date", "timestamp": "timestamp", "amount": "amount", "integer": "integer",
         "flag": "boolean", "record": "record", "record list": "record list", "geometry-ref": "id", "text list": "text list"}
SYSTEM_FIELDS = [("business_date", "date", "required", "The business date the row belongs to (the partition column)"),
                 ("source", "text", "required", "Where the row came from"),
                 ("loaded_at", "timestamp", "optional", "When the loader wrote the row (set by the loader)")]


# ---------------------------------------------------------------- reading the DATA_GUIDE

def parse_guide(path: Path, kinds: list[str]) -> dict[str, list[dict]]:
    """kind -> [{name, type, presence, description}] from the field tables of the DATA_GUIDE."""
    out: dict[str, list[dict]] = {}
    cur = None
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## (\S+)( |$)", line)
        if m:
            cur = m.group(1) if m.group(1) in kinds else None
            if cur:
                out[cur] = []
            continue
        if cur and line.startswith("|") and not line.startswith("|---"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or cells[0] == "Column":
                continue
            names = [n.strip().strip("`") for n in cells[0].split(",")]
            types = [t.strip() for t in re.split(r",\s*", cells[1])]
            pres = [p.strip() for p in cells[2].split(",")]
            # a type cell such as "record list" has no comma; "amount (degrees)" keeps its unit apart
            for i, n in enumerate(names):
                t = types[i] if i < len(types) else types[-1]
                unit = None
                um = re.match(r"^([a-z ]+?)\s*\((.+)\)$", t)
                if um:
                    t, unit = um.group(1), um.group(2)
                p = pres[i] if i < len(pres) else pres[-1]
                out[cur].append({"name": n, "type": TYPES.get(t, "text"), "presence": "required" if p == "R" else "optional",
                                 "description": cells[3].replace("`", "").rstrip("."), **({"unit": unit} if unit else {})})
    return out


# ---------------------------------------------------------------- small yaml writer (no PyYAML needed to build)

def _scalar(v) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    s = str(v)
    if s == "" or re.search(r"[:#\[\]{},&*!|>'\"%@`]|^[-?\s]|\s$|^(true|false|null|yes|no|~)$|^[0-9.+-]+$", s, re.I):
        return json.dumps(s, ensure_ascii=False)
    return s


def dump(v, ind: int = 0) -> str:
    pad = "  " * ind
    if isinstance(v, dict):
        if not v:
            return "{}"
        lines = []
        for k, x in v.items():
            if isinstance(x, (dict, list)) and x:
                if isinstance(x, list) and all(not isinstance(i, (dict, list)) for i in x) and len(", ".join(map(_scalar, x))) < 100:
                    lines.append(f"{pad}{k}: [{', '.join(map(_scalar, x))}]")
                else:
                    lines.append(f"{pad}{k}:\n{dump(x, ind + 1)}")
            else:
                lines.append(f"{pad}{k}: {'[]' if x == [] else '{}' if x == {} else _scalar(x)}")
        return "\n".join(lines)
    if isinstance(v, list):
        lines = []
        for x in v:
            if isinstance(x, dict) and x:
                flow = all(not isinstance(i, (dict, list)) for i in x.values())
                if flow and len(x) <= 6:
                    lines.append(f"{pad}- {{{', '.join(f'{k}: {_scalar(i)}' for k, i in x.items())}}}")
                else:
                    body = dump(x, ind + 1).split("\n")
                    lines.append(f"{pad}- {body[0].lstrip()}")
                    lines += body[1:]
            elif isinstance(x, list) and all(not isinstance(i, (dict, list)) for i in x):
                lines.append(f"{pad}- [{', '.join(map(_scalar, x))}]")
            else:
                lines.append(f"{pad}- {_scalar(x)}")
        return "\n".join(lines)
    return pad + _scalar(v)


def put(path: Path, text: str, header: bool = True) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text((HEADER if header else "") + text.rstrip("\n") + "\n", encoding="utf-8")


def sample_row(module: Path, domain: str, kind: str, skip=("GEOJSON",)) -> dict:
    d = module / "data" / "testdata" / domain / kind
    files = sorted(d.glob("*.jsonl.gz")) if d.exists() else []
    if not files:
        return {}
    with gzip.open(files[0], "rt", encoding="utf-8") as f:
        row = json.loads(f.readline())
    return {k: v for k, v in row.items() if k not in skip and k not in ("source", "loaded_at")}


# ---------------------------------------------------------------- generators

def contract(S: dict, kind: str, K: dict, fields: list[dict]) -> str:
    fl = []
    for f in fields:
        g = {"name": f["name"], "type": f["type"], "presence": f["presence"]}
        if f.get("unit"):
            g["unit"] = f["unit"]
        g["description"] = f["description"]
        ex = K.get("examples", {}).get(f["name"])
        if ex is not None:
            g["example"] = ex
        if f["name"] in K.get("enums", {}):
            g["enum"] = K["enums"][f["name"]]
        if f["name"] in K.get("patterns", {}):
            g["pattern"] = K["patterns"][f["name"]]
        if f["name"] in K.get("links", {}):
            g["link"] = K["links"][f["name"]]
        fl.append(g)
    for n, t, p, d in SYSTEM_FIELDS:
        fl.append({"name": n, "type": t, "presence": p, "description": d})
    key = K["key"]
    val = [{"rule": "required", "fields": [f["name"] for f in fields if f["presence"] == "required"] + ["business_date", "source"]},
           {"rule": "unique", "key": key + (["business_date"] if K["dated_by"] == "business_date" and K.get("series") else []),
            "per": "business_date" if K["dated_by"] == "business_date" else "snapshot"}]
    for fld, pat in K.get("patterns", {}).items():
        val.append({"rule": "pattern", "field": fld, "pattern": pat})
    for fld, vals in K.get("enums", {}).items():
        val.append({"rule": "enum", "field": fld, "values": vals})
    for fld, kd in K.get("links", {}).items():
        val.append({"rule": "link", "field": fld, "kind": kd})
    for fld, (lo, hi) in K.get("ranges", {}).items():
        r = {"rule": "range", "field": fld}
        if lo is not None:
            r["min"] = lo
        if hi is not None:
            r["max"] = hi
        val.append(r)
    doc = {"kind": kind, "mnemonic": K["mnemonic"], "pack": S["pack"], "version": "1.0", "class": "fundamental", "status": "active",
           "title": K["label"], "description": K["description"], "source": K["source"], "grain": K["grain"], "key": key,
           "id-pattern": K["id_pattern"], "dated-by": K["dated_by"], "cadence": {"frequency": K["frequency"], "due": K["due"]},
           "binding-hint": {"lake-table": f"{S['domain']}.{kind}", "partition": ["business_date"],
                            "test-data": [f"data/testdata/{S['domain']}/{kind}"]},
           "fields": fl}
    if K.get("nested"):
        doc["nested"] = K["nested"]
    if K.get("links"):
        doc["links"] = [{"field": f, "kind": k} for f, k in K["links"].items()]
    doc["validation"] = val
    doc["notes"] = K.get("notes", [])
    doc["review"] = K.get("review", [])
    return HEADER + dump(doc)


def sutra(S: dict, kind: str, K: dict, fields: list[dict], sample: dict) -> str:
    idf = K["id_field"]
    strip = [{"label": lab, "bind": f"$.{f}", **({"fmt": fm} if fm else {}), **({"emphasis": True} if i == 0 else {})}
             for i, (lab, f, fm) in enumerate(K["strip"])]
    cols = [{"label": f["name"].replace("_", " ").capitalize(), "bind": f"$.{f['name']}"}
            for f in fields if f["type"] not in ("record", "record list", "text list")][:16]
    doc = {"rachana": 1.3, "sutra": kind, "version": 1, "libraries": ["core@1"], "description": K["description"],
           "doc": {"summary": K["description"], "description": f"{K['description']} {K['grain']}", "params": {}, "emits": [], "expects": [],
                   "examples": [f"/v/{kind}/{K['example_id']}", f"{K['mnemonic']} {K['example_id']}"], "category": S["category"],
                   "tags": [S["id"], kind, "record"], "use-when": f"You have one {K['label'].lower()} (its id, or a link from another screen) and want to read it in full.",
                   "avoid-when": "You want many records of this kind side by side: use the pack's list or the BI pivot; this page shows one.",
                   "data": {"in-words": f"One {kind} record; the page reads {', '.join(f['name'] for f in fields[:8])} and more.",
                            "sample-row": sample}, "example": f"{K['mnemonic']} {K['example_id']}", "see-also": K.get("see_also", []),
                   "keywords": [S["id"], kind], "since": "0.1.0"},
           "match": {"kind": kind, "priority": 10},
           "title": {"pill": f"{S['category']} · {K['label']}", "id": f"$.{idf}", "with": f"$.{K['name_field']}"},
           "strip": strip,
           "panels": [{"id": "detail", "kind": "kv", "title": K["label"], "columns": cols}, *K.get("panels", []), {"use": "source-footer@1"}],
           "keys": {"F9": "raw"}}
    return HEADER + dump(doc)


def pack(S: dict) -> str:
    kinds = list(S["kinds"])
    own = [k for k, K in S["kinds"].items() if not K.get("table")]   # a kind with a table: names another lake's table (a table is never moved with a module)
    conn = f"{S['id']}_store"
    doc = {"pack": S["pack"], "domain": S["domain"], "version": S["version"], "code": S["code"], "title": S["title"],
           "description": S["about"], "kinds": kinds, "sutras": "sutras",
           "mnemonics": {K["mnemonic"]: {"kind": k, "label": K["label"]} for k, K in S["kinds"].items()},
           "graph": {"id-patterns": [{"pattern": K["id_pattern"][0], "kind": k} for k, K in S["kinds"].items()],
                     "fields": {f: {"kind": kd, "label": f.replace("_", " ").capitalize(), **({"scope": "pack"} if f in S.get("pack_fields", ()) else {})}
                                for K in S["kinds"].values() for f, kd in K.get("links", {}).items()},
                     "badges": {k: K["badge"] for k, K in S["kinds"].items() if K.get("badge")}},
           "connectors": {conn: {"plugin": "delta", "enabled": "${DRISHTI_LAKE_ENABLED:true}", "kinds": own,
                                 "settings": {"layout": {k: {"search": True} for k in own}, "lake": S["lake"],
                                              "lake-tables": ",".join(f"{S['domain']}.{k}" for k in own),
                                              **{f"mode.{k}": K.get("mode", "effective") for k, K in S["kinds"].items() if k in own}}},
                          **{K["table"]["connector"]: {"plugin": "delta", "enabled": "${DRISHTI_LAKE_ENABLED:true}", "kinds": [k],
                                                       "settings": {"layout": {k: {"search": True}}, "lake": K["table"]["lake"],
                                                                    "lake-tables": f"{K['table']['domain']}.{k}"}}
                             for k, K in S["kinds"].items() if K.get("table")}},
           "lake": {"tables": {**{f"{S['domain']}.{k}": {"id": K["id_field"], "promote": K["promote"], "retention": K.get("retention", 260)}
                                  for k, K in S["kinds"].items() if k in own},
                               **{f"{K['table']['domain']}.{k}": None for k, K in S["kinds"].items() if K.get("table")}}},
           "routes": {k: (S["kinds"][k]["table"]["connector"] if S["kinds"][k].get("table") else conn) for k in kinds},
           "form": {k: [{"path": f, "label": lab, "type": ty, "group": g} for f, lab, ty, g in K["form"]] for k, K in S["kinds"].items()},
           "console": {"examples": [[f"{K['mnemonic']} {K['example_id']}", K["example_text"]] for K in S["kinds"].values()]}}
    return HEADER + dump(doc)


def lake_file(S: dict) -> str:
    doc = {"lake": S["lake"], "format": "delta", "defaults": {"load-mode": "replace"},
           "tables": {f"{S['domain']}.{k}": {"uri": f"${{lake.root}}/{S['domain']}/{k}", "format": "delta", "contract": f"{k}@1",
                                             "id": K["id_field"], "promote": K["promote"], "retention": K.get("retention", 260)}
                      for k, K in S["kinds"].items() if not K.get("table")}}
    return HEADER + dump(doc)


def needs(S: dict) -> str:
    n = [{"kind": k, "contract": ">=1.0 <2", "required": False} for k in S["kinds"]]
    n += [{"kind": k, "contract": ">=1.0 <2", "required": False} for m, ks in S.get("optional_kinds", {}).items() for k in ks]
    note = "".join(f"#   {', '.join(ks)}: kinds of the {m} module (optional: the features that join to them say which data was not found)\n"
                   for m, ks in S.get("optional_kinds", {}).items())
    return HEADER + "# What the module reads: kinds and contract ranges, never where they live (the site binds them).\n" + note + dump({"needs": n})


def opens(example_id: str) -> str:
    """How a menu entry or card picks its record (conformance C19): the newest where the ids carry a date, else the first."""
    return "latest" if re.search(r"20\d{6}|20\d\d-\d\d-\d\d", example_id) else "first"


def plugin(S: dict) -> str:
    """The console part: a Sutra route, menu entry and (first three) Home card per kind, and the module's composed pages (``S["pages"]``: id, path, page
    (a file of console/pages), word, title, desc, and ``playground``: the measures ``PLAY <MEASURE>`` opens it for), each with its route, menu entry and a Home card in front; the API proxy is the generic views of
    the kinds unless ``S["api"]`` names another prefix and its entries (docs/KERNEL_AND_MODULES.md, section 9)."""
    pages = S.get("pages", [])
    routes = [{"id": P["id"], "path": P["path"], "page": P["page"], "function": P["word"], "title": P["title"],
               **({"playground": P["playground"]} if P.get("playground") else {})} for P in pages]
    routes += [{"id": K["mnemonic"].lower(), "path": f"/{S['id']}/{k}/{{id}}", "sutra": f"{S['id']}/{k}", "function": K["mnemonic"],
                "title": K["label"]} for k, K in S["kinds"].items()]
    doc = {"format": 2, "module": S["id"], "title": S["title"], "routes": routes,
           "menus": [{"menu": S["menu"], "label": P["title"], "route": P["id"], "icon": P.get("icon", S["icon"]), "desc": P["desc"]} for P in pages]
           + [{"menu": S["menu"], "label": K["label"], "route": K["mnemonic"].lower(), "open": opens(K["example_id"]), "icon": S["icon"],
               "desc": K["description"]} for K in S["kinds"].values()],
           "home": {"cards": [{"title": P["title"], "route": P["id"], "cmd": P["word"]} for P in pages]
                    + [{"title": K["label"], "route": K["mnemonic"].lower(), "open": opens(K["example_id"]), "cmd": K["mnemonic"]}
                       for K in list(S["kinds"].values())[:3]]},
           "api": S.get("api") or {"prefix": "views", "proxy": [f"GET /{k}/{{id}}" for k in S["kinds"]]}}
    return HEADER + dump(doc)


def presets(S: dict) -> str:
    out = {}
    for p in S.get("presets", []):
        out[p["id"]] = {"title": p["title"], "word": p["word"], "source": p["source"], "view": p["id"] + "-default",
                        "views": [{"id": p["id"] + "-default", "name": p["title"], "detail": p["detail"], "rows": p["rows"], "columns": p.get("columns", []),
                                   "values": [{"measure": m, "as": m} for m in p["values"]]}]}
    return HEADER + dump({"presets": out})


def lens(S: dict) -> str:
    doc = {"edition": S["id"], "title": S["lens_title"], "description": S["lens_about"],
           "menus": {"top": [S["menu"], "views", "bi", "admin", "help"], "views": ["terminal", "search", "forms", "functions", "datamap", "data", "reports"],
                     "help": ["help-centre", "knowledge", "about"], "footer": ["help", "about", "release-notes"],
                     "placeholder": S["placeholder"]},
           "home": {"home": S["home"], "sections": {"stats": "off", "grammar": "off", "pipeline": "off", "capabilities": "off", "views": "off"}},
           "quality": {"stale-days": S.get("stale_days", 3)}}
    return HEADER + dump(doc)


def home(S: dict) -> tuple[str, str]:
    h = S["home"]
    doc = {"home": h, "title": S["title"], "description": S["home_about"], "modules": [S["id"]], "template": "home@1", "arrange": "allow",
           "measures": f"{h}.measures.yaml", "layout": "wall",
           "layouts": {"wall": {"columns": [5, 4, 3], "areas": ["watch watch attention", "days days health", "log visit visit"],
                                "large": {"columns": [5, 4, 3, 4], "areas": ["watch watch attention visit", "days days health visit", "log log log log"]},
                                "panels": {"watch": ["watchlist"], "attention": ["exceptions", "needs"], "days": ["table-days"],
                                           "health": ["health"], "log": ["load-log"], "visit": ["activity"]}}}}
    meas = {"home": h, "reference": {"cut-off": "17:00", "zone": "site", "day": "previous-business-day"},
            "kpis": [{"label": "Tables tracked", "engine": "platform", "measure": "KINDS", "fmt": "count", "open": "LOADS"},
                     {"label": "Tables behind", "engine": "platform", "measure": "KINDS_BEHIND", "of": "KINDS", "fmt": "count", "open": "LOADS"},
                     {"label": "Loads today", "engine": "platform", "measure": "LOADS_TODAY", "fmt": "count", "open": "LOADS"},
                     {"label": "Failed today", "engine": "platform", "measure": "LOADS_FAILED", "fmt": "count", "open": "LOADS"}],
            "follow": [], "events": ["load"],
            "exceptions": [{"when": "load-failed", "severity": "high", "text": "{subject} failed the load check", "open": "LOADS"},
                           {"when": "kind-gap", "severity": "low", "text": "{subject} misses {value} business days", "open": "LOADS {subject}"},
                           {"when": "kind-behind", "severity": "low", "text": "{subject} is {value} business days behind", "open": "LOADS {subject}"}],
            "mnemonics": [{"mnemonic": K["mnemonic"], "about": K["label"]} for K in S["kinds"].values()] + [{"mnemonic": "LOADS", "about": "Data loads and their state"}]}
    return HEADER + dump(doc), HEADER + dump(meas)


def bi(S: dict) -> dict[str, str]:
    """tables/<domain>/<name>.table.yaml and <model>.model.yaml from S['bi']."""
    out = {}
    for t in S["bi"]["tables"]:
        cols = {c: {"path": f"$.{c}", "type": ty, **({"format": fm} if fm else {})} for c, ty, fm in t["columns"]}
        out[f"{t['name']}.table.yaml"] = HEADER + dump({"rachana": 3, "table": f"bi.{t['name']}", "version": "1.0.0", "title": t["title"],
                                                         "description": t["description"], "tags": [S["id"]],
                                                         "from": {"kind": t["kind"]}, **({"rows": t["rows"]} if t.get("rows") else {}), "columns": cols,
                                                         "refresh": {"on-load": True}, "materialize": "on-load"})
    for m in S["bi"]["models"]:
        out[f"{m['name']}.model.yaml"] = HEADER + dump({"rachana": 3, "model": m["name"], "version": "1.0.0", "title": m["title"],
                                                         "description": m["description"], "tags": [S["id"]],
                                                         "tables": {a: {"table": f"bi.{n}", "role": r} for a, n, r in m["tables"]},
                                                         **({"relationships": m["relationships"]} if m.get("relationships") else {}),
                                                         "measures": {k: {"expr": e, **({"format": f} if f else {}), "description": d} for k, e, f, d in m["measures"]}})
    return out


def glossary(S: dict) -> str:
    doc = {"domains": {S["id"]: {"page": f"{S['id']}.md", "title": S["title"]}},
           "terms": [{"term": t, "domain": S["id"], "meaning": m, **({"synonyms": sy} if sy else {}), **({"command": c} if c else {})}
                     for t, m, sy, c in S["glossary"]]}
    return HEADER + dump(doc)


def knowledge_page(S: dict) -> str:
    lines = [f"# {S['title']}", "", S["about"], "", "## Kinds", ""]
    lines += [f"- **{K['label']}** (`{K['mnemonic']}`, kind `{k}`): {K['description']}" for k, K in S["kinds"].items()]
    for title, body in S.get("knowledge", []):                 # optional: sections a module adds for Ask (its method, where its figures come from)
        lines += ["", f"## {title}", "", *body]
    lines += ["", "## Glossary", ""]
    lines += [f"- **{t}**: {m}" for t, m, _, _ in S["glossary"]]
    return "\n".join(lines) + "\n"


def about(S: dict) -> str:
    doc = {"about": 1, "intro": {"refresh": "; ".join(f"tools/{s}" for s in S["refresh_scripts"]),
                                 "sources": [{"name": n, "licence": lic, "internal-only": internal, "used-for": used} for n, lic, internal, used in S["sources"]],
                                 "sections": {"What it is": S["about"], "Data sources and licences": S["licences"]}}}
    if S.get("about_kinds"):                             # the About text and glossary of a kind's page (its explain)
        doc = {"about": 1, "kinds": S["about_kinds"], "intro": doc["intro"]}
    return HEADER + dump(doc)


def acceptance(S: dict) -> str:
    # "is loaded": the console's page of the module's commands (signed in; 404 when the module is not loaded or not the person's): a route that exists
    chk = [{"name": f"{S['id']} is loaded", "get": f"/modules/{S['id']}/commands"}] + list(S.get("acceptance", []))
    return HEADER + dump({"acceptance": {"checks": chk}})


def help_yaml(S: dict) -> str:
    return HEADER + dump({"sections": [{"id": S["id"], "title": S["title"],
                                        "pages": [{"title": f"{S['id']}: the guide", "file": "GUIDE.md"}, {"title": f"{S['id']}: the tutorial", "file": "TUTORIAL.md"}, {"title": f"{S['id']}: the data guide", "file": "DATA_GUIDE.md"}]}]})


def module_yaml(S: dict) -> str:
    doc = {"format": 1, "id": S["id"], "version": S["version"], "title": S["title"], "about": S["about"], "domain": S["domain"],
           "origin": "first-party", "publisher": {"id": "drishti", "name": "Ashutosh Sinha"}, "licence": {"feature": S["id"]},
           "kernel": S.get("kernel", ">=1.0 <2.0"), "rachana": ">=1.0", "contracts": ">=1.0", "plugin-api": ">=2.0", "elements": ">=5.0 <6",
           "landing": S["landing"],
           **({"requires": {**S.get("requires", {}), "optional": S["optional"]}} if S.get("optional") else {"requires": S["requires"]} if S.get("requires") else {}),
           "provides": {"kinds": {S["pack"]: list(S["kinds"])}}, "packs": {"folder": "packs", "list": [S["pack"]]},
           "data": {"needs": "data/needs.yaml"},
           "console": {"plugin": "console/plugin.yaml", "pivot-presets": "console/pivot-presets.yaml"},
           "functions": [{"word": P["word"]} for P in S.get("pages", [])] + [{"word": K["mnemonic"]} for K in S["kinds"].values()],
           "cli": [f"cli/{S['id'].replace('-', '_')}_cli.py"], "lenses": f"lenses/{S['id']}.yaml",
           "home": {"home": S["home"], "file": f"homes/{S['home']}.home.yaml"},
           "docs": {"readme": "README.md", "help": "docs/help.yaml", "guides": ["docs/GUIDE.md", "docs/DATA_GUIDE.md"], "tutorials": ["docs/TUTORIAL.md"],
                    "knowledge": f"docs/knowledge/{S['id']}.md", "glossary": "docs/knowledge/glossary.yaml"},
           "resources": {"memory-mb": 64}}
    import yaml
    return HEADER + dump(doc).rstrip("\n") + "\n" + modlib.proofs_block(yaml.safe_load(pack(S)))


def checked(module: Path) -> int:
    """``--check``, read-only: copies the module (with the repository's tools/ and sdk.pin) into a temporary folder, runs the same generator there without
    ``--check``, lists every file that differs (path), and returns 1 on a difference. The module itself is never written, not even to be put back."""
    import shutil
    import subprocess
    import tempfile

    def snap(root: Path) -> dict:
        return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts and "target" not in p.parts}
    repo = module.parent.parent
    skip = shutil.ignore_patterns("__pycache__", "target")
    with tempfile.TemporaryDirectory(prefix="drishti-check-") as tmp:
        work = Path(tmp)
        (work / "modules").mkdir()
        shutil.copytree(module, work / "modules" / module.name, ignore=skip)
        shutil.copytree(repo / "tools", work / "tools", ignore=skip)
        if (repo / "sdk.pin").is_file():
            shutil.copy2(repo / "sdk.pin", work / "sdk.pin")
        script = work / "modules" / module.name / "tools" / "build_content.py"
        argv = [a for a in sys.argv[1:] if a != "--check"]
        done = subprocess.run([sys.executable, "-B", str(script), *argv], cwd=work, capture_output=True, text=True, check=False)
        if done.returncode != 0:
            print(f"{module.name}: the generator failed in the check copy\n{done.stdout}{done.stderr}", file=sys.stderr)
            return 2
        before, after = snap(module), snap(work / "modules" / module.name)
    diff = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    for k in diff:
        print(f"{module.name}: {k} is out of step with tools/build_content.py")
    return 1 if diff else 0


def catalogue(S: dict, module: Path) -> dict:
    """The authored sections of the module's functions.yaml, from the specification and the module's own CLI file (calc and engines come from the code)."""
    code = modlib.code(S["id"])
    cli = module / "cli" / f"{code}_cli.py"
    cmds = []
    for c in re.findall(r'(?<!groups)\.add_parser\(\s*"([^"]+)"', cli.read_text(encoding="utf-8") if cli.is_file() else ""):
        if c not in cmds and c != S["id"]:
            cmds.append(c)
    api = S.get("api")
    doc = {"functions": [{"word": P["word"], "about": P["title"], "opens": f"page:{P['id']}"} for P in S.get("pages", [])]
           + [{"word": K["mnemonic"], "about": K["label"], "opens": f"kind:{k}"} for k, K in S["kinds"].items()],
           "pivot-words": [p["word"] for p in S.get("presets", [])],
           "cli": {"group": S["id"], "file": f"cli/{code}_cli.py", "commands": cmds},
           "api": [f"{e.split()[0]} /m/{S['id']}/api{e.split()[1]}" for e in api["proxy"]] if api else [f"GET /m/{S['id']}/api/<kind>/{{id}}"]}
    if S.get("tools"):
        doc["tools"] = S["tools"]
    return doc


def standard_names(S: dict) -> dict:
    """The standard's two names (docs/MODULE_STANDARD.md, section 3): the pack, lens, Home and landing take the id, the lake form the domain."""
    S["pack"], S["home"], S["lake"] = S["id"], S["id"], S["domain"]
    S["landing"] = f"home:{S['id']}"
    return S


def generate(S: dict, module: Path, guide: Path, sdk_pin: str) -> None:
    if "--check" in sys.argv[1:]:
        raise SystemExit(checked(module))
    standard_names(S)
    fields = parse_guide(guide, list(S["kinds"]))
    pk = module / "packs" / S["pack"]
    for k, K in S["kinds"].items():
        if K.get("owned"):                          # its contract and Sutra are written by people (a kind moved in whole): kept as they are
            continue
        put(pk / "contracts" / f"{k}.contract.yaml", contract(S, k, K, fields[k] + K.get("extra_fields", []))[len(HEADER):])
        put(pk / "sutras" / f"{k}.v1.sutra.yaml", sutra(S, k, K, fields[k], sample_row(module, S["domain"], k))[len(HEADER):])
    put(pk / "pack.yaml", pack(S)[len(HEADER):])
    put(pk / "config" / "about.yaml", about(S)[len(HEADER):])
    put(module / "lakes" / f"{S['lake']}.yaml", lake_file(S)[len(HEADER):])
    put(module / "data" / "needs.yaml", needs(S)[len(HEADER):])
    put(module / "console" / "plugin.yaml", plugin(S)[len(HEADER):])
    put(module / "console" / "pivot-presets.yaml", presets(S)[len(HEADER):])
    put(module / "lenses" / f"{S['id']}.yaml", lens(S)[len(HEADER):])
    h, m = home(S)
    put(module / "homes" / f"{S['home']}.home.yaml", h[len(HEADER):])
    put(module / "homes" / f"{S['home']}.measures.yaml", m[len(HEADER):])
    for name, text in bi(S).items():
        put(module / "tables" / S["domain"] / name, text[len(HEADER):])
    put(module / "docs" / "knowledge" / "glossary.yaml", glossary(S)[len(HEADER):])
    (module / "docs" / "knowledge" / f"{S['id']}.md").write_text(knowledge_page(S), encoding="utf-8")
    put(module / "docs" / "help.yaml", help_yaml(S)[len(HEADER):])
    put(module / "tests" / f"{S['id']}.acceptance.yaml", acceptance(S)[len(HEADER):])
    put(module / "module.yaml", module_yaml(S)[len(HEADER):])
    modlib.write_poms(S["id"], S["version"], base=module)
    (module / "cli").mkdir(exist_ok=True)
    (module / "cli" / f"{S['id'].replace('-', '_')}_cli.py").write_text(cli_py(S), encoding="utf-8")
    import functions_doc
    functions_doc.sync(S["id"], catalogue(S, module))
    functions_doc.run([S["id"]], check=False)         # the generated COMMANDS tables of the README and GUIDE


#: the change every module made from the one template carries in its next version (README "Changes")
HOME_FIX = ("The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the "
            "page draws itself, which made the Home refuse to open.")
CLI_FIX = ("The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop "
           "with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the "
           "pack declares (promoted columns) and stops on the loader's first non-zero exit code.")
HOME_AND_CLI_FIX = HOME_FIX + " " + CLI_FIX


def changes_table(changes) -> list[str]:
    """The README's "Changes" section: one row per version, newest first; nothing when the module lists none."""
    if not changes:
        return []
    return ["## Changes", "", "| Version | What changed |", "|---|---|", *[f"| {v} | {t} |" for v, t in changes], ""]


CLI_TEMPLATE = '''\"\"\"The ``@ID@`` command group of the @ID@ module (module.yaml ``cli:``): the module's kinds and command words, one record, the module's
test data loaded into a Delta lake, and a check of that data against the module's contracts@RULES_WORDS@.

    drishti.py @ID@ kinds
    drishti.py @ID@ lookup <kind> <id> [--json]
    drishti.py @ID@ build --lake <name or folder> [--only <kind>] [--dry-run]
    drishti.py @ID@ verify [--only <kind>]
@TALLY_DOC@
@CLI_EXTRA_DOC@
Nothing here names a folder: the module's own folder is where this file is installed (or, read straight out of its package, the package:
its data files and packs are unpacked into a scratch folder for the command and removed after), the lake is the one you name.
\"\"\"
import argparse
import contextlib
import gzip
import json
import re
import subprocess
import sys
import tempfile
import urllib.parse
import zipfile
from pathlib import Path

DOMAIN = "@DOMAIN@"
KINDS = @KINDS@
RULES = @RULES@


def _package():
    \"\"\"The package (.dmod) this file was read from (the framework imports a module's commands straight out of it: ``<x>.dmod!/cli/...``), else None.\"\"\"
    head, bang, _ = str(__file__).partition(".dmod!")
    return Path(head + ".dmod") if bang else None


@contextlib.contextmanager
def _home():
    \"\"\"The module's folder: where this file is installed; for a package, its data files and packs unpacked into a scratch folder (TMPDIR), removed after.\"\"\"
    pkg = _package()
    if pkg is None:
        yield Path(__file__).resolve().parent.parent
        return
    with tempfile.TemporaryDirectory(prefix=f"{DOMAIN}-module-") as tmp, zipfile.ZipFile(pkg) as z:
        names = [n for n in z.namelist() if n.startswith(("data/testdata/", "packs/")) and not n.endswith("/")]
        z.extractall(tmp, names)                  # extractall keeps every name inside tmp
        yield Path(tmp)


def _files(home, kind):
    return sorted((home / "data" / "testdata" / DOMAIN / kind).glob("*.jsonl*"))


def _all_files(home, kinds, CliError):
    \"\"\"{kind: its data files}; refuses (exit 1) when the kinds asked for have no data file at all, naming where it looked.\"\"\"
    out = {k: _files(home, k) for k in kinds}
    if not any(out.values()):
        raise CliError(f"no data files of {', '.join(kinds)} under {home / 'data' / 'testdata' / DOMAIN} (module read from {_package() or home})", 1)
    return out


def _read(f):
    op = gzip.open if f.suffix == ".gz" else open
    with op(f, "rt", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                yield json.loads(line)


def _rows(home, kind):
    \"\"\"(file, row) of every data row of the kind, file by file.\"\"\"
    for f in _files(home, kind):
        for r in _read(f):
            yield f, r


def _rule_message(rule, r):
    \"\"\"What a row breaks of one of the module's rules (differ, order, present; ``when`` limits it to some values), else None.\"\"\"
    w = rule.get("when")
    if w and r.get(w[0]) not in w[1]:
        return None
    a, b = r.get(rule["a"]), r.get(rule.get("b", "_"))
    if rule["type"] == "differ" and a is not None and b is not None and a == b:
        return rule.get("text") or f"{rule['a']} and {rule['b']} must differ"
    if rule["type"] == "order" and a is not None and b is not None and a > b:
        return rule.get("text") or f"{rule['a']} must not be after {rule['b']}"
    if rule["type"] == "present" and r.get(rule["a"]) is None:
        return rule.get("text") or f"{rule['a']} must be present"
    return None


def _pack_of(home, kind, CliError):
    \"\"\"The module's pack folder that declares the kind: lake build lays the table out as that pack declares (promoted columns, key, domain).\"\"\"
    import yaml
    for y in sorted((home / "packs").glob("*/pack.yaml")):
        if kind in ((yaml.safe_load(y.read_text(encoding="utf-8")) or {}).get("kinds") or []):
            return y.parent
    raise CliError(f"no pack of the module declares the kind {kind} (looked in {home / 'packs'})", 1)


def _row_id(pack, kind):
    \"\"\"The field that identifies one record of the kind, as lake build takes it (one field): the pack's table id (``lake: tables:
    <domain>.<kind>: id:``, the same as a named lake's file), else the kind's key when that is one field, else None (lake build decides).\"\"\"
    import yaml
    m = yaml.safe_load((pack / "pack.yaml").read_text(encoding="utf-8")) or {}
    tables = (m.get("lake") or {}).get("tables") or {}
    entry = tables.get(f"{DOMAIN}.{kind}") or tables.get(kind) or {}
    key = KINDS[kind][1]
    return entry.get("id") or (key if "+" not in key else None)


def _settings_args():
    \"\"\"``--settings`` as this drishti.py run was given it (with its profiles): the child lake build reads the same settings files.\"\"\"
    javacmd = sys.modules.get("javacmd")          # drishti.py's own record of the settings files it was started with
    named = javacmd.settings()[0] if javacmd is not None and hasattr(javacmd, "settings") else ""
    return ["--settings", named] if named else []


def register(groups, srv, ctx):
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]
    q = lambda s: urllib.parse.quote(s, safe="")   # noqa: E731

    def cmd(a, extra):
        c = a.@ID_VAR@_cmd
        if c == "kinds":
            for k, (word, key, label) in KINDS.items():
                print(f"{word:8} {k:@KW@} key {key:@KEYW@} {label}")
            return 0
        if c == "lookup":
            res = Api.from_args(a).json("GET", f"/api/v1/views/{q(a.kind)}/{q(a.id)}")
            if a.json:
                say_json(res)
            else:
                for k, v in (res.get("record") or res).items():
                    print(f"{k}: {v}")
            return 0
        with _home() as home:
@TALLY_HANDLER@
@CLI_EXTRA_HANDLER@
            kinds = [a.only] if a.only else list(KINDS)
            files = _all_files(home, kinds, CliError)
            if c == "verify":
                bad = 0
                for k in kinds:
                    n, key, seen = 0, KINDS[k][1].split("+"), set()
                    for f in files[k]:
                        for r in _read(f):
                            n += 1
                            ident = tuple(r.get(x) for x in key)                        # a key is unique within its business date
                            if None in ident or (ident, r.get("business_date")) in seen:
                                bad += 1
                                print(f"{k}: row {n}: missing or repeated key {key}")
                            seen.add((ident, r.get("business_date")))
                            if not r.get("business_date") or not r.get("source"):
                                bad += 1
                                print(f"{k}: row {n}: business_date or source missing")
                            for rule in RULES.get(k, []):
                                m = _rule_message(rule, r)
                                if m:
                                    bad += 1
                                    print(f"{k}: row {n}: {m}")
                    print(f"{k}: {n} rows checked" + ("" if files[k] else " (no data file)"))
                return 1 if bad else 0
            if c == "build":
                # the one loader, as every load runs it: the pack's layout (promoted columns, key), the settings files this run was given, its exit code
                drishti = Path(ctx["root"]) / "tools" / "drishti.py"
                for k in kinds:
                    if not files[k]:
                        print(f"{k}: no data file, nothing to load")
                    pack = _pack_of(home, k, CliError) if files[k] else None
                    rid = _row_id(pack, k) if pack else None       # the whole record id: never one part of a compound key
                    for f in files[k]:
                        date = re.search(r"(\\d{4}-\\d{2}-\\d{2})", f.name).group(1)
                        cmd_l = [sys.executable, str(drishti), *_settings_args(), "lake", "build", "--from", str(f), "--lake", a.lake,
                                 "--pack", str(pack), "--domain", DOMAIN, "--kind", k, *(["--key", rid] if rid else []),
                                 "--as-of", date, "--mode", "overwrite-dates", "-q"]
                        print(" ".join(cmd_l) if a.dry_run else f"{k} {date}")
                        if not a.dry_run:
                            rc = subprocess.run(cmd_l).returncode
                            if rc != 0:
                                raise CliError(f"lake build of {k} {date} failed with exit code {rc} (lake build: 1 a failure, 2 rows rejected, 3 the table locked)", rc)
                return 0
        return 2

    p = groups.add_parser("@ID@", help="@TITLE@: its kinds and words, one record, load the module's test data into a lake, verify it",
                          description=__doc__.split("\\n\\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="@ID_VAR@_cmd", required=True)
    sub.add_parser("kinds", help="the module's kinds, command words and keys")
    lk = sub.add_parser("lookup", help="one record, as you", parents=[srv])
    lk.add_argument("kind", choices=list(KINDS))
    lk.add_argument("id")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini) or a lake folder")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    v = sub.add_parser("verify", help="check the test data: keys present and unique, business_date and source set@RULES_WORDS2@")
    v.add_argument("--only", choices=list(KINDS))
@TALLY_PARSER@
@CLI_EXTRA_PARSERS@
    p.set_defaults(func=cmd, cmd=None)
'''

#: the tally command (a count of a kind's test rows by a field, and a sum of another), for the modules that offer it
CLI_TALLY = {
    "doc": "    drishti.py @ID@ tally <kind> --by <FIELD> [--sum <FIELD>]",
    "handler": '''            if c == "tally":
                tot = {}
                for f, r in _rows(home, a.kind):
                    key = str(r.get(a.by))
                    n, s = tot.get(key, (0, 0.0))
                    tot[key] = (n + 1, s + (float(r.get(a.sum) or 0) if a.sum else 0.0))
                for key, (n, s) in sorted(tot.items(), key=lambda kv: -kv[1][0]):
                    print(f"{key:28} {n:7d}" + (f" {s:18,.2f}" if a.sum else ""))
                return 0''',
    "parsers": '''    t = sub.add_parser("tally", help="count the test rows of a kind by a field (and add up another)")
    t.add_argument("kind", choices=list(KINDS))
    t.add_argument("--by", required=True, help="a column of the kind")
    t.add_argument("--sum", help="a numeric column to add up")''',
}


def cli_py(S: dict, rules: dict | None = None, tally: bool = False, extra: dict | None = None, widths=(14, 14)) -> str:
    """The module's command line (cli/<id>_cli.py): the one template of every module. ``rules``: {kind: [rule]} verify checks; ``tally``: the
    tally command; ``extra``: commands of the module's own ({doc, handler, parsers}: the handler, written at the depth of ``cmd``'s body, runs inside the module
    folder's ``with`` as ``home``; ``_rows(home, kind)`` gives its rows)."""
    kinds = {k: (K["mnemonic"], "+".join(K["key"]), K["label"]) for k, K in S["kinds"].items()}
    t = CLI_TEMPLATE.replace("@ID_VAR@", S["id"].replace("-", "_")).replace("@ID@", S["id"]).replace("@DOMAIN@", S["domain"]).replace("@TITLE@", S["title"])
    t = t.replace("@KINDS@", json.dumps(kinds, indent=4)).replace("@RULES@", json.dumps(rules or {}, indent=4))
    t = t.replace("@KW@", str(widths[0])).replace("@KEYW@", str(widths[1]))
    t = t.replace("@RULES_WORDS@", " and rules" if rules else "").replace("@RULES_WORDS2@", ", the module's rules" if rules else "")
    ex = extra or {}
    for mark, text in (("@TALLY_DOC@", CLI_TALLY["doc"] if tally else ""), ("@TALLY_HANDLER@", CLI_TALLY["handler"] if tally else ""),
                       ("@TALLY_PARSER@", CLI_TALLY["parsers"] if tally else ""), ("@CLI_EXTRA_DOC@", ex.get("doc", "").rstrip("\n")),
                       ("@CLI_EXTRA_HANDLER@", "\n".join("    " + x if x.strip() else x for x in ex.get("handler", "").split("\n")) if ex.get("handler") else ""),
                       ("@CLI_EXTRA_PARSERS@", ex.get("parsers", ""))):
        t = t.replace(mark + "\n", (text.replace("@ID@", S["id"]) + "\n") if text else "")
    if tally or ex.get("handler"):                        # tally and a module's own commands name no --only
        t = t.replace("            kinds = [a.only] if a.only else list(KINDS)\n", "            kinds = [a.only] if getattr(a, \"only\", None) else list(KINDS)\n")
    tables = {k: K["table"] for k, K in S["kinds"].items() if K.get("table")}
    if tables:                                            # kinds read from another lake's table: their files load into that lake, by --only
        t = t.replace("\n\ndef _files(home, kind):", "\n#: kinds read from a table of another lake (the table keeps its folder): {kind: {lake, domain}}\n"
                      f"TABLES = {json.dumps({k: {'lake': v['lake'], 'domain': v['domain']} for k, v in tables.items()})}\n\n\ndef _files(home, kind):")
        t = re.sub(r"(            kinds = \[a\.only\] if [^\n]+\n)", lambda m: m.group(1) + """            if c == "build" and not getattr(a, "only", None):
                for k in [k for k in kinds if k in TABLES]:
                    print(f"{k}: not loaded here; it is a table of the lake {TABLES[k]['lake']}: build --lake <that lake> --only {k}")
                kinds = [k for k in kinds if k not in TABLES]
""", t, count=1)
        # the lake domain of its table; the files stay in the module folder
        t = t.replace('"--domain", DOMAIN, "--kind"', '"--domain", TABLES.get(k, {}).get("domain", DOMAIN), "--kind"')
    return HEADER.replace("# ", "# ").rstrip("\n") + "\n" + t


# ---------------------------------------------------------------- a new module from a template module

TEMPLATE_ID = "sa_cva_py"
TEMPLATE_PACKAGE = "sa_cva"
TEMPLATE_ENGINE_PREFIX = "sa-cva"
TEMPLATE_WORDS = ("CVASN", "CVAEX", "SACVA", "BACVA", "SACVB", "CVAPLAY")       # command words and id prefixes: unique across modules, so the copy prefixes its code
_SKIP = {"__pycache__", "target", ".pytest_cache"}
_TEXT = {".py", ".md", ".yaml", ".yml", ".xml", ".java", ".txt", ".json", ".ini", ".cfg", ".html", ".js", ".css"}
PROVENANCE = "> Created from the SAMPLE module sa_cva_py by `python tools/modgen.py new --from sa_cva_py`: replace the sample's maths, parameters, kinds and words with yours."


class NewModuleError(ValueError):
    """A refusal in words: the id is not a module id, the template is missing or the new module already exists."""


def new_module(home: Path, src: str, new: str, engine_prefix: str | None = None, package: str | None = None, regenerate: bool = True) -> Path:
    """Copies ``modules/<src>`` to ``modules/<new>`` under ``home`` and renames the module id, the Python package, the engine ids and the command words (a short
    code of the id in front of each; in file names and in text), adds the catalogue row, then regenerates the sample data, the contents and the engine files
    (descriptors and settings). The new module is all Python: no Java, no pom, no Maven step. Returns the new folder."""
    import shutil
    import subprocess
    if not re.fullmatch(r"(?=.*[a-z])[a-z0-9_]+_py", new):
        raise NewModuleError(f"the module id {new!r} must use only a-z, 0-9 and _, with a letter, and end in _py (a module written in Python)")
    base = new[:-3]
    package = package or base
    engine_prefix = engine_prefix or base.replace("_", "-")
    if not re.fullmatch(r"[a-z][a-z0-9_]*", package) or not re.fullmatch(r"[a-z][a-z0-9-]*", engine_prefix):
        raise NewModuleError(f"the package {package!r} must be a Python name and the engine prefix {engine_prefix!r} lower-case words joined by hyphens")
    source, target = home / "modules" / src, home / "modules" / new
    if not (source / "module.yaml").is_file():
        raise NewModuleError(f"the template module {src} is not in {home / 'modules'}")
    if target.exists() or new == src:
        raise NewModuleError(f"the module {new} already exists in {home / 'modules'}: pick another id")
    if src != TEMPLATE_ID:
        raise NewModuleError(f"only the module {TEMPLATE_ID} is a template so far (asked for {src})")
    pairs = [(TEMPLATE_ID, new), (TEMPLATE_PACKAGE, package), (TEMPLATE_ENGINE_PREFIX, engine_prefix)]

    code = base.upper().replace("_", "")[:4]

    def rename(text: str) -> str:
        for w in TEMPLATE_WORDS:
            text = re.sub(rf"(?<![A-Za-z0-9_]){w}(?![A-Za-z0-9_])", code + w, text)
        for old, to in pairs:
            text = re.sub(rf"(?<![A-Za-z0-9_]){re.escape(old)}(?![A-Za-z0-9])", to, text) if old != TEMPLATE_ID else text.replace(old, to)
        return text
    for p in sorted(source.rglob("*")):
        rel = p.relative_to(source)
        if any(x in _SKIP for x in rel.parts) or p.suffix in (".jar", ".dmod"):     # a built package stays with the template
            continue
        out = target / Path(*[rename(x) for x in rel.parts])
        if p.is_dir():
            out.mkdir(parents=True, exist_ok=True)
        elif p.suffix in _TEXT:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(rename(p.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        else:
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, out)
    readme = target / "README.md"
    text = readme.read_text(encoding="utf-8")
    head, _, rest = text.partition("\n# ")
    title, _, body = rest.partition("\n")
    readme.write_text(f"{head}\n# {title}\n\n{PROVENANCE}\n{body}", encoding="utf-8")
    cat = home / "catalogue.yaml"
    if cat.is_file():
        rows = [ln for ln in cat.read_text(encoding="utf-8").splitlines() if re.match(rf"\s*- \{{id: {src},", ln)]
        if rows:
            row = rows[0].replace(f"id: {src},", f"id: {new},", 1)
            cat.write_text(cat.read_text(encoding="utf-8").replace(rows[0], rows[0] + "\n" + row, 1), encoding="utf-8")
    if regenerate:
        env = {**__import__("os").environ, "PYTHONDONTWRITEBYTECODE": "1"}
        for script in ("generate_data.py", "build_content.py", "refresh_engines.py"):
            done = subprocess.run([sys.executable, "-B", str(target / "tools" / script)], cwd=home, capture_output=True, text=True, env=env, check=False)
            if done.returncode != 0:
                raise NewModuleError(f"{script} failed in the new module:\n{done.stdout}{done.stderr}")
    return target


def regenerate_cli(repo: Path, ids=None) -> list[Path]:
    """Each module's cli/<id>_cli.py written again from the one template (cli_py) and the specification its tools/build_content.py holds,
    prepared as its generator prepares it (modgen_fin's defaults, or standard_names). A module whose command line is its own (its
    build_content says so: CLI_OWN = True) is left as it is; one whose content is not field-table generated gives its command line's
    specification as CLI ({id, domain, title, kinds: {kind: {mnemonic, key, label}}, widths})."""
    import runpy
    out = []
    for bc in sorted(repo.glob("modules/*/tools/build_content.py")):
        mid = bc.parent.parent.name
        if ids and mid not in ids:
            continue
        for name in [n for n, m in list(sys.modules.items()) if str(getattr(m, "__file__", "") or "").startswith(str(repo / "modules"))]:
            del sys.modules[name]                         # each module's own helpers (generate_data, ...) are its own: none carries over
        sys.path.insert(0, str(bc.parent))
        try:
            g = runpy.run_path(str(bc), run_name="modgen_cli")
        finally:
            sys.path.remove(str(bc.parent))
        S = g.get("S")
        if g.get("CLI_OWN") or not (bc.parent.parent / "cli" / f"{mid}_cli.py").is_file():
            continue
        if isinstance(g.get("CLI"), dict):                # a module whose content is not field-table generated names its command line's spec
            spec = dict(g["CLI"])
            text = cli_py(spec, widths=tuple(spec.get("widths") or (14, 14)))
            S = spec
        elif not isinstance(S, dict):
            continue
        elif "mf" in g:                                     # a modgen_fin module: its rules, tally and commands of its own
            g["mf"].defaults(S)
            text = g["mf"].cli_py(S)
        else:
            standard_names(S)
            text = cli_py(S)
        f = bc.parent.parent / "cli" / f"{S['id'].replace('-', '_')}_cli.py"
        f.write_text(text, encoding="utf-8")
        out.append(f)
    return out


def main(argv=None) -> int:
    import argparse
    import os
    ap = argparse.ArgumentParser(prog="modgen.py", description="Module content tools.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="a new Python module copied from the template module")
    n.add_argument("--from", dest="src", default=TEMPLATE_ID, help="the template module (default sa_cva_py)")
    n.add_argument("--id", required=True, help="the new module id: a-z, 0-9, _ and ending in _py")
    n.add_argument("--engine-id", help="the prefix of the engine ids (default: the id without _py, with hyphens)")
    n.add_argument("--package", help="the Python package (default: the id without _py)")
    n.add_argument("--home", help="the drishti-modules checkout (default: $DRISHTI_MODULES_HOME, else this repository)")
    n.add_argument("--no-regenerate", action="store_true", help="copy and rename only")
    c = sub.add_parser("cli", help="write each module's command line (cli/<id>_cli.py) again from the one template and the module's specification")
    c.add_argument("ids", nargs="*", help="module ids (default: every module whose tools/build_content.py holds its specification)")
    a = ap.parse_args(argv)
    if a.cmd == "cli":
        for t in regenerate_cli(Path(__file__).resolve().parent.parent, a.ids):
            print(f"wrote {t}")
        return 0
    home = Path(a.home or os.environ.get("DRISHTI_MODULES_HOME") or Path(__file__).resolve().parent.parent)
    try:
        t = new_module(home, a.src, a.id, a.engine_id, a.package, not a.no_regenerate)
    except NewModuleError as e:
        print(f"refused: {e}", file=sys.stderr)
        return 2
    print(f"created {t}\nnext: python tools/test_module_layout.py --report; edit python/{a.package or a.id[:-3]}/maths.py and the parameter file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
