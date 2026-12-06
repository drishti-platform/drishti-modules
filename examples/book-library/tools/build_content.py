# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The book-library example's specification and its content generator (tools/modgen_fin.py of this repository). Run
``python examples/book-library/tools/build_content.py [--regen]`` after changing it: it writes the documents, the sample data (when absent) and every generated file.
The last step corrects the install text of the generated documents to today's way (copy the .dmod, restart) and makes the manifest a third-party one."""
from __future__ import annotations

import sys
from pathlib import Path

MODULE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MODULE.parent.parent / "tools"))
sys.path.insert(0, str(MODULE / "tools"))
import gen_book_library_sample as gen  # noqa: E402
import modgen_fin as mf  # noqa: E402
from modgen_fin import K  # noqa: E402

BRANCH = ["NORTH", "SOUTH", "EAST"]
K_ = {
    "book": K("LIBBK", "Book", "A title the library holds, with its author, genre and number of copies.", "BOOK_ID", "BK", """
BOOK_ID id R Book id: BK- and a number
TITLE text R Title of the book
AUTHOR text R Author (fictitious in the sample)
ISBN code O ISBN-13 when the book has one
GENRE code R FICTION, SCIENCE, HISTORY, CHILDREN or REFERENCE
PUBLISHED_YEAR integer R Year of first publication
COPIES integer R Copies the library holds
""", dated="dated snapshot", freq="daily", enums={"GENRE": ["FICTION", "SCIENCE", "HISTORY", "CHILDREN", "REFERENCE"]}, ranges={"COPIES": (0, None)},
                  name="TITLE", see=["loan"], bi=["GENRE", "AUTHOR", "PUBLISHED_YEAR", "COPIES"], retention=40),
    "loan": K("LIBLN", "Loan", "One loan of a book to a borrower, with its due date and, once returned, its return date and late fee.", "LOAN_ID", "LN", """
LOAN_ID id R Loan id: LN- and a number
BOOK_ID id R The book lent
BORROWER_NAME text R:redact Borrower (fictitious in the sample; masked for readers without the raw permission)
BRANCH code R NORTH, SOUTH or EAST
LOANED_ON date R Day the book left the library
DUE_ON date R Day it is due back
RETURNED_ON date O Day it came back; absent while the loan is open
LATE_FEE amount(USD) O Fee charged for a late return, as supplied
""", links={"BOOK_ID": "book"}, enums={"BRANCH": BRANCH}, ranges={"LATE_FEE": (0, None)}, name="BRANCH",
                  rules=[{"type": "order", "a": "LOANED_ON", "b": "DUE_ON", "text": "a loan is due on or after the day it started"}],
                  see=["book"], bi=["BRANCH", "LOANED_ON", "RETURNED_ON", "LATE_FEE"]),
}

S = {
    "id": "book-library", "domain": "library", "code": "LIB", "title": "Book library", "menu": "library", "icon": "book", "home": "library",
    "about": "Books and loans of a small lending library: what is on the shelf, what is out, what is late",
    "intro": "Books and loans of a lending library, as the library's own system supplies them. A teaching module: it shows how a Drishti module is made, packed, checked and deployed. "
             "**Drishti adds up and compares; it does not decide anything.** A late fee is as supplied, never calculated here.",
    "what": "Two data kinds with a lens, a Home and a BI model: the book list (a dated snapshot) and the loans (one row per loan per business date). "
            "A site binds its library system's export to these kinds. The loan's borrower name is personal and masked by default.",
    "lens_title": "Drishti Library", "lens_about": "Books and loans as the library system supplies them. Nothing is decided here; borrower names are masked",
    "home_about": "Loans by branch, books on loan, late returns: freshness by table and what needs you",
    "placeholder": "LIBBK <book id>, LIBLN <loan id>  then <GO>",
    "optional": {}, "optional_kinds": {},
    "customer_source": "The library's lending system (exports as JSONL)",
    "sources_text": "No public source. A site loads its lending system's books and loans, one JSONL file per table and business date. The module's generator makes the synthetic sample only.",
    "joins": "None. `loan.BOOK_ID` joins to `book` inside the module.",
    "as_supplied": "LATE_FEE is the library system's own figure; the module never calculates it. A figure that is not supplied is shown as missing.",
    "load_note": "BORROWER_NAME is fictitious in the sample and masked for every reader without the `raw` permission.",
    "safety": ["**Fees are as supplied.** The module shows and adds up; it does not charge, waive or decide.",
               "**Borrower names are masked by default** (`mask: redact` in the loan contract) and row rules at the site decide who sees them.",
               "**Synthetic data only** is committed: invented titles and names."],
    "roles": [("library-staff", ["book", "loan"], {}), ("library-manager", ["book", "loan"], {})],
    "use_text": "**Reading a loan.** `LIBLN <loan id>` shows the book, the branch, the day it left, the due day, the return day if any and the late fee as supplied. "
                "The borrower's name is `•••` until your role has `raw`. **Reading a book** (`LIBBK`) shows its author, genre and copies.",
    "troubleshooting": "\"library.loan not found for date ...\": the lake is not bound or has no rows on or before that date: run `book-library verify`, then `build`, and check the module's data binding in Admin. "
                       "A masked field shows `•••`: that is the default for a reader without the `raw` permission.",
    "tutorial_goal": "follow a loan to its book.",
    "scenarios": [
        ("Open a loan", "**UI:** `LIBLN` with a loan id from the search opens the loan: book, branch, dates, late fee as supplied. The borrower's name is `•••` until your role has `raw`.",
         "python tools/drishti.py book-library tally loan --by BRANCH\npython tools/drishti.py book-library lookup loan <loan id> --json"),
        ("From the loan to the book", "From a loan, follow `BOOK_ID` to the book (`LIBBK <book id>`): title, author, genre and copies.",
         "python tools/drishti.py book-library lookup book <book id> --json"),
    ],
    "next_text": "Bind your own lending system's export to the two kinds and load a day of real data in place of the sample.",
    "tally": ("loan", "BRANCH", "LATE_FEE"),
    "rachana_text": "no function of its own; a loan joins to its book: `join loan to library.book on BOOK_ID`.",
    "genui": [("library_loan_view", "a loan with its book and late fee as supplied", ["loan", "book"])],
    "calc": [("library_days_late", "library_days_late(due_date, returned_date)", "unused: the example ships no calc function", "library_days_late(DUE_ON, RETURNED_ON)")],
    "presets": [{"id": "loans-by-branch", "title": "Loans by branch", "word": "LIBBRN", "source": "bi.library_loan", "detail": "Loans and late fees by branch",
                 "rows": ["BRANCH"], "values": ["Loans"]},
                {"id": "books-by-genre", "title": "Books by genre", "word": "LIBGEN", "source": "bi.library_book", "detail": "Titles and copies by genre",
                 "rows": ["GENRE"], "values": ["Titles", "Copies"]}],
    "models": [
        {"name": "lending", "title": "Lending", "description": "Loans by branch with the late fees as supplied.",
         "tables": [("loans", "library_loan", "fact")],
         "measures": [("Loans", "count(loans)", None, "How many loans."), ("Late fees (USD)", "sum(loans.LATE_FEE)", "amount0", "Sum of the fees as supplied.")]},
        {"name": "holdings", "title": "Holdings", "description": "Titles and copies by genre.",
         "tables": [("books", "library_book", "fact")],
         "measures": [("Titles", "count(books)", None, "How many titles."), ("Copies", "sum(books.COPIES)", None, "Copies held.")]}],
    "glossary": [("Loan", "One book lent to one borrower for a period.", [], "LIBLN"),
                 ("Due date", "The day a loaned book is expected back.", ["due"], None),
                 ("Late fee", "A charge for a book returned after its due date, as the library system supplies it.", [], None)],
    "kinds": K_,
}


def fix_install_text() -> None:
    """The generator's documents describe the install of the planned Shell. Today a module is a file in the modules folder and a restart."""
    for rel in ("docs/GUIDE.md", "docs/TUTORIAL.md"):
        p = MODULE / rel
        t = p.read_text(encoding="utf-8")
        t = t.replace('**UI:** Admin, Modules, "Available" tab, pick the catalogue release, select `book-library`, Install (nothing restarts).',
                      "Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it.")
        t = t.replace("**UI:** Admin, Modules, Available, `book-library`, Install; then switch it on in your module list.",
                      "Copy the package into the server's modules folder (`drishti.modules.home`) and restart the server; Admin, Modules then lists it, and the module is on unless a setting says otherwise.")
        t = t.replace("python tools/drishti.py module install --file book-library-0.1.0.dmod\n", "cp target/dmod/book-library-0.1.0.dmod <modules folder>/        # then restart the server\n")
        t = t.replace("Administrators entitle roles (Admin, Modules, book-library, Roles); each entitled user switches the module on. The Drishti Library lens and Home then appear.",
                      "The module is on when its package is in the modules folder and `drishti.modules.book-library.enabled` is not false. The Drishti Library lens and Home then appear.")
        p.write_text(t, encoding="utf-8")
    p = MODULE / "module.yaml"
    t = p.read_text(encoding="utf-8")
    t = t.replace("origin: first-party", "origin: third-party").replace("  id: drishti\n  name: Ashutosh Sinha", "  id: example\n  name: Example Publisher")
    p.write_text(t, encoding="utf-8")
    p = MODULE / "README.md"
    t = p.read_text(encoding="utf-8")
    t = t.replace("Installed by administrators from a catalogue release; activated per user.", "Installed by copying `book-library-0.1.0.dmod` into the server's modules folder and restarting.")
    p.write_text(t, encoding="utf-8")


def drop_calc_and_genui() -> None:
    """The module layout (the kernel's module-layout.yaml) has no calc/ or genui/ folder: a module has no calc functions of its own here (functions
    belong to java/ or python/) and its GenUI tool suggestions are the file docs/genui-tools.yaml."""
    import re
    import shutil
    g = MODULE / "genui" / "tools.yaml"
    if g.exists():
        (MODULE / "docs").mkdir(exist_ok=True)
        shutil.move(str(g), str(MODULE / "docs" / "genui-tools.yaml"))
    for d in ("genui", "calc"):
        shutil.rmtree(MODULE / d, ignore_errors=True)
    m = MODULE / "module.yaml"
    t = m.read_text(encoding="utf-8")
    t = re.sub(r"  functions: \[[^\n]*\n", "", t).replace("genui: genui/tools.yaml", "genui: docs/genui-tools.yaml")
    m.write_text(t, encoding="utf-8")
    r = MODULE / "README.md"
    t = "".join(l for l in r.read_text(encoding="utf-8").splitlines(True) if not l.startswith("| Calc functions"))
    r.write_text(t.replace("`genui/tools.yaml`", "`docs/genui-tools.yaml`"), encoding="utf-8")
    g = MODULE / "docs" / "GUIDE.md"
    t = g.read_text(encoding="utf-8")
    t = re.sub(r"\*\*Calc functions\*\*.*?(?=\*\*Rachana)", "", t, flags=re.S).replace("`genui/tools.yaml`", "`docs/genui-tools.yaml`")
    g.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    # The generator takes the calc functions of a module from its Java FunctionProvider and refuses a module with none. This example is a content
    # module with no function, so it hands the generator one placeholder row, and drop_calc_and_genui() removes every trace of it again.
    mf.calcjava.calc_tuples = lambda _id: S["calc"]
    mf.calcjava.scaffold = lambda _id: None          # no java/ part for this module
    mf.calcjava.docs = lambda *a, **k: None
    mf.run(S, MODULE, gen)
    fix_install_text()
    drop_calc_and_genui()
