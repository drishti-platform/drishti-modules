# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module on a real server, from its .dmod alone, with no Java toolchain: ``javac`` and ``mvn`` are not on PATH and JAVA_HOME is unset; the
server is started by the absolute path of its own runtime. The engine runs; the Playground's demo answer is the acceptance figure; nothing in the
package or the run folder is a .jar or a .class; a person whose role has a row rule on the counterparties, exposures and large exposures gets the
figures of the rows the rule lets through, computed from exactly those rows, while an administrator gets the shipped figures; and each cell of the
access grid for large exposures holds on every way out (the page, the JSON API, the files, the explanation handed to Ask).

Marked ``server`` and skipped unless ``DRISHTI_HOME`` names a Drishti checkout or install with ``lib/drishti-server-*-exec.jar`` and ``tools/drishti.py``,
and ``DRISHTI_PYTHON`` names the node's Python: the nightly rehearsal sets both (``pytest -m server``); a quick run leaves it out."""
from __future__ import annotations

import base64
import gzip
import hashlib
import hmac
import json
import os
import secrets
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402
sys.path.insert(0, str(MODULE / "python"))
from large_exposures import engines, maths, report  # noqa: E402
from large_exposures.params import Rules  # noqa: E402
from large_exposures.schema import OUTPUTS  # noqa: E402

HOME = Path(os.environ.get("DRISHTI_HOME", "/nonexistent"))
JARS = sorted((HOME / "lib").glob("drishti-server-*-exec.jar")) if HOME.is_dir() else []
PY = os.environ.get("DRISHTI_PYTHON", "")
JAVA = Path(os.environ.get("DRISHTI_JAVA", "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"))
DAY = sample_dates.latest_quarter_end(MODULE)
GOLDEN = 0.2703333333333333            # tests/large_exposures_py.acceptance.yaml: the Alder group's share of Tier 1 in the demo book
MINE, OTHER = "CP-206", "CP-209"       # the counterparty the rule shows (alone, no provider, no parent) and one it hides whole
RULE = f"COUNTERPARTY_ID = '{MINE}'"
INPUTS = (("le-counterparties", "COUNTERPARTY_ID"), ("le-exposures", "EXPOSURE_ID"), ("le-capital", "CAPITAL_ID"))
RULED = ("le-counterparties", "le-exposures", "large-exposures")

pytestmark = [pytest.mark.server,
              pytest.mark.skipif(not JARS or not (HOME / "tools" / "drishti.py").is_file() or not PY or not JAVA.is_file() or sys.platform == "win32",
                                 reason="needs DRISHTI_HOME (lib/drishti-server-*-exec.jar, tools/drishti.py), DRISHTI_PYTHON and a Java runtime; Linux")]


def _token(secret: str, user: str, roles: list[str]) -> str:
    b = lambda x: base64.urlsafe_b64encode(x).rstrip(b"=").decode()  # noqa: E731
    h = b(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    c = b(json.dumps({"sub": user, "roles": roles, "exp": int(time.time()) + 900}).encode())
    return h + "." + c + "." + b(hmac.new(secret.encode(), (h + "." + c).encode(), hashlib.sha256).digest())


def _no_toolchain_env(work: Path, extra: dict) -> dict:
    """PATH holds a few shell tools only: no javac, no mvn; JAVA_HOME is not set."""
    bin_ = work / "bin"
    bin_.mkdir(exist_ok=True)
    for t in ("sh", "bash", "env", "uname", "id", "cat", "ls"):
        found = shutil.which(t)
        if found and not (bin_ / t).exists():
            (bin_ / t).symlink_to(found)
    env = {"HOME": str(work), "PATH": str(bin_), "TMPDIR": str(work / "tmp"), "DRISHTI_HOME": str(HOME), "DRISHTI_PYTHON": PY, **extra}
    assert shutil.which("javac", path=env["PATH"]) is None and shutil.which("mvn", path=env["PATH"]) is None and "JAVA_HOME" not in env
    return env


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    work = tmp_path_factory.mktemp("large-exposures-server")
    (work / "tmp").mkdir()
    env = _no_toolchain_env(work, {})
    dist = work / "dist"
    done = subprocess.run([str(JAVA), "-jar", str(JARS[-1]), "module", "pack", str(MODULE), "--out", str(dist)], env=env, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    dmod = next(dist.glob("large_exposures_py-*.dmod"))
    with zipfile.ZipFile(dmod) as z:
        assert [n for n in z.namelist() if n.endswith((".jar", ".class"))] == []
    mods, data = work / "modules", work / "data"
    mods.mkdir()
    shutil.copy(dmod, mods / dmod.name)
    lake = data / "delta" / "large_exposures_py"
    for kind, key in INPUTS:
        f = MODULE / "data" / "testdata" / "large_exposures_py" / kind / f"{kind}.{DAY}.jsonl.gz"
        load = subprocess.run([PY, str(HOME / "tools" / "drishti.py"), "lake", "build", "--from", str(f), "--lake", str(lake), "--new-table", "--domain", "large_exposures_py",
                               "--kind", kind, "--table", kind, "--key", key, "--as-of", DAY, "--mode", "overwrite-dates", "-q"],
                              env={**os.environ, "TMPDIR": str(work / "tmp")}, capture_output=True, text=True, timeout=600)
        assert load.returncode in (0, 2), load.stdout + load.stderr
    (work / "placement.yaml").write_text("modules:\n  large_exposures_py:\n    parts:\n" + "".join(f"      {p}: {{ nodes: [local], allow-all: true }}\n" for p in ("api", "compute")))
    secret = secrets.token_hex(32)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = open(work / "server.log", "w")
    proc = subprocess.Popen([str(JAVA), "-Xmx2g", f"-Djava.io.tmpdir={work / 'tmp'}", "-jar", str(JARS[-1]), f"--server.port={port}",
                             f"--drishti.modules.home={mods}", f"--drishti.data.dir={data}", f"--drishti.placement.file={work / 'placement.yaml'}",
                             "--drishti.security.enabled=true",
                             *[f"--drishti.security.roles.ruled.kinds[{i}]={k}" for i, k in enumerate(RULED + ("le-capital",))],
                             "--drishti.security.roles.ruled.raw=true", *[f"--drishti.security.roles.ruled.rows.{k}={RULE}" for k in RULED],
                             "--drishti.security.roles.closed.kinds[0]=large-exposures", "--drishti.security.roles.closed.raw=true"],
                            env=_no_toolchain_env(work, {"DRISHTI_TOKEN_SECRET": secret}), stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    base = f"http://127.0.0.1:{port}"
    try:
        for _ in range(200):
            assert proc.poll() is None, (work / "server.log").read_text()[-3000:]
            try:
                with urllib.request.urlopen(base + "/actuator/health/readiness", timeout=3):
                    break
            except OSError:
                time.sleep(2)
        yield {"base": base, "secret": secret, "work": work}
    finally:
        os.killpg(proc.pid, signal.SIGTERM)
        try:
            proc.wait(60)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
        log.close()


@pytest.fixture(scope="module")
def people(server):
    """ruth: the row rule on the counterparties, exposures and large exposures (role ruled); cleo: a role that opens large-exposures only, not its
    inputs (role closed). People of the identity store: a token of nobody is refused (401)."""
    for user, role in (("ruth", "ruled"), ("cleo", "closed")):
        made = urllib.request.Request(server["base"] + "/api/v1/admin/users", method="POST", headers={"Content-Type": "application/json",
                                      "Authorization": "Bearer " + _token(server["secret"], "drishti-dev-admin", ["admin"])},
                                      data=json.dumps({"username": user, "roles": [role], "password": role + "-pass-" + secrets.token_hex(4)}).encode())
        with urllib.request.urlopen(made, timeout=60) as r:
            assert r.status == 201
    return {"limited": ("ruth", ["ruled"]), "none": ("cleo", ["closed"])}


def _get(server, path: str, user: str, roles: list[str], **params) -> dict:
    url = server["base"] + path + ("?" + urllib.parse.urlencode(params) if params else "")
    for _ in range(30):                                          # 429: the engine's worker is still starting; the host says when to come back
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + _token(server["secret"], user, roles)})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(min(float(e.headers.get("Retry-After") or 2), 5))
    raise AssertionError(f"{path}: still 429 after 30 tries")



def _shipped(kind: str) -> list[dict]:
    with gzip.open(MODULE / "data" / "testdata" / "large_exposures_py" / kind / f"{kind}.{DAY}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _rows(answer: dict) -> list[dict]:
    t = answer["tables"][0]
    cols = [c if isinstance(c, str) else c["name"] for c in t["columns"]]
    return [dict(zip(cols, row)) for row in t["rows"]]


def test_the_engine_runs_from_the_package_with_no_java_toolchain(server):
    assert _get(server, "/api/v1/engines/large-exposures", "drishti-dev-admin", ["admin"])["state"] == "running"


def test_the_playground_demo_answer_is_the_acceptance_figure(server):
    rows = _rows(_get(server, "/api/v1/engines/large-exposures/outputs/le-playground", "drishti-dev-admin", ["admin"], **{"book-from": "demo"}))
    assert rows[0]["ENTITY_ID"] == "GRP-CP-A" and rows[0]["SHARE_OF_TIER1"] == pytest.approx(GOLDEN, rel=1e-12) and rows[0]["BREACH"] is True


def test_the_largest_n_setting_and_the_osfi930_output_answer(server):
    rows = _rows(_get(server, "/api/v1/engines/large-exposures/outputs/large-exposures", "drishti-dev-admin", ["admin"], **{"as-of": DAY, "largest": 100}))
    assert rows[0]["LARGEST_N"] == 100 and sum(1 for r in rows if r["IN_LARGEST"]) == 100
    o = _rows(_get(server, "/api/v1/engines/large-exposures/outputs/le-osfi930", "drishti-dev-admin", ["admin"], **{"as-of": DAY}))
    assert o[0]["SHEET"] == "CONNECTED" and o[0]["AGGREGATE_PCT"] == pytest.approx(27.4, abs=0.005)


def test_a_row_rule_holds_on_the_python_engine_s_input(server, people):
    rules = Rules.load()
    cps, xs, cap = _shipped("le-counterparties"), _shipped("le-exposures"), _shipped("le-capital")
    mine = lambda rows: [r for r in rows if r["COUNTERPARTY_ID"] == MINE]  # noqa: E731
    assert 0 < len(mine(xs)) < len(xs)
    kind = lambda c, x: report.kind_rows(maths.run(*engines.book_of(c, x, cap, DAY), rules), DAY, rules, "t", OUTPUTS["large-exposures"])  # noqa: E731
    admin = _rows(_get(server, "/api/v1/engines/large-exposures/outputs/large-exposures", "drishti-dev-admin", ["admin"], **{"as-of": DAY}))
    ruled = _rows(_get(server, "/api/v1/engines/large-exposures/outputs/large-exposures", "ruth", ["ruled"], **{"as-of": DAY}))
    shipped = _shipped("large-exposures")
    assert [r["NET"] for r in admin] == pytest.approx([r["NET"] for r in kind(cps, xs)], rel=1e-12)
    assert [r["NET"] for r in admin] == pytest.approx([r["NET"] for r in shipped], rel=1e-12)
    expect = [r for r in kind(mine(cps), mine(xs)) if r["LEVEL"] == "TOTAL" or r["COUNTERPARTY_ID"] == MINE]
    assert [(r["ROW_ID"], r["NET"]) for r in ruled] == [(r["ROW_ID"], pytest.approx(r["NET"], rel=1e-12)) for r in expect]
    assert {r["COUNTERPARTY_ID"] for r in ruled if r["LEVEL"] != "TOTAL"} == {MINE}


def test_nothing_in_the_run_folder_is_java_code(server):
    assert [p for p in server["work"].rglob("*") if p.suffix in (".jar", ".class")] == []


# -- the access grid's large exposures cells (drishti-banking tests/access/access_grid.tsv): each way out, asked as the row-ruled role and as a role
# that may not open the module's input kinds; the administrator's answer to the same request is the control that the way tells the figure at all

GRID = MODULE.parents[2] / "drishti-banking" / "tests" / "access" / "access_grid.tsv"
CELLS = ("large-exposures.page.limited", "large-exposures.page.none", "large-exposures.json-api.limited", "large-exposures.json-api.none",
         "large-exposures.file-export.limited", "large-exposures.file-export.none", "large-exposures.ask-ai.limited", "large-exposures.ask-ai.none")


def _ask(server, method: str, path: str, user: str, roles: list[str], body=None, **params) -> tuple[int, str]:
    url = server["base"] + "/api/v1" + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": "Bearer " + _token(server["secret"], user, roles), "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")


def _figures(row: dict) -> list[str]:
    """The exposure's amount as an answer could spell it: plain and grouped, to the cent or whole, in millions as the page writes it."""
    v = float(row["AMOUNT"])
    return [f"{v:.2f}", f"{v:,.2f}", f"{v:,.0f}", f"{v:.0f}", repr(v), f"{v / 1e6:,.1f} m"]


def _ways(row: dict) -> dict[str, list[tuple]]:
    """The requests of each way out about the exposure ``row`` (and its counterparty's explanation)."""
    ref = f"le-exposures/{row['EXPOSURE_ID']}"
    return {
        "page": [("GET", f"/views/{ref}", None, {})],
        "json-api": [("GET", f"/entities/{ref}/raw", None, {}),
                     ("GET", "/engines/large-exposures/outputs/le-explain", None, {"as-of": DAY, "entity": row["COUNTERPARTY_ID"]})],
        "file-export": [("POST", "/export/csv", {"type": "view", "id": ref}, {}), ("POST", "/export/jsonl", {"type": "view", "id": ref}, {}),
                        ("POST", "/export/pdf", {"type": "view", "id": ref}, {})],
        "ask-ai": [("GET", f"/views/{ref}/explain", None, {})],
    }


def test_the_access_grid_names_this_file_for_its_large_exposures_cells():
    if not GRID.is_file():
        pytest.skip("the access grid's repository (drishti-banking) is not beside this one")
    named = sorted(line.split("\t")[0] for line in GRID.read_text(encoding="utf-8").splitlines()
                   if line.startswith("large-exposures.") and "test_large_exposures_py_server.py#test_the_access_grids_large_exposures_cells" in line)
    assert named == sorted(CELLS)


@pytest.mark.parametrize("cell", CELLS)
def test_the_access_grids_large_exposures_cells(server, people, cell):
    _, way, role = cell.split(".")
    user, roles = people[role]
    xs = _shipped("le-exposures")
    # the row the rule hides (the limited role) or a row of the role's own counterparty (the role that may not open the kind)
    row = next(r for r in xs if r["COUNTERPARTY_ID"] == (OTHER if role == "limited" else MINE) and r.get("AMOUNT", 0) >= 1000)
    told, said = [], []
    for method, path, body, params in _ways(row)[way]:
        s_admin, admin = _ask(server, method, path, "drishti-dev-admin", ["admin"], body, **params)
        status, text = _ask(server, method, path, user, roles, body, **params)
        told.append(s_admin == 200 and (any(f in admin for f in _figures(row)) or way == "ask-ai" and row["EXPOSURE_ID"] in admin))
        said.append(f"{method} {path} {params or ''}: {status} {text[:300]} (administrator: {s_admin} {admin[:300]})")
        assert not any(f in text for f in _figures(row)), f"{cell}: {said[-1]}"
        if role == "none" and status == 200 and way != "json-api":
            assert row["EXPOSURE_ID"] not in text, f"{cell}: {said[-1]}"
        if role == "limited" and way in ("page", "ask-ai"):   # the hidden record is answered as one that does not exist
            gone = f"LEE-{DAY.replace('-', '')}-99999"
            s_gone, t_gone = _ask(server, method, path.replace(row["EXPOSURE_ID"], gone), user, roles, body, **params)
            assert (status, text.replace(row["EXPOSURE_ID"], "?")) == (s_gone, t_gone.replace(gone, "?")), f"{cell}: {said[-1]} / {s_gone} {t_gone[:300]}"
    assert any(told), f"{cell}: the administrator's answer tells the figure by none of the requests, so the check proves nothing: {said}"
