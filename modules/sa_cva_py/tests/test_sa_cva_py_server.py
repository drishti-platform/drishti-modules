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
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pytest

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE / "python"))
from sa_cva import engines, maths  # noqa: E402
from sa_cva.params import Rules  # noqa: E402

HOME = Path(os.environ.get("DRISHTI_HOME", "/nonexistent"))
JARS = sorted((HOME / "lib").glob("drishti-server-*-exec.jar")) if HOME.is_dir() else []
PY = os.environ.get("DRISHTI_PYTHON", "")
JAVA = Path(os.environ.get("DRISHTI_JAVA", "/usr/lib/jvm/java-25-openjdk-amd64/bin/java"))
DAY = "2026-12-04"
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


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    work = tmp_path_factory.mktemp("sa-cva-server")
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
    for kind, key in (("cva-sensitivities", "SENS_ID"), ("cva-exposures", "EXPOSURE_ID")):
        f = MODULE / "data" / "testdata" / "sa_cva_py" / kind / f"{kind}.{DAY}.jsonl.gz"
        load = subprocess.run([PY, str(HOME / "tools" / "drishti.py"), "lake", "build", "--from", str(f), "--lake", str(lake), "--new-table", "--domain", "sa_cva_py",
                               "--kind", kind, "--table", kind, "--key", key, "--as-of", DAY, "--mode", "overwrite-dates", "-q"],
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
                             "--drishti.security.roles.ruled.raw=true", f"--drishti.security.roles.ruled.rows.cva-sensitivities={RULE}"],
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


def test_a_row_rule_holds_on_the_python_engine_s_input(server):
    rules = Rules.load()
    every = [r for r in _shipped("cva-sensitivities") if r["business_date"] == DAY]
    mine = [r for r in every if r["COUNTERPARTY_ID"] == "CP001"]
    assert 0 < len(mine) < len(every)
    want_all = engines.sacva_rows(maths.sa_cva(engines.sens_of(every, DAY), rules), DAY, rules)
    want_mine = engines.sacva_rows(maths.sa_cva(engines.sens_of(mine, DAY), rules), DAY, rules)
    total = lambda rows: next(r for r in rows if r["LEVEL"] == "TOTAL")["CAPITAL"]  # noqa: E731
    admin = _total(_get(server, "/api/v1/engines/sa-cva-sacva/outputs/sacva-capital", "drishti-dev-admin", ["admin"], **{"as-of": DAY}))
    made = urllib.request.Request(server["base"] + "/api/v1/admin/users", method="POST", headers={"Content-Type": "application/json",
                                  "Authorization": "Bearer " + _token(server["secret"], "drishti-dev-admin", ["admin"])},
                                  data=json.dumps({"username": "ruth", "roles": ["ruled"], "password": "ruled-pass-" + secrets.token_hex(4)}).encode())
    with urllib.request.urlopen(made, timeout=60) as r:          # a person of the identity store: a token of nobody is refused (401)
        assert r.status == 201
    ruled = _total(_get(server, "/api/v1/engines/sa-cva-sacva/outputs/sacva-capital", "ruth", ["ruled"], **{"as-of": DAY}))
    assert admin["CAPITAL"] == pytest.approx(total(want_all), rel=1e-12) == pytest.approx(total(_shipped("sacva-capital")), rel=1e-12)
    assert ruled["CAPITAL"] == pytest.approx(total(want_mine), rel=1e-12) and ruled["CAPITAL"] != pytest.approx(admin["CAPITAL"])


def test_nothing_in_the_run_folder_is_java_code(server):
    assert [p for p in server["work"].rglob("*") if p.suffix in (".jar", ".class")] == []
