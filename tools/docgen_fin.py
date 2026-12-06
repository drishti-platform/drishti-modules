# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The documents of a batch-4 module, written from its specification and its sample data (build-time only; the output is committed):
README (front matter, contributions, commands), GUIDE, DATA_GUIDE (the field tables modgen reads back) and TUTORIAL."""
from __future__ import annotations

import json

import calcjava

from modgen_fin import read_rows

MD_HEADER = """<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
"""


def _counts(S, module):
    out = {}
    for k in S["kinds"]:
        out[k] = sum(1 for _ in read_rows(module, S["domain"], k))
    return out


def _dates(S, module, kind):
    return sorted({f.name.split(".")[1] for f, _ in read_rows(module, S["domain"], kind)})


def _vol_line(S, module):
    c = _counts(S, module)
    return "; ".join(f"{k} {n:,}" for k, n in c.items())


def _sample_line(S, module, kind):
    r = next(r for _, r in read_rows(module, S["domain"], kind))
    return json.dumps(r, ensure_ascii=False, separators=(",", ":"))


def _words_rows(S):
    return [f"| `{K['mnemonic']} <id>` | {K['label'].lower()} | `{K['mnemonic']} {K['example_id']}` |" for K in S["kinds"].values()]


def _cli_names(S):
    return ["kinds", "lookup", "build", "verify", "tally"] + (S.get("cli_extra") or {}).get("names", [])


def _frontmatter(S):
    return f"---\nmodule: {S['id']}\ntitle: {S['title']}\ndomain: {S['domain']}\nversion: {S['version']}\nsummary: {S['about']}\n---\n"


def _sens(S):
    return [(k, f, m) for k, K in S["kinds"].items() for f, m in K["sensitive"].items()]


def _audited(S):
    return [k for k, K in S["kinds"].items() if K["audit"]]


# ---------------------------------------------------------------- DATA_GUIDE

def data_guide(S, module) -> str:
    cnt = _counts(S, module)
    L = [MD_HEADER.rstrip("\n"), f"# {S['id']}: data guide", "",
         f"> **Built in {S['version']}** (contracts, synthetic test data and its generator, lake form, connector). The tables below are the shipped contracts "
         f"(`packs/{S['pack']}/contracts/`), generated from this guide. General rules (JSONL then Delta then connector, `business_date`, as-of, contract attributes) "
         "are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.", "",
         f"**Domain folder:** `{S['domain']}`. **Lake tables:** " + ", ".join(f"`{S['domain']}.{k}`" for k in S["kinds"]) + ".",
         "Presence: R required, O optional. System columns on every table: `business_date`, `source`, `loaded_at`. "
         f"Files load as `<table>.<YYYY-MM-DD>.jsonl.gz`, one per business date. {S['data_note']}", ""]
    for k, K in S["kinds"].items():
        L += [f"## {k} (key {' + '.join(K['key'])}; id `{K['id_pattern'][0][1:]}<...>`; {K['dated']}{'; every view audited' if K['audit'] else ''})", "",
              f"{K['description']} {K['grain']}", "",
              "| Column | Type | Presence | Meaning |", "|---|---|---|---|"]
        for f in K["fields"]:
            extra = []
            if f["name"] in K["enums"]:
                extra.append("one of " + ", ".join(f"`{v}`" for v in K["enums"][f["name"]]))
            if f["name"] in K["links"]:
                extra.append(f"link to `{K['links'][f['name']]}`")
            if f["mask"]:
                extra.append(f"personal, masked by default ({f['mask']})")
            m = f["meaning"] + (" (" + "; ".join(extra) + ")" if extra else "")
            L.append(f"| {f['name']} | {f['type']} | {f['pres']} | {m} |")
        L.append("")
        if K["rules"]:
            L += ["Rules checked by `verify`: " + "; ".join(r.get("text", r['a']) for r in K["rules"]) + ".", ""]
    L += ["## Keys, partitioning, history and contracts", "",
          "- Every table is **partitioned by `business_date`**; the loader writes one date at a time (`overwrite-dates`), so a reload of a date replaces that date only.",
          "- Reference kinds are dated snapshots (the full set per refresh date); event kinds carry the day's new rows. As-of queries return the latest rows on or before the date.",
          "- **Contracts** (class `fundamental`) state required fields, enums, ranges, id patterns and links (every linked id must exist in its kind).",
          f"- Supplied figures stay as supplied: {S['as_supplied']}", "",
          "## Joins to other modules", "", S["joins"], "",
          "## Sources and refresh", "", S["sources_text"], "",
          "## Loading", "",
          f"The generator writes `<test-data folder>/{S['domain']}/<kind>/<kind>.<YYYY-MM-DD>.jsonl.gz`; the module ships its sample in "
          f"`${{module.dir}}/data/testdata/{S['domain']}/<kind>/`. `python tools/drishti.py {S['id']} build --lake <folder>` loads the Delta tables "
          f"`{S['domain']}.<kind>` (the framework's `lake build` per kind and date); the pack's delta connector `{S['id']}-store` serves them. "
          "Tested with the demo connector off. Example line (`" + next(iter(S["kinds"])) + "`, from the shipped data):", "",
          "```json", _sample_line(S, module, next(iter(S["kinds"]))), "```", "",
          "## Sample data volumes", "",
          "| Table | Rows | Dates |", "|---|---|---|"]
    for k in S["kinds"]:
        d = _dates(S, module, k)
        L.append(f"| {k} | {cnt[k]:,} | {len(d)} ({d[0]} to {d[-1]}) |")
    L += ["", "Every table stays under 10,000 rows. The data is **synthetic**: fictitious names, invented figures from a fixed seed, no real person or institution. "
          "Tests never need a key or a network.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- README

def readme(S, module) -> str:
    cnt = _counts(S, module)
    tot = sum(cnt.values())
    words = ", ".join(f"`{K['mnemonic']}`" for K in S["kinds"].values())
    pv = ", ".join(f"`{p['word']}`" for p in S["presets"])
    ex0 = next(iter(S["kinds"].values()))
    L = [_frontmatter(S) + MD_HEADER.rstrip("\n"), f"# {S['id']}", "", S["intro"], "",
         f"> **Status: built, first version `{S['version']}` (coding done; full testing comes later).** **Built** means the file exists in this folder, parses and the data "
         "loads; **planned** means designed and not built. Nothing here has run on a server yet; the committed data is **synthetic**. "
         + S["planned_note"], "",
         "## What it is", "", S["what"], ""]
    if S.get("safety") or S.get("roles"):
        L += ["## Safety rules", ""]
        L += [f"- {x}" for x in S["safety"]]
        L.append("")
    L += ["## What it contributes", "", "| Part | Content | State |", "|---|---|---|",
          f"| Pack and kinds | pack `{S['pack']}`, domain `{S['domain']}`: " + ", ".join(f"`{k}`" for k in S["kinds"]) + " | built |",
          f"| Contracts and Sutras | one contract and one record page per kind (`packs/{S['pack']}/contracts/`, `sutras/`); personal fields carry `mask:`" + ("; audited kinds carry `audit: every-view`" if _audited(S) else "") + " | built |",
          f"| Mnemonics | {words} | built |",
          f"| Lake | the named lake form `lakes/{S['lake']}.yaml`; the delta connector `{S['id']}-store` | built |",
          f"| Test data | synthetic JSONL.gz (`data/testdata/{S['domain']}/<kind>/<kind>.<date>.jsonl.gz`), {tot:,} rows, seeded generator `tools/gen_{S['id'].replace('-', '_')}_sample.py` | built |",
          f"| Lens and Home | lens `lenses/{S['id']}.yaml`; Home `{S['home']}` (`homes/`): freshness by table, loads, what needs you | built (platform panels; the domain panels are **planned**) |",
          f"| BI | tables in `bi/tables/{S['domain']}/`; models " + ", ".join(f"\"{m['title']}\"" for m in S["bi"]["models"]) + " | built |",
          f"| Pivot presets | " + ", ".join(f"`{p['word']}` {p['title'].lower()}" for p in S["presets"]) + " | built (pivot source names confirmed at install) |",
          "| Console | routes, menu, Home cards; knowledge page and glossary | built |",
          f"| CLI | command group `{S['id']}` (`cli/{S['id'].replace('-', '_')}_cli.py`) | built |",
          f"| Calc functions | " + ", ".join(f"`{c[0]}`" for c in S["calc"]) + " (Java `FunctionProvider` in `java/" + S['id'] + "/`, plain arithmetic on supplied figures; the table is in the GUIDE) | built |",
          "| GenUI / MCP tool suggestions | `genui/tools.yaml`, read only, masked | declared |",
          S["planned_row"], "",
          "## Commands and functions", "", "| Surface | What | Example |", "|---|---|---|",
          f"| Command-bar words | {words} | `{ex0['mnemonic']} {ex0['example_id']}` |",
          f"| Pivot words | {pv} | `{S['presets'][0]['word']} BY {S['presets'][0]['rows'][0]}` |",
          f"| CLI group (`cli:` in `module.yaml`) | `{S['id']} " + "`, `".join(_cli_names(S)) + f"` | `python tools/drishti.py {S['id']} verify` |",
          "| Calc functions | " + ", ".join(f"`{c[0]}`" for c in S["calc"]) + f" | `{S['calc'][0][3]}` |",
          f"| API (console proxy) | `GET /m/{S['id']}/api/<kind>/{{id}}` to the framework's `/api/v1/views/<kind>/{{id}}`; no server part | `/m/{S['id']}/api/{ex0['mnemonic'] and next(iter(S['kinds']))}/{ex0['example_id']}` |",
          "| GenUI / MCP tools | " + ", ".join(f"`{g[0]}`" for g in S["genui"]) + " (read only, masked) | see the GUIDE, section 9 |", "",
          "Examples for each are in [docs/GUIDE.md](docs/GUIDE.md), section 9. The same list is `commands:` in `module.yaml`.", "",
          "## Dependencies", "", f"- **Framework:** the pinned SDK (`sdk.pin`), delta connector, Elements.", f"- **Required modules:** {S['dep_required']}",
          f"- **Optional modules:** {S['dep_optional']}", "",
          "## Data sources", "", "| Source | Gives | Terms |", "|---|---|---|",
          f"| Synthetic generator (`tools/gen_{S['id'].replace('-', '_')}_sample.py`) | every committed test row: fictitious names, invented figures, fixed seed | proprietary, part of Drishti |",
          f"| {S['customer_source']} | the real data of a site | the site's own |", "",
          f"No customer data and no public data is committed. Committed volumes (all under 10,000 rows per table): {_vol_line(S, module)}. Details: [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md).", "",
          "## Install and build", "",
          f"Installed by administrators from a catalogue release; activated per user. See [docs/GUIDE.md](docs/GUIDE.md). Build: `mvn -s <home>/sdk/settings.xml verify -Ddrishti.home=<home>`; "
          f"generated content: `python modules/{S['id']}/tools/build_content.py`.", "",
          "## Status", "", "| Item | State |", "|---|---|",
          "| README, GUIDE, DATA_GUIDE, TUTORIAL | written, kept in step with the build |",
          "| Pack, contracts, Sutras, lake form, BI, lens, Home, console, CLI, glossary, synthetic data | built |",
          "| Conformance C1 to C15 | passed on the package (manifest staged without `landing:` and `commands:`" + S.get("conf_extra", "") + "); a Delta load of one table proven |",
          f"| {S['planned_status']} | planned |",
          "| Install and run on a server, browser tests | not yet run (testing phase) |", "",
          "## Landing page", "",
          f"`module.yaml` declares `landing: {S['landing']}` (the {S['title']} Home). `module {S['id']}` (command line or command box) and the UI module "
          "switcher open it, respecting per-user activation and entitlements. The framework reads `landing:` from i9f; the SDK this module is pinned "
          "to refuses an unknown manifest field, so a conformance run stages a copy of the manifest without it (and without `commands:`).", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- GUIDE

def _roles_block(S) -> list[str]:
    sens = _sens(S)
    redact = sorted({f for _, f, _ in sens})
    aud = _audited(S)
    L = ["## 6. Roles, masks, row rules and audit", "",
         "Personal fields are **masked by default**: the contract marks each with `mask:` and the site lists them in `drishti.security.redact`, so "
         "everyone without the `raw` permission sees `•••`. Views, search, type-ahead and the pivot all follow the reader's own roles, row rules and masks.", "",
         "| Kind | Masked fields |", "|---|---|"]
    for k, K in S["kinds"].items():
        if K["sensitive"]:
            L.append(f"| `{k}` | " + ", ".join(f"`{f}` ({m})" for f, m in K["sensitive"].items()) + " |")
    if not redact:
        L += ["", "No field of this module is personal: it holds public or supplied list data only, so nothing is masked by default."]
    L += ["", "Site settings (`config/application.yaml`):", "", "```yaml", "drishti:", "  security:", ("    redact: [" + ", ".join(redact) + "]") if redact else "    # no redact entries: no personal field", "    roles:"]
    for name, kinds, rows in S["roles"]:
        L.append(f"      {name}:")
        L.append(f"        kinds: [{', '.join(kinds)}]")
        if rows:
            L.append("        rows:")
            for kk, pred in rows.items():
                L.append(f"          {kk}: \"{pred}\"")
    L += ["```", "", "A row rule limits **which rows** a role sees; the person's attributes (`$user.<attribute>`) can name the allowed values. "
          "Roles are granted through the Approvals queue (four eyes).", ""]
    if aud:
        L += ["**Audit of views.** The contracts of " + ", ".join(f"`{k}`" for k in aud) + " carry `audit: every-view`: a record page, a search hit or a pivot "
              "cell over these kinds is a view, and the framework's audit door writes one line per view with the reader, the kind, the record and the time. "
              "The module adds no audit store of its own. Whether the framework's door audits reads of a declared kind end to end is verified in the testing phase.", ""]
    if S.get("four_eyes"):
        L += ["**Four eyes.** " + S["four_eyes"], ""]
    return L


def guide(S, module) -> str:
    ex0 = next(iter(S["kinds"].values()))
    k0 = next(iter(S["kinds"]))
    cli0 = f"python tools/drishti.py {S['id']}"
    L = [MD_HEADER.rstrip("\n"), f"# {S['id']}: guide", "",
         f"> **Version {S['version']}, coded and not yet tested on a server.** Sections say **built** or **planned**. The shipped data is synthetic. "
         "Locations come from your app's `.ini` or environment variables, never from fixed folders.", "",
         "## 1. Prepare your environment", "",
         f"A Drishti install (`DRISHTI_HOME`), the Python interpreter your install names (this module installs nothing into it), and a lake root in your `.ini`:", "",
         "```ini", f"[lake.{S['lake']}]", f"root = ${{site.dir}}/lakes/{S['lake']}", "```", "",
         "## 2. Install", "",
         f"**UI:** Admin, Modules, \"Available\" tab, pick the catalogue release, select `{S['id']}`, Install (nothing restarts).", "",
         "**Command line:**", "", "```", f"python tools/drishti.py module install --file {S['id']}-{S['version']}.dmod", "python tools/drishti.py module list", "```", "",
         S["install_note"], "",
         "## 3. Enable per user", "",
         f"Administrators entitle roles (Admin, Modules, {S['id']}, Roles); each entitled user switches the module on. The {S['lens_title']} lens and Home then appear.", "",
         "## 4. Load the data", "",
         f"The module ships synthetic data ({_vol_line(S, module)}). Load it into the lake as Delta:", "",
         "```", f"{cli0} verify", f"{cli0} build --lake <lake folder>", f"{cli0} build --lake {S['lake']} --only {k0} --dry-run", "```", "",
         "`build` runs the framework's `lake build` once per kind and date. To regenerate the sample (build-time, from a checkout of this repository):", "",
         "```", f"python modules/{S['id']}/tools/gen_{S['id'].replace('-', '_')}_sample.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206", "```", "",
         S["load_note"], "",
         "## 5. Use it", "",
         f"**In the UI.** Switch to the {S['lens_title']} lens or type `module {S['id']}`: the Home shows table freshness, loads and what needs you (**built**); "
         f"the domain panels are **planned**. A kind opens as a record page from its command word. **BI:** models " + ", ".join(f"\"{m['title']}\"" for m in S["bi"]["models"])
         + f" (`bi/tables/{S['domain']}/`); pivot presets " + ", ".join(f"`{p['word']}`" for p in S["presets"]) + ".", "", S["use_text"], ""]
    if S.get("safety") or S.get("roles"):
        L += _roles_block(S)
    else:
        L += ["## 6. Configure", "", "This version has no module settings beyond the lake section of your `.ini` and the generator's arguments.", ""]
    L += ["## 7. Screens it adds", "", "| Screen | State |", "|---|---|", f"| {S['title']} Home (`home:{S['home']}`) | built (platform panels) |",
          "| Record page per kind | built |", f"| {S['planned_screens']} | planned |", "",
          "## 8. Troubleshooting", "", S["troubleshooting"], "",
          "## 9. Commands", "", "**Command-bar words** (type, then `<GO>`):", "", "| Word | Opens | Example |", "|---|---|---|", *_words_rows(S),
          *[f"| `{p['word']}` | pivot preset: {p['title'].lower()} | `{p['word']} BY {', '.join(p['rows'])}` |" for p in S["presets"]], "",
          "Listing from the command line (the framework's generic reader): " + "; ".join(
              f"`python tools/drishti.py cmd {K['mnemonic']} --filter \"{S['filter_examples'].get(k, K['id_field'] + '=' + K['example_id'])}\"`" for k, K in list(S["kinds"].items())[:3]) + ".", "",
         f"**CLI group `{S['id']}`** (`cli:` in `module.yaml`):", "", "```", f"{cli0} kinds", f"{cli0} lookup {k0} {ex0['example_id']} --json", f"{cli0} build --lake <folder>",
         f"{cli0} verify --only {k0}", f"{cli0} tally {S['tally'][0]} --by {S['tally'][1]}" + (f" --sum {S['tally'][2]}" if len(S['tally']) > 2 else ""), *S.get("cli_extra", {}).get("examples", []), "```", "",
         "**Calc functions** (the module's Java `FunctionProvider`, `java/" + S['id'] + "/`; plain arithmetic on supplied figures, never a model; a missing argument or a zero denominator gives null; the table is generated from the provider by `tools/calcjava.py`):", "",
         calcjava.block(S['id']), "",
         f"**Rachana:** {S['rachana_text']}", "",
         "**API** (console proxy rules in `console/plugin.yaml`; no server part, so they reach the framework's generic record API):", "", "```",
         f"GET /m/{S['id']}/api/{k0}/{{id}}      ->  /api/v1/views/{k0}/{{id}}", "(every other kind of the module likewise)", "```", "",
         "**GenUI and MCP tools** (`genui/tools.yaml`; read-only suggestions for a sajhamcpserver plugin; masked; the reader's own rights apply):", "",
         "| Tool | What | Kinds |", "|---|---|---|", *[f"| `{g[0]}` | {g[1]} | " + ", ".join(f"`{x}`" for x in g[2]) + " |" for g in S["genui"]], "",
         "## Landing page", "",
         f"`module.yaml` carries `landing: {S['landing']}`. UI: pick `{S['id']}` in the module switcher (it lists only modules you are entitled to and have activated). "
         f"Command line or command box: `module {S['id']}`. If the module is not active for you, or you are not entitled, the switcher does not list it and "
         f"`module {S['id']}` says why. The framework reads `landing:` from i9f.", ""]
    return "\n".join(L)


# ---------------------------------------------------------------- TUTORIAL

def tutorial(S, module) -> str:
    cli0 = f"python tools/drishti.py {S['id']}"
    k0 = next(iter(S["kinds"]))
    cnt = _counts(S, module)
    L = [MD_HEADER.rstrip("\n"), f"# {S['id']}: tutorial", "",
         f"Hands on, about twenty minutes: install the module, load its synthetic sample into a lake, and {S['tutorial_goal']} Built in {S['version']}; steps marked planned "
         f"are not built. The data is synthetic. {S['as_supplied_short']}", "",
         "## Step 1. Install and enable", "",
         f"**UI:** Admin, Modules, Available, `{S['id']}`, Install; then switch it on in your module list.", "", "**CLI:**", "",
         "```", f"python tools/drishti.py module install --file {S['id']}-{S['version']}.dmod", "python tools/drishti.py module list", "```", "",
         "## Step 2. Check and load the sample", "", "```", f"{cli0} verify", f"{cli0} build --lake <lake folder>", "```", "",
         "```ini", f"[lake.{S['lake']}]", "root = <lake folder>", "```", "",
         "`verify` prints the rows per kind (" + ", ".join(f"{n:,} {k}" for k, n in cnt.items()) + "). `build` writes Delta tables "
         f"`{S['domain']}.<kind>` partitioned by `business_date`.", ""]
    n = 3
    for title, text, cli in S["scenarios"]:
        L += [f"## Step {n}. {title}", "", text, ""]
        if cli:
            L += ["**CLI:**", "", "```", *cli.splitlines(), "```", ""]
        n += 1
    L += [f"## Step {n}. Pivot and BI", "",
          "Open a pivot preset: " + "; ".join(f"`{p['word']}` ({p['detail'].lower()})" for p in S["presets"]) + ". The BI models are "
          + ", ".join(f"\"{m['title']}\"" for m in S["bi"]["models"]) + f" (`bi/tables/{S['domain']}/`).", "",
          f"## Step {n + 1}. Regenerate the sample (build-time)", "", "```",
          f"python modules/{S['id']}/tools/gen_{S['id'].replace('-', '_')}_sample.py --out <test-data folder> --end 2026-12-06 --days 14 --seed 20261206", "```", "",
          "The same seed gives the same rows.", "",
          "## What to try next", "", S["next_text"], ""]
    return "\n".join(L)
