# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``energy_analytics_py`` command group (module.yaml ``cli:``). The module's logic is the Python package in ``python/energy_analytics``; this group reads
the module for you and loads its committed test data into a lake. The outputs are computed by its engines in the kernel's Python worker pool (module.yaml
``python:``), on demand and when the inputs load, never from this command line.

    drishti.py energy_analytics_py kinds
    drishti.py energy_analytics_py explain <kind>
    drishti.py energy_analytics_py check
    drishti.py energy_analytics_py build --lake <name or folder> [--only <kind>] [--dry-run]

``check`` prints which of the module's host libraries this node's Python lacks and the command to install them; nothing here installs anything.
``build`` loads the seven outputs of the module's test data, so they can be opened before the first daily refresh.
"""
import argparse
import contextlib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
DOMAIN = "energy_analytics_py"
#: kind: the field that identifies one record (lakes/energy_analytics_py.yaml)
KINDS = {"price-profile": "PROFILE_ID", "price-volatility": "VOL_ID", "hub-correlation": "CORR_ID", "price-duration": "DUR_ID",
         "mix-share": "MIX_ID", "load-price-fit": "FIT_ID", "storage-band": "BAND_ID"}


@contextlib.contextmanager
def _home():
    """The module's folder: where this file is installed; for a package (.dmod), its data files and packs unpacked into a scratch folder, removed after."""
    head, bang, _ = str(__file__).partition(".dmod!")
    if not bang:
        yield MODULE
        return
    with tempfile.TemporaryDirectory(prefix=f"{DOMAIN}-module-") as tmp, zipfile.ZipFile(head + ".dmod") as z:
        z.extractall(tmp, [n for n in z.namelist() if n.startswith(("data/testdata/", "packs/")) and not n.endswith("/")])
        yield Path(tmp)


def _settings_args():
    """``--settings`` as this drishti.py run was given it: the child lake build reads the same settings files."""
    javacmd = sys.modules.get("javacmd")
    named = javacmd.settings()[0] if javacmd is not None and hasattr(javacmd, "settings") else ""
    return ["--settings", named] if named else []


def _build(a, ctx):
    """The one loader, as every load runs it: one ``lake build`` for each data file, with the pack's layout."""
    CliError = ctx["CliError"]
    kinds = [a.only] if a.only else list(KINDS)
    with _home() as home:
        files = {k: sorted((home / "data" / "testdata" / DOMAIN / k).glob("*.jsonl*")) for k in kinds}
        if not any(files.values()):
            raise CliError(f"no data files of {', '.join(kinds)} under {home / 'data' / 'testdata' / DOMAIN}", 1)
        drishti = Path(ctx["root"]) / "tools" / "drishti.py"
        for k in kinds:
            for f in files[k]:
                date = re.search(r"(\d{4}-\d{2}-\d{2})", f.name).group(1)
                line = [sys.executable, str(drishti), *_settings_args(), "lake", "build", "--from", str(f), "--lake", a.lake,
                        "--pack", str(home / "packs" / DOMAIN), "--domain", DOMAIN, "--kind", k, "--key", KINDS[k],
                        "--as-of", date, "--mode", "overwrite-dates", "-q"]
                print(" ".join(line) if a.dry_run else f"{k} {date}", flush=True)
                if not a.dry_run:
                    rc = subprocess.run(line).returncode
                    if rc != 0:
                        raise CliError(f"lake build of {k} {date} failed with exit code {rc} (lake build: 1 a failure, 2 rows rejected, 3 the table locked)", rc)
    return 0


def _package():
    py = str(MODULE / "python")
    if py not in sys.path:
        sys.path.insert(0, py)
    import energy_analytics.cli as cli
    return cli


def register(groups, srv, ctx):
    def cmd(a, extra):
        c = a.energy_analytics_cmd
        if c == "build":
            return _build(a, ctx)
        cli = _package()
        if c == "kinds":
            return cli.kinds()
        if c == "explain":
            return cli.explain(a.kind)
        if c == "check":
            return cli.check()
        return 2

    p = groups.add_parser("energy_analytics_py", help="Energy analytics: check the libraries the engines need from this node's Python, explain an output, load the test data into a lake",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="energy_analytics_cmd", required=True)
    sub.add_parser("kinds", help="the outputs, their command words, keys and inputs")
    e = sub.add_parser("explain", help="the method, key and inputs of one output")
    e.add_argument("kind")
    sub.add_parser("check", help="the host libraries the engines need from this Python; prints the install command, never installs")
    b = sub.add_parser("build", help="load the module's JSONL test data into Delta tables of a lake (drishti.py lake build)")
    b.add_argument("--lake", required=True, help="the named lake ([lake.<name>] of your .ini) or a lake folder")
    b.add_argument("--only", choices=list(KINDS))
    b.add_argument("--dry-run", action="store_true")
    p.set_defaults(func=cmd, cmd=None)
