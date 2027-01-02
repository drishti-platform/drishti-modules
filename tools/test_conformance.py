#!/usr/bin/env python3
# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""Self-test of conformance.py: the server version it gives a module's own engine project is the one of the home's server jar."""
import argparse
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conformance as C  # noqa: E402


class ServerVersionTest(unittest.TestCase):
    def home(self, *jars: str) -> Path:
        home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (home / "lib").mkdir()
        for j in jars:
            (home / "lib" / j).write_bytes(b"")
        return home

    def test_the_version_is_the_one_in_the_jar_s_name(self):
        self.assertEqual(["-Ddrishti.server.version=2.9.11.i12"], C.server_version(self.home("drishti-server-2.9.11.i12-exec.jar", "drishti-server-exec.jar")))

    def test_no_versioned_jar_or_two_name_none(self):
        self.assertEqual([], C.server_version(self.home("drishti-server-exec.jar")))
        self.assertEqual([], C.server_version(self.home("drishti-server-1.0-exec.jar", "drishti-server-1.1-exec.jar")))

    def test_the_server_jar_is_the_versioned_one_beside_the_plain_alias(self):
        home = self.home("drishti-server-exec.jar", "drishti-server-2.9.11.i14-exec.jar")
        self.assertEqual("drishti-server-2.9.11.i14-exec.jar", C.server_jar(home).name)
        self.assertEqual("drishti-server-exec.jar", C.server_jar(self.home("drishti-server-exec.jar")).name)
        for jars in ((), ("drishti-server-1.0-exec.jar", "drishti-server-1.1-exec.jar")):
            with self.assertRaises(SystemExit):
                C.server_jar(self.home(*jars))

    def test_the_package_goes_where_the_module_s_own_project_packs(self):
        """The required packages are offered beside the checked one: in the engine project's target/dmod for a module with its own engines."""
        for project in ("java/m", "engines/m", "."):
            module = self.home() / "m"
            (module / project).mkdir(parents=True)
            (module / "engines" / "other").mkdir(parents=True)
            (module / project / "pom.xml").write_text("")
            self.assertEqual((module / project).resolve(), C.packing_project(module).resolve())


class DoorsDataTest(unittest.TestCase):
    """Before a module's doors are opened the kit's modules folder holds only it and what it requires, and their test data is loaded."""

    def run_doors(self, needed: list[str]) -> tuple[Path, list[list[str]], bool]:
        root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        home, modules, stage = root / "home", root / "modules", root / "stage"
        (home / "lib").mkdir(parents=True)
        (home / "lib" / "drishti-server-1.0-exec.jar").write_bytes(b"")
        modules.mkdir()
        (modules / "stock.dmod").write_bytes(b"s")
        shutil.copytree(modules, stage / "modules-as-given")
        (modules / "earlier-module.dmod").write_bytes(b"e")
        a = argparse.Namespace(settings=str(root / "dev.ini"), modules_home=str(modules), data_dir=str(root / "data"), console="c", server="s")
        ran: list[list[str]] = []

        def run(command, **_kwargs):
            ran.append([str(x) for x in command])
            if "doors" in command:
                (stage / f"doors-{needed[-1]}.json").write_text("{}")
            return subprocess.CompletedProcess(command, 0, "", "")

        with mock.patch.object(C.subprocess, "run", run):
            passed, why = C.doors(a, home, needed[-1], [], stage, {"JAVA_HOME": "/jdk"}, needed)
        self.assertEqual("", why)
        return modules, ran, passed

    def test_each_module_and_what_it_requires_is_loaded_before_the_start_into_a_folder_without_the_earlier_ones(self):
        modules, ran, passed = self.run_doors(["geography", "climate_and_emissions"])
        self.assertTrue(passed)
        self.assertEqual(["stock.dmod"], sorted(f.name for f in modules.iterdir()))
        words = [" ".join(c) for c in ran]
        start = next(i for i, w in enumerate(words) if w.endswith("start all --background"))
        for m in ("geography", "climate_and_emissions"):
            at = next(i for i, w in enumerate(words) if f" {m} build --lake " in w)
            self.assertLess(at, start, words)

    def test_the_loader_is_given_the_lake_s_folder_and_a_module_without_one_is_not_loaded(self):
        data = Path("/data")
        self.assertEqual(["x", "geography", "build", "--lake", str(data / "delta" / "geography")], C.load_command(["x"], "geography", data))
        self.assertEqual(["x", "it_operations", "build", "--lake", str(data / "delta" / "ops")], C.load_command(["x"], "it_operations", data))
        self.assertEqual(["x", "energy_analytics_py", "build", "--lake", str(data / "delta" / "energy_analytics_py")],
                         C.load_command(["x"], "energy_analytics_py", data))
        self.assertIsNone(C.load_command(["x"], "no_such_module", data))


class GuideLinksTest(unittest.TestCase):
    """A page Help shows of a module links only to files of the module's package (or to /help/<slug>): a link out of the module is red."""

    def module(self, readme: str, content: str = "") -> Path:
        m = Path(self.enterContext(tempfile.TemporaryDirectory())) / "modules" / "m"
        (m / "docs").mkdir(parents=True)
        (m / "guides").mkdir()
        (m / "module.yaml").write_text("docs:\n  readme: docs/README.md\n  help: docs/help.yaml\n", encoding="utf-8")
        (m / "docs" / "help.yaml").write_text("sections:\n- id: m\n  pages:\n  - file: ../guides/G.md\n", encoding="utf-8")
        (m / "docs" / "README.md").write_text(readme, encoding="utf-8")
        (m / "docs" / "a.png").write_bytes(b"")
        if content:
            (m / "content.yaml").write_text(content, encoding="utf-8")
        return m

    def test_links_inside_the_package_and_help_addresses_pass(self):
        m = self.module("[g](../guides/G.md#x) ![p](a.png) [h](/help/var#y) [w](https://example.com) [s](#top)\n")
        (m / "guides" / "G.md").write_text('<img src="../docs/a.png">\n', encoding="utf-8")
        self.assertEqual([], C.guide_links(m))

    def test_a_link_out_of_the_module_or_to_no_file_is_named(self):
        m = self.module("[out](../../../docs/X.md) ![pic](../../../docs/img/a.png) [gone](nothing.md)\n")
        (m / "guides" / "G.md").write_text("", encoding="utf-8")
        bad = C.guide_links(m)
        self.assertEqual(3, len(bad), bad)
        self.assertEqual(2, len([b for b in bad if "leaves the module" in b]))
        self.assertIn("nothing.md names no file of the package", bad[2])

    def test_a_copied_page_is_read_where_the_package_puts_it(self):
        m = self.module("[g](../guides/G.md)\n", "copy:\n- from: ../other/G.md\n  to: guides/G.md\n")
        (m.parent / "other").mkdir()
        (m.parent / "other" / "G.md").write_text("[r](../docs/README.md) [sib](S.md)\n", encoding="utf-8")
        self.assertEqual(["guides/G.md: S.md names no file of the package"], C.guide_links(m))


class DoorsTest(unittest.TestCase):
    def run_doors(self, codes: dict) -> tuple:
        tmp = Path(self.enterContext(tempfile.TemporaryDirectory()))
        (tmp / "lib").mkdir()
        (tmp / "lib" / "drishti-server-1.0-exec.jar").write_bytes(b"")
        (tmp / "m-1.0.dmod").write_bytes(b"")
        a = argparse.Namespace(settings="kit.ini", modules_home=str(tmp / "modules"), console="http://c", server="http://s")
        ran = []

        def fake(command, **kw):
            step = next(s for s in ("install", "stop", "start", "doors") if s in command)
            ran.append(step)
            if step == "doors" and not codes.get("doors"):
                Path(command[-1]).write_text("[]")
            return subprocess.CompletedProcess(command, codes.get(step, 0), "[RED] admin m home x refused\n" if codes.get(step) else "", "")
        with mock.patch.object(C.subprocess, "run", fake):
            return C.doors(a, tmp, "m", [tmp / "m-1.0.dmod"], tmp, {"JAVA_HOME": "/j"}), ran

    def test_installs_restarts_and_opens_and_a_stop_with_nothing_running_is_no_failure(self):
        (ok, why), ran = self.run_doors({"stop": 1})
        self.assertEqual((True, "", ["stop", "install", "start", "doors"]), (ok, why, ran))

    def test_a_red_door_fails_the_module_and_is_named(self):
        (ok, why), _ = self.run_doors({"doors": 1})
        self.assertFalse(ok)
        self.assertIn("[RED] admin m home x refused", why)


if __name__ == "__main__":
    unittest.main()
