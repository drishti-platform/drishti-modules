# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Builder of the finance and financial-crime modules (batch 4), on top of ``modgen.py`` (build-time only; the output is committed).

A module of this batch keeps one specification (``modules/<id>/tools/build_content.py``: kinds written as small field tables) and one
seeded generator (``modules/<id>/tools/generate_data.py``). ``run(S, module, gen)`` does, in order: the sample data (when absent),
the module's documents (README, GUIDE, DATA_GUIDE, TUTORIAL) from the specification, then every generated file through ``modgen``, the
CLI group with its checks and ``functions.yaml`` (the command catalogue: authored sections from the specification, calc rows from the Java provider), and finally
checks the sample against its own contracts (required fields, enums, ranges, links, four-eyes and order rules).

    python modules/<id>/tools/build_content.py [--regen]

Set ``DRISHTI_SDK_ROOT`` to a framework checkout to compare the module's words with the framework's own contracts too.
"""
from __future__ import annotations

import gzip
import json
import os
import random
import re
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

import calcjava
import functions_doc
import modgen
from modgen import HEADER, HOME_AND_CLI_FIX, dump, put  # noqa: F401  (HOME_AND_CLI_FIX: the modules' Changes)

REPO = Path(__file__).resolve().parent.parent
FIN_SOURCE = "synthetic data only: the committed sample is made by the module's seeded generator (tools/generate_data.py); a site supplies its own"
TYPE_WORDS = {"id", "text", "code", "date", "timestamp", "amount", "integer", "flag", "geometry"}
BI_TYPES = {"id": "string", "text": "string", "code": "string", "date": "date", "amount": "decimal", "integer": "integer"}


# ---------------------------------------------------------------- the specification helpers

def F(txt: str) -> list[dict]:
    """``NAME type[(unit)] R|O[:mask] meaning`` per line -> field dicts (the DATA_GUIDE rows)."""
    out = []
    for line in txt.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        name, typ, pres, meaning = (line.split(None, 3) + [""])[:4]
        mask = None
        if ":" in pres:
            pres, mask = pres.split(":", 1)
        base = re.match(r"^([a-z]+)", typ).group(1)
        assert base in TYPE_WORDS and pres in ("R", "O"), line
        out.append({"name": name, "type": typ, "pres": pres, "meaning": meaning.strip(), "mask": mask})
    return out


def K(mn: str, label: str, desc: str, key, prefix: str, fields: str, *, grain: str | None = None, enums=None, links=None, ranges=None, name=None,
      dated: str = "business_date", freq: str = "daily", due: str = "loaded daily", audit: bool = False, see=None, rules=None, retention: int = 400,
      review=None, bi: list[str] | None = None, why: str = "", patterns=None, rows_open: bool = False) -> dict:
    """One kind: the DATA_GUIDE fields plus everything modgen reads (strip, form and promote are derived from the fields)."""
    fl = F(fields)
    key = [key] if isinstance(key, str) else list(key)
    idf = key[0]
    scal = [f for f in fl if f["name"] != idf and f["type"].split("(")[0] in ("text", "code", "date", "amount", "integer")]
    fmts = {"date": "date", "amount": "amount2"}
    strip = [(f["name"].replace("_", " ").capitalize(), f["name"], fmts.get(f["type"].split("(")[0])) for f in scal[:5]]
    name_field = name or next((f["name"] for f in fl if f["type"] == "text" and f["name"] != idf), idf)
    promote = [idf] + [f["name"] for f in fl if f["name"] != idf and f["type"].split("(")[0] != "timestamp"][:7]
    form = [(f["name"], f["name"].replace("_", " ").capitalize(),
             "enum" if f["name"] in (enums or {}) else {"id": "id", "date": "date", "amount": "number", "integer": "number"}.get(f["type"].split("(")[0], "text"),
             "Identity" if i < 3 else "Detail") for i, f in enumerate(fl[:6])]
    return {"mnemonic": mn, "label": label, "id_field": idf, "key": key, "id_pattern": [f"^{prefix}-"], "name_field": name_field, "description": desc,
            "grain": grain or f"One row per {label.lower()} per business date, keyed by {', '.join(key)}.", "source": FIN_SOURCE, "dated_by": "business_date",
            "frequency": freq, "due": due, "example_id": None, "example_text": None, "strip": strip, "promote": promote, "form": form, "badge": None,
            "see_also": see or [], "patterns": {idf: f"^{prefix}-", **(patterns or {})}, "enums": enums or {}, "links": links or {}, "ranges": ranges or {}, "examples": {},
            "review": review or [], "retention": retention, "fields": fl, "audit": audit, "rules": rules or [], "bi": bi, "rows_open": rows_open, "why": why, "dated": dated,
            "sensitive": {f["name"]: f["mask"] for f in fl if f["mask"]}}


# ---------------------------------------------------------------- seeded synthetic data helpers (used by the generators)

FIRST = ["Alder", "Briar", "Cedar", "Dunmore", "Elmstead", "Fenwick", "Garland", "Harlow", "Ivory", "Juniper", "Kestrel", "Lindqvist", "Marlowe",
         "Northcote", "Oakhaven", "Pemberton", "Quillon", "Ravenscar", "Stanhope", "Thornbury", "Ullswater", "Verity", "Wexcombe", "Yarrow"]
LAST = ["Ashdown", "Bellweather", "Crossley", "Dalrymple", "Eastwick", "Fairbank", "Greaves", "Hartwell", "Inglewood", "Jessamine", "Kingsmere",
        "Lockhart", "Moorcroft", "Netherby", "Ormerod", "Prestwick", "Queensbury", "Redfern", "Sandbourne", "Tattersall", "Underhill", "Vaughan"]
CORP = ["Holdings", "Trading", "Logistics", "Capital", "Partners", "Industries", "Ventures", "Estates", "Marine", "Foods", "Systems", "Textiles"]
COUNTRIES = ["US", "CA", "GB", "DE", "FR", "NL", "CH", "SG", "HK", "AE", "BR", "MX", "IN", "JP", "ZA"]
CCY = {"US": "USD", "CA": "CAD", "GB": "GBP", "DE": "EUR", "FR": "EUR", "NL": "EUR", "CH": "CHF", "SG": "SGD", "HK": "HKD", "AE": "AED", "BR": "BRL",
       "MX": "MXN", "IN": "INR", "JP": "JPY", "ZA": "ZAR"}
FX_TO_USD = {"USD": 1.0, "CAD": 0.73, "GBP": 1.27, "EUR": 1.09, "CHF": 1.13, "SGD": 0.75, "HKD": 0.128, "AED": 0.272, "BRL": 0.19, "MXN": 0.054,
             "INR": 0.012, "JPY": 0.0067, "ZAR": 0.054}


class Gen:
    """A seeded generator with a writer: ``<out>/<domain>/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`` (one file per business date)."""

    def __init__(self, domain: str, out: Path, seed: int, end: str, days: int):
        self.domain, self.out, self.rng = domain, Path(out), random.Random(seed)
        self.end = date.fromisoformat(end)
        self.days = [self.end - timedelta(days=days - 1 - i) for i in range(days)]
        self.count: dict[str, int] = {}

    def person(self) -> str:
        return f"{self.rng.choice(FIRST)} {self.rng.choice(LAST)}"

    def company(self) -> str:
        return f"{self.rng.choice(FIRST)} {self.rng.choice(CORP)} Ltd"

    def pick(self, seq, weights=None):
        return self.rng.choices(seq, weights=weights)[0] if weights else self.rng.choice(seq)

    def amt(self, lo: float, hi: float, nd: int = 2) -> float:
        """A log-uniform amount between lo and hi."""
        import math
        return round(math.exp(self.rng.uniform(math.log(lo), math.log(hi))), nd)

    def bdays(self) -> list[date]:
        return [d for d in self.days if d.weekday() < 5]

    def write(self, kind: str, day, rows: list[dict], source: str = "synthetic") -> None:
        if not rows:
            return
        d = self.out / self.domain / kind
        d.mkdir(parents=True, exist_ok=True)
        day = day.isoformat() if hasattr(day, "isoformat") else day
        with gzip.open(d / f"{kind}.{day}.jsonl.gz", "wt", encoding="utf-8", compresslevel=9) as f:
            for r in rows:
                r = {k: v for k, v in r.items() if v is not None}
                r.update(business_date=day, source=source)
                f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
        self.count[kind] = self.count.get(kind, 0) + len(rows)


def read_rows(module: Path, domain: str, kind: str):
    d = module / "data" / "testdata" / domain / kind
    for f in sorted(d.glob("*.jsonl.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    yield f, json.loads(line)


# ---------------------------------------------------------------- the contract with mask, sensitivity and audit

def _build_contract(S, kind, Kd, fields):
    fl = []
    for f in fields:
        g = {"name": f["name"], "type": f["type"], "presence": f["presence"]}
        if f.get("unit"):
            g["unit"] = f["unit"]
        if f["name"] in Kd.get("sensitive", {}):
            g["mask"] = Kd["sensitive"][f["name"]]
            g["sensitivity"] = "personal"
        g["description"] = f["description"]
        ex = Kd.get("examples", {}).get(f["name"])
        if ex is not None:
            g["example"] = ex
        if f["name"] in Kd.get("enums", {}):
            g["enum"] = Kd["enums"][f["name"]]
        if f["name"] in Kd.get("patterns", {}):
            g["pattern"] = Kd["patterns"][f["name"]]
        if f["name"] in Kd.get("links", {}):
            g["link"] = Kd["links"][f["name"]]
        fl.append(g)
    for n, t, p, d in modgen.SYSTEM_FIELDS:
        fl.append({"name": n, "type": t, "presence": p, "description": d})
    key = Kd["key"]
    val = [{"rule": "required", "fields": [f["name"] for f in fields if f["presence"] == "required"] + ["business_date", "source"]},
           {"rule": "unique", "key": key, "per": "business_date"}]
    for fld, pat in Kd.get("patterns", {}).items():
        val.append({"rule": "pattern", "field": fld, "pattern": pat})
    for fld, vals in Kd.get("enums", {}).items():
        val.append({"rule": "enum", "field": fld, "values": vals})
    for fld, kd in Kd.get("links", {}).items():
        val.append({"rule": "link", "field": fld, "kind": kd})
    for fld, (lo, hi) in Kd.get("ranges", {}).items():
        r = {"rule": "range", "field": fld}
        if lo is not None:
            r["min"] = lo
        if hi is not None:
            r["max"] = hi
        val.append(r)
    doc = {"kind": kind, "mnemonic": Kd["mnemonic"], "pack": S["pack"], "version": "1.0", "class": "fundamental", "status": "active",
           "title": Kd["label"], "description": Kd["description"], "source": Kd["source"], "grain": Kd["grain"], "key": key,
           "id-pattern": Kd["id_pattern"], "dated-by": Kd["dated_by"], "cadence": {"frequency": Kd["frequency"], "due": Kd["due"]},
           "binding-hint": {"lake-table": f"{S['domain']}.{kind}", "partition": ["business_date"], "test-data": [f"data/testdata/{S['domain']}/{kind}"]}}
    if Kd.get("audit"):
        doc["audit"] = "every-view"
    if Kd.get("sensitive"):
        doc["masking"] = "personal fields are masked by default; the site's roles and row rules decide who sees them"
    doc["fields"] = fl
    if Kd.get("links"):
        doc["links"] = [{"field": f, "kind": k} for f, k in Kd["links"].items()]
    doc["validation"] = val
    doc["notes"] = Kd.get("notes", [])
    doc["review"] = Kd.get("review", [])
    return HEADER + dump(doc)



# ---------------------------------------------------------------- data guide and checks

def write_data_guide(S: dict, module: Path) -> None:
    from docgen_fin import data_guide
    (module / "docs").mkdir(parents=True, exist_ok=True)
    (module / "docs" / "DATA_GUIDE.md").write_text(data_guide(S, module), encoding="utf-8")


def finalize(S: dict, module: Path) -> None:
    """Fill each kind's example from the first generated row."""
    for k, Kd in S["kinds"].items():
        first = next((r for _, r in read_rows(module, S["domain"], k)), None)
        if first is None:
            raise SystemExit(f"no sample rows for {k}")
        idf = Kd["id_field"]
        Kd["example_id"] = first[idf]
        nm = first.get(Kd["name_field"], first[idf])
        Kd["example_text"] = f"{Kd['label']} {first[idf]}" + (f" ({nm})" if nm != first[idf] and Kd["name_field"] not in Kd["sensitive"] else "")
        Kd["examples"] = {n: v for n, v in first.items() if n not in ("business_date", "source", "loaded_at") and not isinstance(v, (dict, list))}


def check_sample(S: dict, module: Path) -> list[str]:
    bad, ids = [], {}
    rows = {k: [r for _, r in read_rows(module, S["domain"], k)] for k in S["kinds"]}
    for k, Kd in S["kinds"].items():
        ids[k] = {r[Kd["id_field"]] for r in rows[k] if Kd["id_field"] in r}
    names = {f["name"]: f for Kd in S["kinds"].values() for f in Kd["fields"]}
    for k, Kd in S["kinds"].items():
        req = [f["name"] for f in Kd["fields"] if f["pres"] == "R"]
        seen = set()
        pat = re.compile(Kd["patterns"][Kd["id_field"]])
        for r in rows[k]:
            ident = (tuple(r.get(x) for x in Kd["key"]), r.get("business_date"))
            if ident in seen:
                bad.append(f"{k}: repeated key {ident}")
            seen.add(ident)
            for n in req:
                if r.get(n) is None:
                    bad.append(f"{k} {r.get(Kd['id_field'])}: required {n} missing")
            for n, vals in Kd["enums"].items():
                if r.get(n) is not None and r[n] not in vals:
                    bad.append(f"{k} {r[Kd['id_field']]}: {n}={r[n]} not in enum")
            for n, (lo, hi) in Kd["ranges"].items():
                v = r.get(n)
                if v is not None and ((lo is not None and v < lo) or (hi is not None and v > hi)):
                    bad.append(f"{k} {r[Kd['id_field']]}: {n}={v} out of range")
            for n, tk in Kd["links"].items():
                if r.get(n) is not None and r[n] not in ids[tk]:
                    bad.append(f"{k} {r[Kd['id_field']]}: {n}={r[n]} not found in {tk}")
            if not pat.search(str(r.get(Kd["id_field"]))):
                bad.append(f"{k}: id {r.get(Kd['id_field'])} does not match {pat.pattern}")
            for n in r:
                if n not in names and n not in ("business_date", "source", "loaded_at") and n not in {f["name"] for f in Kd["fields"]}:
                    bad.append(f"{k}: column {n} is not in the field table")
            for rule in Kd["rules"]:
                m = rule_message(rule, r)
                if m:
                    bad.append(f"{k} {r[Kd['id_field']]}: {m}")
        if len(rows[k]) >= 10000:
            bad.append(f"{k}: {len(rows[k])} rows (limit 10,000)")
    return bad[:40]


def rule_message(rule: dict, r: dict) -> str | None:
    """Rules: {type: differ, a, b, when: [field, [values]]} (a and b both present must differ) and {type: order, a, b} (a <= b when both present)."""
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


# ---------------------------------------------------------------- CLI, GenUI, calc, commands

def cli_py(S: dict) -> str:
    """The module's command line: the one template (modgen.cli_py) with the module's verify rules, the tally command and its own commands."""
    rules = {k: K_["rules"] for k, K_ in S["kinds"].items() if K_["rules"]}
    return modgen.cli_py(S, rules=rules, tally=True, extra=S.get("cli_extra"), widths=(26, 30))


def tools_of(S: dict) -> list[dict]:
    return [{"name": n, "about": about, "access": "read", "calls": "GET /api/v1/views/{kind}/{id}", "kinds": ks, "mask-sensitive": True,
             **({"audit": "every-view"} if S.get("fincrime") else {})} for n, about, ks in S["genui"]]


# ---------------------------------------------------------------- the word and prefix checks

def check_words(S: dict, module: Path) -> list[str]:
    own = [K_["mnemonic"] for K_ in S["kinds"].values()] + [p["word"] for p in S["presets"]]
    bad = [f"duplicate word in module: {w}" for w in set(own) if own.count(w) > 1]
    prefixes = {K_["id_pattern"][0] for K_ in S["kinds"].values()}
    if len(prefixes) != len(S["kinds"]):
        bad.append("two kinds share an id prefix")
    others = set()
    pre_other = set()
    mods = REPO / "modules"
    for m in mods.iterdir():
        if m.name == S["id"] or not m.is_dir():
            continue
        for p in list(m.rglob("*.contract.yaml")) + list(m.rglob("pack.yaml")) + [m / "module.yaml"]:
            if not p.exists():
                continue
            txt = p.read_text(encoding="utf-8", errors="ignore")
            others.update(re.findall(r"mnemonic: *\"?([A-Z0-9_]+)", txt))
            others.update(re.findall(r"word: *([A-Z0-9_]+)", txt))
            pre_other.update(re.findall(r"id-pattern:\s*\[?\"?(\^[A-Za-z0-9]+-)", txt))
    sdk_root = os.environ.get("DRISHTI_SDK_ROOT", "").strip()          # a framework checkout: its contracts hold the words the platform uses itself
    kernel = Path(sdk_root).expanduser()
    if not sdk_root:
        print("note: DRISHTI_SDK_ROOT is not set, so the words are not compared with the framework's own", file=sys.stderr)
    elif not kernel.is_dir():
        bad.append(f"DRISHTI_SDK_ROOT is not a folder: {kernel}")
    else:
        for p in list(kernel.glob("modules/**/*.contract.yaml")) + list(kernel.glob("packs/**/*.contract.yaml")):
            others.update(re.findall(r"^mnemonic: *\"?([A-Z0-9_]+)", p.read_text(encoding="utf-8", errors="ignore"), re.M))
    for w in own:
        if w in others:
            bad.append(f"word {w} is used by another module or the kernel")
    for p in prefixes & pre_other:
        bad.append(f"id prefix {p} is used by another module")
    return bad


# ---------------------------------------------------------------- defaults for the boilerplate keys

def defaults(S: dict) -> dict:
    modgen.standard_names(S)
    i, dom = S["id"], S["domain"]
    first = next(iter(S["kinds"].values()))
    opt = S.get("optional") or {}
    S.setdefault("pack", i)
    S.setdefault("version", "0.1.0")
    S.setdefault("category", S["title"])
    S.setdefault("lake", dom)
    S.setdefault("word", dom.upper())
    S.setdefault("landing", f"home:{S['home']}")
    S.setdefault("lens_title", S["title"])
    S.setdefault("stale_days", 3)
    S.setdefault("placeholder", f"{first['mnemonic']} <id>, then <GO>")
    S.setdefault("optional_kinds", {})
    S.setdefault("refresh_scripts", ["generate_data.py"])
    S.setdefault("sources", [(f"Synthetic generator (tools/generate_data.py)", "Proprietary (part of Drishti); fictitious figures and names", False, "every committed test file")])
    S.setdefault("licences", "The committed test data is synthetic: fictitious names and invented figures from a seeded generator, so tests need no key or network. "
                 "A site supplies its own data through its own sources; nothing real is committed.")
    S.setdefault("data_note", "")
    S.setdefault("as_supplied", "scores, ratings, amounts and statuses are shown as the source supplied them; Drishti never scores, rates, prices or models.")
    S.setdefault("as_supplied_short", "Every score, rating and amount is shown as supplied; nothing is scored, priced or modelled here.")
    S.setdefault("joins", "None required. " + (", ".join(f"`{m}`" for m in opt) + " are optional: with them installed the joins on the shared keys work; without them those features are off and say which data was not found." if opt else ""))
    S.setdefault("sources_text", "The module ships a seeded synthetic generator only. A site loads its own data (a JSONL file per table and business date) with the loader; "
                 "there is no public source for this domain and no refresh script.")
    S.setdefault("planned_note", "The domain panels and the maps or charts of the lens are **planned**.")
    S.setdefault("planned_row", "| Domain panels and charts on the Home and lens (Elements) | | **planned** |")
    S.setdefault("planned_status", "Domain panels and charts (Elements)")
    S.setdefault("planned_screens", "Domain panels and charts")
    S.setdefault("dep_required", "none.")
    S.setdefault("dep_optional", ", ".join(f"`{m}` (the joins on shared keys; without it they are off and the rest works)" for m in opt) + "." if opt else "none.")
    S.setdefault("customer_source", "Customer systems (their exports as JSONL)")
    S.setdefault("install_note", ("" if not opt else ", ".join(f"`{m}`" for m in opt) + " " + ("is" if len(opt) == 1 else "are") + " optional: with them installed the joins work; without them those features are off and say which data was not found."))
    S.setdefault("load_note", "")
    S.setdefault("filter_examples", {})
    S.setdefault("troubleshooting", f"\"{dom}.{first and next(iter(S['kinds']))} not found for date ...\": the lake is not bound or has no snapshot on or before that date: run `{i} verify`, then `build`, and check the module's data binding in Admin. "
                 "A missing figure says which data and attributes were not found; nothing is estimated.")
    S.setdefault("rachana_text", "no function of its own.")
    S.setdefault("next_text", "Bind your own source to a kind and load a day of real data in place of the sample.")
    S.setdefault("safety", [])
    S.setdefault("roles", [])
    S.setdefault("four_eyes", "")
    if "bi" not in S:
        tabs = []
        for k, Kd in S["kinds"].items():
            if Kd.get("bi"):
                ft = {f["name"]: f["type"].split("(")[0] for f in Kd["fields"]}
                tabs.append({"name": f"{dom}_{k.replace('-', '_')}", "title": f"{S['title']}: {Kd['label']}", "description": f"{Kd['label']}: {Kd['description']}", "kind": k,
                             "columns": [(c, BI_TYPES[ft[c]], "amount0" if ft[c] == "amount" else None) for c in Kd["bi"]],
                             **({"rows": "open"} if Kd["rows_open"] else {})})
        S["bi"] = {"tables": tabs, "models": S["models"]}
    return S


# ---------------------------------------------------------------- the run

def run(S: dict, module: Path, gen_module, argv=None) -> None:
    from docgen_fin import readme, guide, tutorial
    argv = argv if argv is not None else sys.argv[1:]
    if "--check" in argv:
        raise SystemExit(modgen.checked(module))
    modgen.contract = _build_contract
    defaults(S)
    S["calc"] = [] if S.get("content_only") else calcjava.calc_tuples(S["id"])   # the Java FunctionProvider is the one home of the functions (java/<id>/..., tools/calcjava.py)
    if not S["calc"] and not S.get("content_only"):
        raise SystemExit(f"{S['id']}: no Java FunctionProvider with functions under java/")
    problems = check_words(S, module)
    if problems:
        raise SystemExit("\n".join(problems))
    data = module / "data" / "testdata" / S["domain"]
    if "--regen" in argv or not data.exists():
        import shutil
        if data.exists():
            shutil.rmtree(data)
        gen_module.generate(module / "data" / "testdata")
    write_data_guide(S, module)
    finalize(S, module)
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    S["tools"] = tools_of(S)
    modgen.generate(S, module, module / "docs" / "DATA_GUIDE.md", pin)
    (module / "cli" / f"{S['id'].replace('-', '_')}_cli.py").write_text(cli_py(S), encoding="utf-8")
    functions_doc.sync(S["id"], modgen.catalogue(S, module))   # functions.yaml first: the README and GUIDE tables are drawn from it
    (module / "README.md").write_text(readme(S, module), encoding="utf-8")
    (module / "docs" / "GUIDE.md").write_text(guide(S, module), encoding="utf-8")
    (module / "docs" / "TUTORIAL.md").write_text(tutorial(S, module), encoding="utf-8")
    calcjava.scaffold(S["id"])        # java/<id>/ boilerplate, the two poms, the java: section of module.yaml (never the provider or its tests)
    functions_doc.run([S["id"]], check=False)   # the generated COMMANDS tables of the README and GUIDE
    bad = check_sample(S, module)
    if bad:
        raise SystemExit("sample data problems:\n" + "\n".join(bad))
    print(f"{S['id']}: content written, sample checked ({sum(1 for k in S['kinds'] for _ in read_rows(module, S['domain'], k))} rows)")
