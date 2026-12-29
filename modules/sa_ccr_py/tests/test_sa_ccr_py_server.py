# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The module on a real server, from its .dmod alone, with no Java toolchain: ``javac`` and ``mvn`` are not on PATH and JAVA_HOME is unset; the
server is started by the absolute path of its own runtime. The engine runs; the Playground's demo EAD is the golden; the exposure what-if's proxy
answers by engine id; nothing in the package or the run folder is a .jar or a .class; and a person whose role has a row rule on the trades and
netting sets gets the EAD of the rows the rule lets through, computed from exactly those rows, while an administrator gets the shipped figure.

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
from sa_ccr import engines, maths  # noqa: E402
from sa_ccr.params import Rules  # noqa: E402

HOME = Path(os.environ.get("DRISHTI_HOME", "/nonexistent"))
JARS = sorted((HOME / "lib").glob("drishti-server-*-exec.jar")) if HOME.is_dir() else []
PY = os.environ.get("DRISHTI_PYTHON", "")
JAVA = Path(os.environ.get("DRISHTI_JAVA", "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"))
DAY = sample_dates.written(MODULE)[-1]
GOLDEN = 2_347_926.78                  # tests/sa_ccr_py.acceptance.yaml: the EAD of the demo book
RULE = "COUNTERPARTY_ID = 'CP-001'"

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
    work = tmp_path_factory.mktemp("sa-ccr-server")
    (work / "tmp").mkdir()
    env = _no_toolchain_env(work, {})
    dist = work / "dist"
    done = subprocess.run([str(JAVA), "-jar", str(JARS[-1]), "module", "pack", str(MODULE), "--out", str(dist)], env=env, capture_output=True, text=True, timeout=600)
    assert done.returncode == 0, done.stdout + done.stderr
    dmod = next(dist.glob("sa_ccr_py-*.dmod"))
    with zipfile.ZipFile(dmod) as z:
        assert [n for n in z.namelist() if n.endswith((".jar", ".class"))] == []
    mods, data = work / "modules", work / "data"
    mods.mkdir()
    shutil.copy(dmod, mods / dmod.name)
    # the module's own tables, and the bank's supplied figures in the table they have always had (credit.sa-ccr of the lake demo)
    for kind, key, lake, domain in (("saccr-trades", "TRADE_ID", "sa_ccr_py", "sa_ccr_py"), ("saccr-netting-sets", "NETTING_SET_ID", "sa_ccr_py", "sa_ccr_py"),
                                    ("saccr-ead", "ROW_ID", "sa_ccr_py", "sa_ccr_py"), ("sa-ccr", "CALC_ID", "demo", "credit")):
        f = MODULE / "data" / "testdata" / "sa_ccr_py" / kind / f"{kind}.{DAY}.jsonl.gz"
        load = subprocess.run([PY, str(HOME / "tools" / "drishti.py"), "lake", "build", "--from", str(f), "--lake", str(data / "delta" / lake), "--new-table", "--domain", domain,
                               "--kind", kind, "--table", kind, "--key", key, "--as-of", DAY, "--mode", "overwrite-dates", "-q"],
                              env={**os.environ, "TMPDIR": str(work / "tmp")}, capture_output=True, text=True, timeout=600)
        assert load.returncode in (0, 2), load.stdout + load.stderr
    (work / "placement.yaml").write_text("modules:\n  sa_ccr_py:\n    parts:\n" + "".join(f"      {p}: {{ nodes: [local], allow-all: true }}\n" for p in ("api", "compute")))
    secret = secrets.token_hex(32)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    log = open(work / "server.log", "w")
    proc = subprocess.Popen([str(JAVA), "-Xmx2g", f"-Djava.io.tmpdir={work / 'tmp'}", "-jar", str(JARS[-1]), f"--server.port={port}",
                             f"--drishti.modules.home={mods}", f"--drishti.data.dir={data}", f"--drishti.placement.file={work / 'placement.yaml'}",
                             "--drishti.security.enabled=true", "--drishti.security.roles.ruled.kinds[0]=saccr-trades", "--drishti.security.roles.ruled.kinds[1]=saccr-netting-sets",
                             "--drishti.security.roles.ruled.kinds[2]=saccr-ead",
                             "--drishti.security.roles.ruled.raw=true", f"--drishti.security.roles.ruled.rows.saccr-trades={RULE}", f"--drishti.security.roles.ruled.rows.saccr-netting-sets={RULE}",
                             "--drishti.security.roles.closed.kinds[0]=saccr-ead", "--drishti.security.roles.closed.raw=true"],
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
    """ruth: the row rule on the trades and netting sets (role ruled); cleo: a role that opens saccr-ead only (role closed). People of the identity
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


def _total(answer: dict) -> dict:
    t = answer["tables"][0]
    cols = [c if isinstance(c, str) else c["name"] for c in t["columns"]]
    return next(r for r in (dict(zip(cols, row)) for row in t["rows"]) if r["LEVEL"] == "TOTAL")


def _shipped(kind: str) -> list[dict]:
    with gzip.open(MODULE / "data" / "testdata" / "sa_ccr_py" / kind / f"{kind}.{DAY}.jsonl.gz", "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def _rows(answer: dict) -> list[dict]:
    t = answer["tables"][0]
    cols = [c if isinstance(c, str) else c["name"] for c in t["columns"]]
    return [dict(zip(cols, row)) for row in t["rows"]]


def test_the_engine_runs_from_the_package_with_no_java_toolchain(server):
    assert _get(server, "/api/v1/engines/sa-ccr", "drishti-dev-admin", ["admin"])["state"] == "running"


def test_the_playground_demo_ead_is_the_golden(server):
    rows = _rows(_get(server, "/api/v1/engines/sa-ccr/outputs/saccr-playground", "drishti-dev-admin", ["admin"], **{"book-from": "demo"}))
    assert next(r for r in rows if r["LEVEL"] == "SET")["EAD"] == pytest.approx(GOLDEN, abs=0.01)


def test_the_exposure_proxy_answers_by_engine_id(server):
    body = {"outputs": ["saccr-proxy"], "params": {"candidates": [{"id": "C1", "asset-class": "FX", "notional": 1e7, "delta": 1, "life-years": 1}]}}
    status, text = _ask(server, "POST", "/engines/sa-ccr/output", "drishti-dev-admin", ["admin"], body)
    assert status == 200, text
    rows = _rows(json.loads(text))
    assert [r["SCALE"] for r in rows] == [400_000.0] and rows[0]["ASSET_CLASS"] == "FX"


def test_a_row_rule_holds_on_the_python_engine_s_input(server, people):
    rules = Rules.load()
    sets, trades = _shipped("saccr-netting-sets"), _shipped("saccr-trades")
    mine_sets = [r for r in sets if r["COUNTERPARTY_ID"] == "CP-001"]
    mine_trades = [r for r in trades if r["COUNTERPARTY_ID"] == "CP-001"]
    assert 0 < len(mine_trades) < len(trades)
    total = lambda s, t: engines.ead_rows(maths.ead_all(*engines.book_of(s, t, DAY), rules), DAY, rules)[0]["EAD"]  # noqa: E731
    admin = _total(_get(server, "/api/v1/engines/sa-ccr/outputs/saccr-ead", "drishti-dev-admin", ["admin"], **{"as-of": DAY}))
    ruled = _total(_get(server, "/api/v1/engines/sa-ccr/outputs/saccr-ead", "ruth", ["ruled"], **{"as-of": DAY}))
    assert admin["EAD"] == pytest.approx(total(sets, trades), rel=1e-12) == pytest.approx(_shipped("saccr-ead")[0]["EAD"], rel=1e-12)
    assert ruled["EAD"] == pytest.approx(total(mine_sets, mine_trades), rel=1e-12) and ruled["EAD"] != pytest.approx(admin["EAD"])


def _panel(view: dict, pid: str) -> dict:
    return next(p for p in view.get("panels", []) if p.get("id") == pid)


def test_the_saccr_page_sets_the_bank_s_supplied_figure_beside_the_module_s(server):
    # one function, SACCR: the module's row of a netting set, and the bank's own figure of that set (kind sa-ccr) beside it with the difference
    supplied = {r["NETTING_SET"]: r for r in _shipped("sa-ccr")}
    mine = {r["NETTING_SET_ID"]: r for r in _shipped("saccr-ead") if r["LEVEL"] == "NETTING_SET"}
    record = _get(server, "/api/v1/views/sa-ccr/SACCR-NS-0003", "drishti-dev-admin", ["admin"])
    assert record["mnemonic"] == "CCRSUP" and '"error"' not in json.dumps(record), json.dumps(record)[:600]
    raw = _get(server, "/api/v1/entities/sa-ccr/SACCR-NS-0003/raw", "drishti-dev-admin", ["admin"])["data"]
    assert raw["EAD"] == supplied["NS-0003"]["EAD"] == 249916 and raw["NETTING_SET"] == "NS-0003"
    page = _get(server, f"/api/v1/views/saccr-ead/SACCR-{DAY.replace('-', '')}-NS-NS-0003", "drishti-dev-admin", ["admin"])
    panel = json.dumps(_panel(page, "supplied"))
    assert '"error"' not in panel and "SACCR-NS-0003" in panel, panel[:800]
    diff = supplied["NS-0003"]["EAD"] - mine["NS-0003"]["EAD"]
    assert round(diff) == -7605, diff
    assert "249,916" in panel and "257,521" in panel and "7,605" in panel, panel[:1200]      # supplied, here, and the difference
    # a netting set with no supplied figure: the panel is there and empty, never an error
    empty = json.dumps(_panel(_get(server, f"/api/v1/views/saccr-ead/SACCR-{DAY.replace('-', '')}-NS-NS-0200", "drishti-dev-admin", ["admin"]), "supplied"))
    assert '"error"' not in empty and "SACCR-NS-" not in empty, empty[:800]


def test_nothing_in_the_run_folder_is_java_code(server):
    assert [p for p in server["work"].rglob("*") if p.suffix in (".jar", ".class")] == []


# -- the access grid's SA-CCR cells (drishti-banking tests/access/access_grid.tsv): each way out, asked as the row-ruled role and as a role that
# may not open the module's input kinds; the administrator's answer to the same request is the control that the way tells the figure at all

GRID = MODULE.parents[2] / "drishti-banking" / "tests" / "access" / "access_grid.tsv"
CELLS = ("sa-ccr.page.limited", "sa-ccr.page.none", "sa-ccr.json-api.limited", "sa-ccr.json-api.none", "sa-ccr.file-export.limited",
         "sa-ccr.file-export.none", "sa-ccr.ask-ai.limited", "sa-ccr.ask-ai.none")
OTHER = "CP-002"                       # a counterparty the rule hides whole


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
    """The trade's MTM as an answer could spell it: plain and grouped, to the cent or whole, its digits with any minus sign (a page writes −)."""
    v = float(row["MTM"])
    return [f"{v:.2f}", f"{v:,.2f}", f"{v:,.0f}", f"{v:.0f}", repr(v), f"{abs(v):,.2f}", f"{abs(v):,.0f}", f"{abs(v):.2f}"]


def _ways(row: dict) -> dict[str, list[tuple]]:
    """The requests of each way out about the trade ``row``."""
    ref = f"saccr-trades/{row['TRADE_ID']}"
    return {
        "page": [("GET", f"/views/{ref}", None, {})],
        "json-api": [("GET", f"/entities/{ref}/raw", None, {}),
                     ("GET", "/engines/sa-ccr/outputs/saccr-book", None, {"as-of": DAY, "netting-set": row["NETTING_SET_ID"]})],
        "file-export": [("POST", "/export/csv", {"type": "view", "id": ref}, {}), ("POST", "/export/jsonl", {"type": "view", "id": ref}, {}),
                        ("POST", "/export/pdf", {"type": "view", "id": ref}, {})],
        "ask-ai": [("GET", f"/views/{ref}/explain", None, {})],
    }


def test_the_access_grid_names_this_file_for_its_sa_ccr_cells():
    if not GRID.is_file():
        pytest.skip("the access grid's repository (drishti-banking) is not beside this one")
    named = sorted(line.split("\t")[0] for line in GRID.read_text(encoding="utf-8").splitlines()
                   if line.startswith("sa-ccr.") and "test_sa_ccr_py_server.py#test_the_access_grids_sa_ccr_cells" in line)
    assert named == sorted(CELLS)


@pytest.mark.parametrize("cell", CELLS)
def test_the_access_grids_sa_ccr_cells(server, people, cell):
    _, way, role = cell.split(".")
    user, roles = people[role]
    trades = _shipped("saccr-trades")
    # the row the rule hides (the limited role) or a row of the role's own counterparty (the role that may not open the kind)
    row = next(r for r in trades if r["COUNTERPARTY_ID"] == (OTHER if role == "limited" else "CP-001") and abs(r["MTM"]) >= 1000)
    told, said = [], []
    for method, path, body, params in _ways(row)[way]:
        s_admin, admin = _ask(server, method, path, "drishti-dev-admin", ["admin"], body, **params)
        status, text = _ask(server, method, path, user, roles, body, **params)
        told.append(s_admin == 200 and (any(f in admin for f in _figures(row)) or way == "ask-ai" and row["TRADE_ID"] in admin))
        said.append(f"{method} {path} {params or ''}: {status} {text[:300]} (administrator: {s_admin} {admin[:300]})")
        assert not any(f in text for f in _figures(row)), f"{cell}: {said[-1]}"
        if role == "none" and status == 200 and way != "json-api":
            assert row["TRADE_ID"] not in text, f"{cell}: {said[-1]}"
        if role == "limited" and way in ("page", "ask-ai"):   # the hidden record is answered as one that does not exist
            gone = "TRD-99999"
            s_gone, t_gone = _ask(server, method, path.replace(row["TRADE_ID"], gone), user, roles, body, **params)
            assert (status, text.replace(row["TRADE_ID"], "?")) == (s_gone, t_gone.replace(gone, "?")), f"{cell}: {said[-1]} / {s_gone} {t_gone[:300]}"
    assert any(told), f"{cell}: the administrator's answer tells the figure by none of the requests, so the check proves nothing: {said}"
