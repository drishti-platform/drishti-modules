# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>. All rights reserved. PROPRIETARY AND CONFIDENTIAL.
"""The shipped large-exposures table has the columns the content generator declares, so a regeneration drops none of them."""
import ast
from pathlib import Path

import yaml

MODULE = Path(__file__).resolve().parents[1]


def _declared(name):
    """The column names build_content.py gives the table (read from the source: the script needs the SDK to run)."""
    tree = ast.parse((MODULE / "tools" / "build_content.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            entry = {k.value: v for k, v in zip(node.keys, node.values) if isinstance(k, ast.Constant)}
            if "columns" in entry and "name" in entry and ast.literal_eval(entry["name"]) == name:
                return [c[0] for c in ast.literal_eval(entry["columns"])]
    raise AssertionError(f"build_content.py declares no table {name}")


def test_the_table_is_what_the_generator_writes():
    table = yaml.safe_load((MODULE / "tables" / "large_exposures_py" / "large_exposures.table.yaml").read_text(encoding="utf-8"))
    assert list(table["columns"]) == _declared("large_exposures")
