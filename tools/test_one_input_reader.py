# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""One reader of a Python engine's inputs: the SDK's ``inputs.columns`` and ``inputs.vectors``. No module carries its own."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OWN_READER = re.compile(r"to_pylist\(|\bpa\.ipc\b|\bdef read_rows\b")


def test_no_python_module_reads_its_inputs_itself():
    found = [f"{p.relative_to(ROOT)}:{n}: {line.strip()}" for p in sorted(ROOT.glob("modules/*_py/python/**/*.py"))
             for n, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1) if OWN_READER.search(line)]
    assert not found, "read inputs through inputs.columns(..) or inputs.vectors(..) of the SDK:\n" + "\n".join(found)
