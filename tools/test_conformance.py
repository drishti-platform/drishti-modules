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
import sys
import tempfile
import unittest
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

    def test_the_package_goes_where_the_module_s_own_project_packs(self):
        """The required packages are offered beside the checked one: in the engine project's target/dmod for a module with its own engines."""
        for project in ("java/m", "engines/m", "."):
            module = self.home() / "m"
            (module / project).mkdir(parents=True)
            (module / "engines" / "other").mkdir(parents=True)
            (module / project / "pom.xml").write_text("")
            self.assertEqual((module / project).resolve(), C.packing_project(module).resolve())


if __name__ == "__main__":
    unittest.main()
