# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The Python modules read their inputs through the worker SDK's columnar reader, so their tests need the SDK on the path: the folder named by
``DRISHTI_ENGINES_HOME``, else a checkout of the platform engines beside this repository. Nothing is installed; without one the tests that
read inputs fail on the import, in words."""
import os
import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent
_HOMES = [Path(os.environ["DRISHTI_ENGINES_HOME"])] if os.environ.get("DRISHTI_ENGINES_HOME") else [
    _ROOT.parent / "drishti-engines", _ROOT.parent / "drishti-platform-engines"]
for _home in _HOMES:
    _src = _home / "python" / "worker" / "src"
    if (_src / "drishti_engine_python" / "columns.py").is_file():
        sys.path.append(str(_src))
        break
