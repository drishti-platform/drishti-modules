# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""The `hospital-operations` command group: generate synthetic data, build the lake tables, verify the contracts, open the landing page.

Loaded from the installed module (never from a source path): register(groups, srv, ctx) adds `hospital-operations` to the CLI. The commands call the
module's own tools; they never write outside the app's data folder and read every location from the app's .ini.
"""
import argparse, os, subprocess, sys


def _module_dir(a):
    return a.module_dir or os.environ.get("DRISHTI_MODULE_DIR_HOSPITAL_OPERATIONS", "")


def register(groups, srv, ctx: dict):
    Api, CliError = ctx["Api"], ctx["CliError"]

    def generate(a, extra) -> int:
        md = _module_dir(a)
        if not md:
            raise CliError("give --module-dir (the installed module folder)", 2)
        tool = os.path.join(md, "tools", "generate_hospital_operations.py")
        return subprocess.call([sys.executable, "-I", tool, "--out", a.out, "--days", str(a.days), "--seed", str(a.seed)])

    def build(a, extra) -> int:
        Api.from_args(a).json("POST", "/api/v1/hospital-operations/build", {"lake": a.lake})
        print("built the hospital tables in lake " + a.lake)
        return 0

    def verify(a, extra) -> int:
        r = Api.from_args(a).json("GET", "/api/v1/hospital-operations/verify")
        print(r)
        return 0 if r.get("ok", False) else 1

    def open_(a, extra) -> int:
        print(Api.from_args(a).base + "/m/hospital-operations/hospital-operations")
        return 0

    g = groups.add_parser("hospital-operations", help="Hospital operations: synthetic data, lake build, contract check, landing page")
    sub = g.add_subparsers(dest="cmd", metavar="COMMAND", required=True)
    p = sub.add_parser("generate", parents=[srv], help="write seeded synthetic JSONL test data"); p.set_defaults(func=generate)
    p.add_argument("--out", required=True); p.add_argument("--days", type=int, default=30); p.add_argument("--seed", type=int, default=1); p.add_argument("--module-dir", default="")
    p = sub.add_parser("build", parents=[srv], help="load the JSONL test data into the Delta tables"); p.set_defaults(func=build); p.add_argument("--lake", required=True)
    p = sub.add_parser("verify", parents=[srv], help="check the contracts: presence, types, patterns, links"); p.set_defaults(func=verify)
    p = sub.add_parser("open", parents=[srv], help="print the landing page address"); p.set_defaults(func=open_)
