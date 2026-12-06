# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``energy-analytics-py`` command group (module.yaml ``cli:``). The module's logic is the Python package in ``python/energy_analytics``; this group runs
its worker for you, in the interpreter of the install.

    drishti.py energy-analytics-py kinds
    drishti.py energy-analytics-py explain <kind>
    drishti.py energy-analytics-py check
    drishti.py energy-analytics-py run --lake <lake root> --as-of YYYY-MM-DD [--out <folder>] [--no-load] [--only <kind>]

``check`` prints what is missing and the command to install it; nothing here installs anything. The lake is always an absolute folder.
"""
import argparse
import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent


def _package():
    py = str(MODULE / "python")
    if py not in sys.path:
        sys.path.insert(0, py)
    import energy_analytics.cli as cli
    return cli


def register(groups, srv, ctx):
    def cmd(a, extra):
        cli = _package()
        c = a.energy_analytics_cmd
        if c == "kinds":
            return cli.kinds()
        if c == "explain":
            return cli.explain(a.kind)
        if c == "check":
            return cli.check()
        argv = ["run", "--lake", a.lake, "--as-of", a.as_of, "--price-type", a.price_type, "--threshold", str(a.threshold)]
        for opt, val in (("--out", a.out),):
            if val:
                argv += [opt, val]
        if a.no_load:
            argv.append("--no-load")
        for k in a.only or []:
            argv += ["--only", k]
        return cli.main(argv)

    p = groups.add_parser("energy-analytics-py", help="Energy analytics: run the Python worker over the energy-markets tables, check its libraries, explain an output",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="energy_analytics_cmd", required=True)
    sub.add_parser("kinds", help="the outputs, their command words, keys and inputs")
    e = sub.add_parser("explain", help="the method, key and inputs of one output")
    e.add_argument("kind")
    sub.add_parser("check", help="the libraries and the loader the worker needs; prints the install command, never installs")
    r = sub.add_parser("run", help="compute the outputs of one business date and load them into the module's own Delta tables")
    r.add_argument("--lake", required=True, help="the lake root folder (absolute): reads <lake>/energy/*, writes <lake>/energy-analytics-py/*")
    r.add_argument("--as-of", required=True, help="the business date, YYYY-MM-DD")
    r.add_argument("--out", help="the folder for the JSONL results (default <lake>/energy-analytics-py-results)")
    r.add_argument("--no-load", action="store_true", help="write the JSONL only")
    r.add_argument("--only", action="append", help="one output (repeatable)")
    r.add_argument("--price-type", default="DAY_AHEAD")
    r.add_argument("--threshold", type=float, default=100.0, help="price-profile: hours above this price")
    p.set_defaults(func=cmd, cmd=None)
