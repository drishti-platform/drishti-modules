# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The ``energy_analytics_py`` command group (module.yaml ``cli:``). The module's logic is the Python package in ``python/energy_analytics``; this group runs
reads the module for you; the outputs are computed by its engines in the kernel's Python worker pool (module.yaml ``python:``), on demand
and when the inputs load, never from this command line.

    drishti.py energy_analytics_py kinds
    drishti.py energy_analytics_py explain <kind>
    drishti.py energy_analytics_py check

``check`` prints which of the module's host libraries this node's Python lacks and the command to install them; nothing here installs anything.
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
        return 2

    p = groups.add_parser("energy_analytics_py", help="Energy analytics: check the libraries the engines need from this node's Python, explain an output",
                          description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="energy_analytics_cmd", required=True)
    sub.add_parser("kinds", help="the outputs, their command words, keys and inputs")
    e = sub.add_parser("explain", help="the method, key and inputs of one output")
    e.add_argument("kind")
    sub.add_parser("check", help="the host libraries the engines need from this Python; prints the install command, never installs")
    p.set_defaults(func=cmd, cmd=None)
