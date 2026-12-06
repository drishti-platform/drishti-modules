# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Building a lake from the energy-markets test data: what the end-to-end test and tools/generate_data.py need. The lake is always a folder the
caller names; the energy-markets files are loaded with the Drishti Lake Python loader, the way the module's own results are."""
from __future__ import annotations

import io
import json
import re
from pathlib import Path

IDS = {"energy-hub": "HUB_ID", "power-price": "PRICE_ID", "power-load": "LOAD_ID", "generation-mix": "GEN_ID", "gas-price": "GASP_ID",
       "gas-storage": "GST_ID", "outage": "OUTAGE_ID"}


def build_lake(testdata: str | Path, lake: str | Path, kinds=None) -> int:
    """Loads <testdata>/<kind>/<YYYY-MM-DD>.jsonl.gz of energy-markets into <lake>/energy/<kind>; returns the files loaded."""
    from drishti_lake import load
    n = 0
    for kind, idf in IDS.items():
        if kinds and kind not in kinds:
            continue
        for f in sorted((Path(testdata) / kind).glob("*.jsonl*")):
            day = re.search(r"(\d{4}-\d\d-\d\d)", f.name).group(1)
            buf = io.StringIO()
            rc = load.main(["--set", f"source.files=[{json.dumps(str(f))}]", "--set", f"target.path={json.dumps(str(Path(lake) / 'energy' / kind))}",
                            "--set", f"source.id={idf}", "--as-of", day, "--mode", "replace-date", "--no-run-log", "-q"], out=buf)
            if rc != 0:
                raise RuntimeError(f"loading {f} failed ({rc}): {buf.getvalue().strip()}")
            n += 1
    return n
