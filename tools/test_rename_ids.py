#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Self-test of rename_ids.py on a tiny fixture tree in a temp dir (no repository, no framework needed). Run: python3 tools/test_rename_ids.py"""
import contextlib
import io
import os
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rename_ids as R  # noqa: E402

MAP = """format: 1
renames:
  energy-markets: energy_markets
  energy-analytics-py: energy_analytics_py
  energy-analytics: energy_analytics_py
derived:
  energy-markets-store: energy_markets_store
unchanged:
  geography
"""
FILES = {
    "modules/energy-markets/module.yaml": "id: energy-markets\ndomain: energy-markets\nlanding: \"home:energy-markets\"\nrequires:\n  geography: \">=0.1\"\ntitle: \"Prices from energy-markets today\"\n",
    "modules/energy-markets/pom.xml": "<artifactId>energy-markets</artifactId>\n",
    "modules/energy-markets/homes/energy-markets.home.yaml": "home: energy-markets\n",
    "modules/energy-markets/lakes/lake.yaml": "connector: energy-markets-store\nother: energy-markets-xyz\nver: energy-markets-1.0.0.dmod\n",
    "modules/energy-markets/README.md": "module: energy-markets\n# energy-markets\nUse `energy-markets` or /m/energy-markets/ here.\nThe energy-markets prose line.\nCamel Energy-Markets and my-energy-markets.\n",
    "modules/energy-analytics-py/module.yaml": "id: energy-analytics-py\nrequires:\n  energy-markets: \">=0.1\"\nalso: energy-analytics\n",
    "modules/energy-analytics-py/python/module-python.yaml": "python: 1\n",
    "data/blob.bin": "energy-markets\0binary",
    "catalogue.yaml": "- {id: energy-markets, requires: []}\n- {id: geography}\n",
}


def build(root: Path):
    (root / "ids.yaml").write_text(MAP)
    for rel, text in FILES.items():
        p = root / "repo" / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode())


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = R.main(list(args))
    return rc, out.getvalue(), err.getvalue()


def sdk(root: Path, pattern: str) -> Path:
    d = root / "sdk" / "x"
    d.mkdir(parents=True)
    (d / "DmodManifest.java").write_text(f'if (!id.matches("{pattern}")) {{ }}\n')
    return root / "sdk"


class RenameIds(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        build(self.root)
        self.repo = self.root / "repo"
        self.base = ["--root", str(self.repo), "--map", str(self.root / "ids.yaml")]

    def tearDown(self):
        self.tmp.cleanup()

    def snapshot(self):
        return {str(p.relative_to(self.repo)): p.read_bytes() for p in sorted(self.repo.rglob("*")) if p.is_file()}

    def test_plan_changes_nothing_and_reports(self):
        before = self.snapshot()
        rc, out, _ = run(*self.base)
        self.assertEqual(rc, 0)
        self.assertEqual(before, self.snapshot())
        self.assertIn("PLAN", out)
        self.assertIn("modules/energy-markets/module.yaml:", out)
        self.assertIn("modules/energy-markets -> modules/energy_markets", out)
        self.assertIn("energy-markets.home.yaml -> modules/energy-markets/homes/energy_markets.home.yaml", out)
        self.assertNotIn("blob.bin:", out)                       # binary skipped
        self.assertIn("[embedded] energy-markets-xyz", out)      # reported, not renamed
        self.assertIn("[embedded] my-energy-markets", out)
        self.assertIn("[case] Energy-Markets", out)
        self.assertIn("[prose] energy-markets", out)

    def test_apply_refused_without_flag_or_with_old_pattern(self):
        rc, _, err = run(*self.base, "--apply")
        self.assertEqual(rc, 2)
        self.assertIn("--i-know", err)
        old = sdk(self.root, "[a-z][a-z0-9-]{0,63}")
        rc, _, err = run(*self.base, "--apply", "--i-know-the-framework-accepts-underscores", "--sdk-root", str(old))
        self.assertEqual(rc, 2)
        self.assertIn("does not accept", err)
        self.assertTrue((self.repo / "modules/energy-markets").is_dir())

    def test_apply_needs_a_framework_checkout(self):
        with mock.patch.dict(os.environ):
            os.environ.pop("DRISHTI_SDK_ROOT", None)
            rc, _, err = run(*self.base, "--apply", "--i-know-the-framework-accepts-underscores")
        self.assertEqual(rc, 2)
        self.assertIn("--sdk-root", err)
        self.assertTrue((self.repo / "modules/energy-markets").is_dir())

    def apply(self, *extra):
        ok = sdk(self.root, "[a-z][a-z0-9_]{0,63}") if not (self.root / "sdk").exists() else self.root / "sdk"
        return run(*self.base, "--apply", "--i-know-the-framework-accepts-underscores", "--sdk-root", str(ok), *extra)

    def test_apply_precise_and_idempotent(self):
        rc, _, err = self.apply()
        self.assertEqual(rc, 0, err)
        r = self.repo
        self.assertTrue((r / "modules/energy_markets/module.yaml").is_file())
        self.assertTrue((r / "modules/energy_markets/homes/energy_markets.home.yaml").is_file())
        self.assertTrue((r / "modules/energy_analytics_py").is_dir())
        self.assertFalse((r / "modules/energy-markets").exists())
        mod = (r / "modules/energy_markets/module.yaml").read_text()
        self.assertIn("id: energy_markets", mod)
        self.assertIn('landing: "home:energy_markets"', mod)
        self.assertIn("Prices from energy-markets today", mod)   # free-text value left alone without --include-prose
        lake = (r / "modules/energy_markets/lakes/lake.yaml").read_text()
        self.assertIn("connector: energy_markets_store", lake)   # derived
        self.assertIn("other: energy-markets-xyz", lake)          # not a partial replacement
        self.assertIn("ver: energy_markets-1.0.0.dmod", lake)     # version suffix is allowed
        md = (r / "modules/energy_markets/README.md").read_text()
        self.assertIn("module: energy_markets\n# energy_markets\n", md)
        self.assertIn("`energy_markets` or /m/energy_markets/", md)
        self.assertIn("The energy-markets prose line.", md)
        self.assertIn("Energy-Markets and my-energy-markets", md)
        ana = (r / "modules/energy_analytics_py/module.yaml").read_text()
        self.assertIn("id: energy_analytics_py", ana)
        self.assertIn("  energy_markets:", ana)
        self.assertIn("also: energy_analytics_py", ana)
        self.assertNotIn("energy_analytics_py_py", ana)
        self.assertEqual((r / "data/blob.bin").read_bytes(), b"energy-markets\0binary")
        cat = (r / "catalogue.yaml").read_text()
        self.assertIn("{id: energy_markets,", cat)
        self.assertIn("{id: geography}", cat)
        # idempotent: a second plan finds nothing to change; a second apply changes nothing
        after = self.snapshot()
        rc, out, _ = run(*self.base)
        self.assertIn("text-changes=0 path-renames=0", out)
        self.apply()
        self.assertEqual(after, self.snapshot())

    def test_include_prose(self):
        self.apply("--include-prose")
        self.assertIn("The energy_markets prose line.", (self.repo / "modules/energy_markets/README.md").read_text())
        self.assertIn("my-energy-markets", (self.repo / "modules/energy_markets/README.md").read_text())

    def test_python_module_must_end_in_py(self):
        (self.repo / "modules/energy-markets/python").mkdir()
        (self.repo / "modules/energy-markets/python/module-python.yaml").write_text("python: 1\n")
        _, out, _ = run(*self.base)
        self.assertIn("[python-suffix] energy-markets", out)

    def test_map_rules(self):
        bad = self.root / "bad.yaml"
        bad.write_text("renames:\n  a-b: 123\n")
        with self.assertRaises(SystemExit):
            R.load_map(bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
