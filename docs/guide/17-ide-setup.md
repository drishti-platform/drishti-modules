---
title: IDE set-up
audience: module developers
summary: "IDE set-up: chapter 17 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 17 IDE set-up · [‹ previous](16-browser-kernels.md) · [contents](README.md) · [next ›](18-tutorials.md)

# IDE set-up

A module is ordinary files: Python, YAML, Markdown and, for a Java module, a Maven project. Any editor works. These are the settings that matter in
IntelliJ IDEA, PyCharm and VS Code. The server's own IDE set-up, with every launcher, is in the
[Drishti IDE guide](https://github.com/drishti-platform/drishti/blob/main/docs/guides/IDE_GUIDE.md).

**Before any of them**, have these ready:

| Need | Why |
|---|---|
| JDK 25 | the server, the packager and Java modules |
| Python 3.13 with Drishti's libraries, one interpreter of your own | `tools/drishti.py`, Python engines and tests; Drishti creates no virtual environment and installs nothing |
| `DRISHTI_PYTHON` | the interpreter the engine workers and tests use |
| `DRISHTI_HOME` | the install folder with the built server jar |
| `DRISHTI_ENGINES_HOME` | a checkout of the platform engines, so Python tests can import the worker SDK (a sibling folder is found by itself) |

```bash
python tools/drishti.py doctor
```

## IntelliJ: Java module and run configurations

1. **File → Open** the repository's root `pom.xml`. Set the project SDK to JDK 25.
2. Under **Settings → Build Tools → Maven**, set the user settings file to `<Drishti home>/sdk/settings.xml` and a local repository folder of your own.
3. Add the property `-Ddrishti.home=<Drishti home>` to the Maven runner, so the `package` and `verify` phases can call the packager.
4. Run **verify** on the module in the Maven tool window: it builds, packs and runs checks C1 to C18.

For a module under the server's own `modules/` folder, use the server's launchers: **Drishti: build modules**, then restart the server, then
**Drishti: debug server (demo)** to step through your Java (port 5005).

```xml
<!-- modules/<id>/pom.xml holds only the id and the version; the generators write it -->
<artifactId>book_library</artifactId>
<version>0.1.0</version>
<packaging>pom</packaging>
```

## PyCharm: interpreter set to DRISHTI_PYTHON, tests

1. **File → Open** the repository folder.
2. **Settings → Project → Python Interpreter**: choose the interpreter `DRISHTI_PYTHON` names. When PyCharm offers to create a virtual environment,
   cancel.
3. **Settings → Tools → Python Integrated Tools**: default test runner **pytest**; `pytest.ini` at the root already sets the test paths.
4. Set `DRISHTI_ENGINES_HOME` (and `DRISHTI_HOME` for tests marked `server`) in the run configuration template.
5. Run tests with the gutter icon, or from a terminal:

```bash
python -m pytest modules/<id>
python -m pytest tools
```

The server and the console have ready launchers in the Drishti repository (**Drishti: run server (demo)**, **Drishti: run console**,
**Drishti: check acceptance**); they use whichever interpreter the project names.

<!-- screenshot: PyCharm interpreter settings and a module test run -->

## VS Code

1. **File → Open Folder** on the repository.
2. Command palette → **Python: Select Interpreter** → the interpreter `DRISHTI_PYTHON` names.
3. Enable pytest in the Testing view (the root `pytest.ini` is picked up).
4. For Java modules, install the Java extension pack, set `java.configuration.maven.userSettings` to `<Drishti home>/sdk/settings.xml` and use JDK 25.

```json
{
  "python.testing.pytestEnabled": true,
  "java.configuration.maven.userSettings": "<Drishti home>/sdk/settings.xml"
}
```

Run the CLI checks in the integrated terminal; every operator command is `python tools/drishti.py ...` on every operating system.

---
Guide › 17 IDE set-up · [‹ previous](16-browser-kernels.md) · [contents](README.md) · [next ›](18-tutorials.md)
