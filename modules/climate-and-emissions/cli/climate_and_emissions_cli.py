# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.

"""The climate-and-emissions module's command-line group: drishti.py climate kinds | show.

`kinds` lists the module's kinds and their command-bar words (no server needed). `show WORD [--where CONDITION] [--date YYYY-MM-DD]` reads the kind through the
server's search (GET /api/v1/search), as the signed-in person; nothing is computed here."""
import argparse

WORDS = {
    "CLEC": "emission-country",
    "CLEA": "emission-asset",
    "CLHZ": "hazard-zone",
    "CLCO": "corporate-emission",
    "CLFE": "financed-emission",
}


def register(groups, srv, ctx: dict):
    """Adds the `climate` group; the CLI loads this file from the installed module."""
    Api, CliError, say_json = ctx["Api"], ctx["CliError"], ctx["say_json"]

    def kinds(a, extra) -> int:
        for word, kind in WORDS.items():
            print(f"{word:6} {kind}")
        return 0

    def show(a, extra) -> int:
        word = a.word.upper()
        if word not in WORDS:
            raise CliError(f"unknown word {a.word}; the module's words are {', '.join(WORDS)}", 2)
        q = word + (f" where {a.where}" if a.where else "")
        params = {"q": q}
        if a.date:
            params["date"] = a.date
        import urllib.parse
        out = Api.from_args(a).json("GET", "/api/v1/search?" + urllib.parse.urlencode(params))
        say_json(out)
        return 0

    g = groups.add_parser("climate", help="Climate and emissions: the module's kinds and a read of any of them",
                          description="Climate and emissions: the module's kinds and a read of any of them (as supplied; nothing is computed)")
    sub = g.add_subparsers(dest="cmd", metavar="COMMAND", required=True)
    p = sub.add_parser("kinds", help="climate kinds: the module's kinds and their command-bar words (no server needed)")
    p.set_defaults(func=kinds)
    p = sub.add_parser("show", parents=[srv], help="climate show WORD: the rows of one kind through the server's search",
                       formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("word", help="a command-bar word of this module")
    p.add_argument("--where", metavar="CONDITION", help="a search condition, for example COUNTRY_ISO2 = 'CA'")
    p.add_argument("--date", metavar="YYYY-MM-DD", help="the business date (as-of)")
    p.set_defaults(func=show)
    return sub
