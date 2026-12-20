# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha. All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The generator compares a module's words with the framework's when DRISHTI_SDK_ROOT names a checkout, and no tool holds a path of one machine."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import modgen_fin  # noqa: E402

SPEC = {"id": "zz_probe", "domain": "zz", "kinds": {"zz-probe": {"mnemonic": "ZZWORD", "id_pattern": ["ZZP-"]}}, "presets": []}


def words(monkeypatch, tmp_path, root):
    monkeypatch.setattr(modgen_fin, "REPO", tmp_path)
    (tmp_path / "modules").mkdir(exist_ok=True)
    if root is None:
        monkeypatch.delenv("DRISHTI_SDK_ROOT", raising=False)
    else:
        monkeypatch.setenv("DRISHTI_SDK_ROOT", str(root))
    return modgen_fin.check_words(SPEC, tmp_path / "modules" / "zz_probe")


def test_the_frameworks_words_come_from_the_setting(monkeypatch, tmp_path, capsys):
    sdk = tmp_path / "sdk"
    (sdk / "packs" / "p").mkdir(parents=True)
    (sdk / "packs" / "p" / "x.contract.yaml").write_text("mnemonic: ZZWORD\n", encoding="utf-8")
    assert any("ZZWORD" in b for b in words(monkeypatch, tmp_path, sdk))
    assert words(monkeypatch, tmp_path, None) == []
    assert "DRISHTI_SDK_ROOT is not set" in capsys.readouterr().err
    assert any("not a folder" in b for b in words(monkeypatch, tmp_path, tmp_path / "absent"))


def test_no_tool_holds_a_path_of_one_machine():
    bad = [f.name for f in sorted(HERE.glob("*.py")) if f != Path(__file__).resolve() and re.search(r"IdeaProjects|drishti-lanes", f.read_text(encoding="utf-8"))]
    assert not bad, bad
