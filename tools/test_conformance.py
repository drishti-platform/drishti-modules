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
        self.assertEqual((True, "", ["install", "stop", "start", "doors"]), (ok, why, ran))

    def test_a_red_door_fails_the_module_and_is_named(self):
        (ok, why), _ = self.run_doors({"doors": 1})
        self.assertFalse(ok)
        self.assertIn("[RED] admin m home x refused", why)


if __name__ == "__main__":
    unittest.main()
