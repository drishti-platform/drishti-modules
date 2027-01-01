# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""SAMPLE. The module on a real server, from its .dmod alone, with no Java toolchain: ``javac`` and ``mvn`` are not on PATH and JAVA_HOME is unset; the
server is started by the absolute path of its own runtime. Both engines run; the Playground's demo total is the 0.1.1 golden; nothing in the package or
the run folder is a .jar or a .class; and a person whose role has a row rule on ``cva-sensitivities`` gets the capital of the rows the rule lets through,
computed from exactly those rows, while an administrator gets the shipped figure.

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
from contextlib import contextmanager
from pathlib import Path

import pytest
import yaml

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parents[1] / "tools"))
import sample_dates  # noqa: E402
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import engines, maths  # noqa: E402
from sa_cva.params import Rules  # noqa: E402

HOME = Path(os.environ.get("DRISHTI_HOME", "/nonexistent"))
JARS = sorted((HOME / "lib").glob("drishti-server-*-exec.jar")) if HOME.is_dir() else []
PY = os.environ.get("DRISHTI_PYTHON", "")
JAVA = Path(os.environ.get("DRISHTI_JAVA", "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"))
DAY = sample_dates.written(MODULE)[-3]
GOLDEN = 59698.15                      # tests/sa_cva_py.acceptance.yaml: the SA-CVA capital of the demo book, the same in 0.1.1
RULE = "COUNTERPARTY_ID = 'CP001'"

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


@contextmanager
def _serve(work: Path, *extra: str):
    """A server from the module's .dmod alone, its sample data loaded, with the extra command-line settings."""
    (work / "tmp").mkdir()
    env = _no_toolchain_env(work, {})
    dist = work / "dist"
    done = subprocess.run([str(JAVA), "-jar", str(JARS[-1]), "module", "pack", str(MODULE), "--out", str(dist)], env=env, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    dmod = next(dist.glob("sa_cva_py-*.dmod"))
    with zipfile.ZipFile(dmod) as z:
        assert [n for n in z.namelist() if n.endswith((".jar", ".class"))] == []
    mods, data = work / "modules", work / "data"
    mods.mkdir()
    shutil.copy(dmod, mods / dmod.name)
    lake = data / "delta" / "sa_cva_py"
    # the columns the module's lake file promotes, kept as real columns as a real load keeps them: the hot day is made of them, and an input
    # is read in place only from columns the hot day holds (a table of documents alone is copied for the worker)
    tables = (yaml.safe_load((MODULE / "lakes" / "sa_cva_py.yaml").read_text(encoding="utf-8")) or {})["tables"]
    for kind, key in (("cva-sensitivities", "SENS_ID"), ("cva-exposures", "EXPOSURE_ID")):
        f = MODULE / "data" / "testdata" / "sa_cva_py" / kind / f"{kind}.{DAY}.jsonl.gz"
        promote = ",".join(tables[f"sa_cva_py.{kind}"]["promote"])
        load = subprocess.run([PY, str(HOME / "tools" / "drishti.py"), "lake", "build", "--from", str(f), "--lake", str(lake), "--new-table", "--domain", "sa_cva_py",
                               "--kind", kind, "--table", kind, "--key", key, "--as-of", DAY, "--mode", "overwrite-dates", "--promote", promote, "-q"],
                              env={**os.environ, "TMPDIR": str(work / "tmp")}, capture_output=True, text=True, timeout=600)
        assert load.returncode in (0, 2), load.stdout + load.stderr
    (work / "placement.yaml").write_text("modules:\n  sa_cva_py:\n    parts:\n" + "".join(f"      {p}: {{ nodes: [local], allow-all: true }}\n" for p in ("api", "compute")))
    secret = secrets.token_hex(32)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = open(work / "server.log", "w")
    proc = subprocess.Popen([str(JAVA), "-Xmx2g", f"-Djava.io.tmpdir={work / 'tmp'}", "-jar", str(JARS[-1]), f"--server.port={port}",
                             f"--drishti.modules.home={mods}", f"--drishti.data.dir={data}", f"--drishti.placement.file={work / 'placement.yaml'}",
                             "--drishti.security.enabled=true", "--drishti.security.roles.ruled.kinds[0]=cva-sensitivities", "--drishti.security.roles.ruled.kinds[1]=sacva-capital",
                             "--drishti.security.roles.ruled.raw=true", f"--drishti.security.roles.ruled.rows.cva-sensitivities={RULE}",
                             "--drishti.security.roles.closed.kinds[0]=cva-exposures", "--drishti.security.roles.closed.raw=true", *extra],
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
def server(tmp_path_factory):
    with _serve(tmp_path_factory.mktemp("sa-cva-server")) as s:
        yield s


@pytest.fixture(scope="module")
def people(server):
    """ruth: the row rule on cva-sensitivities (role ruled); cleo: a role that opens cva-exposures only (role closed). People of the identity
    store: a token of nobody is refused (401)."""
    for user, role in (("ruth", "ruled"), ("cleo", "closed")):
        made = urllib.request.Request(server["base"] + "/api/v1/admin/users", method="POST", headers={"Content-Type": "application/json",
                                      "Authorization": "Bearer " + _token(server["secret"], "drishti-dev-admin", ["admin"])},
                                      data=json.dumps({"username": user, "roles": [role], "password": role + "-pass-" + secrets.token_hex(4)}).encode())
        with urllib.request.urlopen(made, timeout=60) as r:
            assert r.status == 201
    return {"limited": ("ruth", ["ruled"]), "none": ("cleo", ["closed"])}


def _get(server, path: str, user: str, roles: list[str], **params) -> dict:
    url = server["base"] + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + _token(server["secret"], user, roles)})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def _total(answer: dict) -> dict:
    t = answer["tables"][0]
    cols = [c if isinstance(c, str) else c["name"] for c in t["columns"]]
    return next(r for r in (dict(zip(cols, row)) for row in t["rows"]) if r["LEVEL"] == "TOTAL")


def _shipped(kind: str) -> list[dict]:
    with gzip.open(MODULE / "data" / "testdata" / "sa_cva_py" / kind / f"{kind}.{DAY}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def test_both_engines_run_from_the_package_with_no_java_toolchain(server):
    for e in ("sa-cva-sacva", "sa-cva-bacva"):
        assert _get(server, f"/api/v1/engines/{e}", "drishti-dev-admin", ["admin"])["state"] == "running"


def test_the_playground_demo_total_is_the_golden(server):
    t = _total(_get(server, "/api/v1/engines/sa-cva-sacva/outputs/sacva-playground", "drishti-dev-admin", ["admin"], **{"book-from": "demo"}))
    assert t["CAPITAL"] == pytest.approx(GOLDEN, abs=0.01)


def test_a_row_rule_holds_on_the_python_engine_s_input(server, people):
    rules = Rules.load()
    every = [r for r in _shipped("cva-sensitivities") if r["business_date"] == DAY]
    mine = [r for r in every if r["COUNTERPARTY_ID"] == "CP001"]
    assert 0 < len(mine) < len(every)
    want_all = engines.sacva_rows(maths.sa_cva(engines.sens_of(every, DAY), rules), DAY, rules)
    want_mine = engines.sacva_rows(maths.sa_cva(engines.sens_of(mine, DAY), rules), DAY, rules)
    total = lambda rows: next(r for r in rows if r["LEVEL"] == "TOTAL")["CAPITAL"]  # noqa: E731
    admin = _total(_get(server, "/api/v1/engines/sa-cva-sacva/outputs/sacva-capital", "drishti-dev-admin", ["admin"], **{"as-of": DAY}))
    ruled = _total(_get(server, "/api/v1/engines/sa-cva-sacva/outputs/sacva-capital", "ruth", ["ruled"], **{"as-of": DAY}))
    assert admin["CAPITAL"] == pytest.approx(total(want_all), rel=1e-12) == pytest.approx(total(_shipped("sacva-capital")), rel=1e-12)
    assert ruled["CAPITAL"] == pytest.approx(total(want_mine), rel=1e-12) and ruled["CAPITAL"] != pytest.approx(admin["CAPITAL"])


def _rows(server, output: str, **params) -> list[dict]:
    t = _get(server, f"/api/v1/engines/sa-cva-sacva/outputs/{output}", "drishti-dev-admin", ["admin"], **params)["tables"][0]
    cols = [c if isinstance(c, str) else c["name"] for c in t["columns"]]
    return [dict(zip(cols, row)) for row in t["rows"]]


def _wait_hot(server, suffix: str) -> None:
    """Waits until the hot memory has built the day of a table whose target ends with ``suffix``."""
    for _ in range(120):
        entries = _get(server, "/api/v1/admin/hot", "drishti-dev-admin", ["admin"])["entries"]
        if any(e["target"].endswith(suffix) and str(e["date"]) == DAY and e["file"] for e in entries):
            return
        time.sleep(1)
    pytest.fail(f"no hot file of {suffix} for {DAY}: the sample's table is not kept hot, so no input of it is read in place")


@pytest.mark.parametrize("hot", [False, True], ids=["written", "read-in-place"])
def test_every_capital_cell_equals_the_shipped_one(tmp_path_factory, hot):
    """The proof of the reader: cold (a written copy) and hot (the host's file read in place) give the rows of the shipped ``sacva-capital``,
    computed before the engines read through the SDK's columns, cell for cell; only the version column may differ."""
    shipped = {r["ROW_ID"]: r for r in _shipped("sacva-capital") if r["business_date"] == DAY}
    with _serve(tmp_path_factory.mktemp("sa-cva-proof"), f"--drishti.hot.enabled={str(hot).lower()}") as s:
        if hot:                                                    # another question first, so the day is built and the one below is new
            _rows(s, "sacva-book", **{"as-of": DAY, "netting-set": OTHER_NS})
            _wait_hot(s, "-cva-sensitivities")
        rows = _rows(s, "sacva-capital", **{"as-of": DAY})
        # No check of the wire here: the host's line that names the files a lease maps is a DEBUG line of the platform logger, which the server's
        # log does not carry, and the host exposes no count of reads in place. The hot run proves the day is built hot (above) and the rows below.
    assert {r["ROW_ID"] for r in rows} == set(shipped)
    for r in rows:
        want = shipped[r["ROW_ID"]]
        for column, value in r.items():
            if column in ("source", "loaded_at"):
                continue
            expected = want.get(column)
            if isinstance(expected, float):
                assert value == pytest.approx(expected, rel=1e-12), (r["ROW_ID"], column)
            else:
                assert value == expected, (r["ROW_ID"], column)


def test_nothing_in_the_run_folder_is_java_code(server):
    assert [p for p in server["work"].rglob("*") if p.suffix in (".jar", ".class")] == []


# -- the access grid's SA-CVA cells (drishti-banking tests/access/access_grid.tsv): each way out, asked as the row-ruled role and as a role that
# may not open the module's kinds; the administrator's answer to the same request is the control that the way tells the figure at all

GRID = MODULE.parents[2] / "drishti-banking" / "tests" / "access" / "access_grid.tsv"
CELLS = ("sa-cva.page.limited", "sa-cva.page.none", "sa-cva.json-api.limited", "sa-cva.json-api.none", "sa-cva.file-export.limited",
         "sa-cva.file-export.none", "sa-cva.ask-ai.limited", "sa-cva.ask-ai.none")
OTHER_NS = "NS-002"                    # a netting set of counterparty CP002 alone: the rule hides every row of it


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
    """The sensitivity of a row as an answer could spell it: plain and grouped, to the cent or whole."""
    v = float(row["SENSITIVITY"])
    return [f"{v:.2f}", f"{v:,.2f}", f"{v:,.0f}", f"{v:.0f}"]


def _ways(row: dict) -> dict[str, list[tuple]]:
    """The requests of each way out about the sensitivity ``row``."""
    ref = f"cva-sensitivities/{row['SENS_ID']}"
    return {
        "page": [("GET", f"/views/{ref}", None, {})],
        "json-api": [("GET", f"/entities/{ref}/raw", None, {}),
                     ("GET", "/engines/sa-cva-sacva/outputs/sacva-book", None, {"as-of": DAY, "netting-set": row["NETTING_SET_ID"]})],
        "file-export": [("POST", "/export/csv", {"type": "view", "id": ref}, {}), ("POST", "/export/jsonl", {"type": "view", "id": ref}, {}),
                        ("POST", "/export/pdf", {"type": "view", "id": ref}, {})],
        "ask-ai": [("GET", f"/views/{ref}/explain", None, {})],
    }


def test_the_access_grid_names_this_file_for_its_cells():
    if not GRID.is_file():
        pytest.skip("the access grid's repository (drishti-banking) is not beside this one")
    named = sorted(line.split("\t")[0] for line in GRID.read_text(encoding="utf-8").splitlines()
                   if line.startswith("sa-cva.") and "test_sa_cva_py_server.py#test_the_access_grid_cells_of_this_module" in line)
    assert named == sorted(CELLS)


@pytest.mark.parametrize("cell", CELLS)
def test_the_access_grid_cells_of_this_module(server, people, cell):
    _, way, role = cell.split(".")
    user, roles = people[role]
    every = [r for r in _shipped("cva-sensitivities") if r["business_date"] == DAY]
    # the row the rule hides (the limited role) or the role's own counterparty's row (the role that may not open the kind)
    row = next(r for r in every if (r["NETTING_SET_ID"] == OTHER_NS) == (role == "limited") and r["COUNTERPARTY_ID"] in ("CP001", "CP002")
               and r["SENS_SOURCE"] == "CVA")
    told, said = [], []
    for method, path, body, params in _ways(row)[way]:
        s_admin, admin = _ask(server, method, path, "drishti-dev-admin", ["admin"], body, **params)
        status, text = _ask(server, method, path, user, roles, body, **params)
        # the control: the administrator's answer tells the figure, or (the page's explanation, which the Ask hands over, carries the page's
        # layout and data stamp, not each value) at least the record
        told.append(s_admin == 200 and (any(f in admin for f in _figures(row)) or way == "ask-ai" and row["SENS_ID"] in admin))
        said.append(f"{method} {path} {params or ''}: {status} {text[:300]} (administrator: {s_admin} {admin[:300]})")
        assert not any(f in text for f in _figures(row)), f"{cell}: {said[-1]}"
        if role == "none" and status == 200 and way != "json-api":
            assert row["SENS_ID"] not in text, f"{cell}: {said[-1]}"
        if role == "limited" and way in ("page", "ask-ai"):   # the hidden record is answered as one that does not exist: nothing tells it is there
            gone = f"SNS-{DAY.replace('-', '')}-99999"
            s_gone, t_gone = _ask(server, method, path.replace(row["SENS_ID"], gone), user, roles, body, **params)
            assert (status, text.replace(row["SENS_ID"], "?")) == (s_gone, t_gone.replace(gone, "?")), f"{cell}: {said[-1]} / {s_gone} {t_gone[:300]}"
    assert any(told), f"{cell}: the administrator's answer tells the figure by none of the requests, so the check proves nothing: {said}"
