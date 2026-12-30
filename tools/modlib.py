# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The shared names and pom templates of the module folder standard (docs/MODULE_STANDARD.md).

One home for what the generators (modgen, calcjava) write and the layout guard (test_module_layout) compares: the code name of an id, the
camel-case class prefix, and the three pom files (the root parent, the module pom, the Java project pom).
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODULES = REPO / "modules"
XML_HEADER = """<?xml version="1.0" encoding="UTF-8"?>
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
"""
PROJECT = ('<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">')


def code(mid: str) -> str:
    """The id as a code name (Java package, Python package base, CLI file): a hyphen is an underscore."""
    return mid.replace("-", "_")


def camel(mid: str) -> str:
    return "".join(p.capitalize() for p in re.split(r"[-_]", mid))


def sdk_pin() -> str:
    return (REPO / "sdk.pin").read_text(encoding="utf-8").strip()


def module_ids() -> list[str]:
    return sorted(p.name for p in MODULES.iterdir() if p.is_dir() and (p / "module.yaml").is_file())


def pom_free(base: Path) -> bool:
    """A module whose engines are Python classes named in module.yaml (``engines.python``) and that has no java/ part needs no Maven build: the
    server packs, checks and installs it from its folder, so it has no pom and is not in the root pom."""
    if (base / "java").is_dir() or not (base / "module.yaml").is_file():
        return False
    import yaml
    m = yaml.safe_load((base / "module.yaml").read_text(encoding="utf-8")) or {}
    return isinstance(m.get("engines"), dict) and "python" in m["engines"]


def pom_ids() -> list[str]:
    """The modules the root pom builds: every module but the pom-free ones."""
    return [i for i in module_ids() if not pom_free(MODULES / i)]


def _indexed(kind: str, settings: dict) -> bool | None:
    """The server's search rule (SearchScope.indexed) over one connector's declared settings: ``layout.<kind>.search`` decides when there,
    a ``type-ahead`` indexes, a layout that names another kind leaves this one out; None when the layout decides nothing."""
    layout = {k: v or {} for k, v in ((settings or {}).get("layout") or {}).items()}
    mine = layout.get(kind, {})
    if mine.get("search") is not None:
        return str(mine["search"]).strip().lower() == "true"
    if mine.get("type-ahead"):
        return True
    return False if any("search" in v or v.get("type-ahead") for v in layout.values()) else None


def proofs(pack: dict) -> list[dict]:
    """The acceptance proof of each kind of a pack (``acceptance.proofs`` of module.yaml, asked by ``drishti.py doctor --acceptance``):
    ``computed`` when no connector carries the kind, a ``search <WORD>`` when its store indexes it, else its DATA count."""
    words: dict[str, str] = {}
    for word, d in (pack.get("mnemonics") or {}).items():
        words.setdefault(d["kind"], word)
    out = []
    for kind in pack.get("kinds") or []:
        carriers = [c for c in (pack.get("connectors") or {}).values() if kind in (c.get("kinds") or [])]
        if not carriers:
            out.append({"kind": kind, "computed": "computed when asked: no connector of the pack carries it"})
        elif kind in words and any(_indexed(kind, c.get("settings")) is not False for c in carriers):
            out.append({"kind": kind, "query": f"search {words[kind]}"})
        else:
            out.append({"kind": kind, "data": True})
    return out


def proofs_block(pack: dict) -> str:
    """The ``acceptance:`` section the generators end a module.yaml with."""
    import json
    rows = []
    for p in proofs(pack):
        rest = "data: true" if "data" in p else (f"query: {p['query']}" if "query" in p else f"computed: {json.dumps(p['computed'])}")
        rows.append(f"    - {{kind: {p['kind']}, {rest}}}\n")
    return "acceptance:                                          # one proof per kind it provides (drishti.py doctor --acceptance)\n  proofs:\n" + "".join(rows)


def root_pom(pin: str, ids: list[str]) -> str:
    mods = "\n".join(f"    <module>modules/{i}</module>" for i in ids)
    return XML_HEADER + f"""<!-- The parent and aggregator of every module of this repository (docs/MODULE_STANDARD.md, section 7). Its parent is the framework's
     drishti-module-parent at the version in sdk.pin (resolved from the SDK's Maven repository: mvn -s <home>/sdk/settings.xml ...). A module's pom
     holds only its id and version. Build one module with: mvn -f modules/<id>/pom.xml verify -Ddrishti.home=<home>. Written by tools/modlib.py. -->
{PROJECT}
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.ash.drishtiplatform.framework</groupId>
    <artifactId>drishti-module-parent</artifactId>
    <version>{pin}</version>
    <relativePath/>
  </parent>
  <groupId>com.ash.drishtiplatform.modules</groupId>
  <artifactId>drishti-modules-parent</artifactId>
  <version>1</version>
  <packaging>pom</packaging>
  <name>drishti-modules-parent</name>
  <properties>
    <maven.compiler.release>25</maven.compiler.release>
    <java.version>25</java.version>
  </properties>
  <modules>
{mods}
  </modules>
  <build>
    <pluginManagement>
      <plugins>
        <plugin><artifactId>maven-compiler-plugin</artifactId><version>3.16.0</version></plugin>
      </plugins>
    </pluginManagement>
    <plugins>
      <plugin>
        <artifactId>maven-enforcer-plugin</artifactId>
        <version>3.7.0</version>
        <executions>
          <execution>
            <id>enforce-java</id>
            <phase>validate</phase>
            <goals><goal>enforce</goal></goals>
            <configuration>
              <rules>
                <requireJavaVersion>
                  <version>[25,26)</version>
                  <message>Drishti needs Java 25. Maven is running on Java ${{java.specification.version}} from ${{java.home}}: set JAVA_HOME to a JDK 25.</message>
                </requireJavaVersion>
              </rules>
            </configuration>
          </execution>
        </executions>
      </plugin>
    </plugins>
  </build>
</project>
"""


def module_pom(mid: str, ver: str, java: bool, engines: bool = False) -> str:
    """A module with a java/ part or an engine project (engines/<id>/, an engine JAR) is an aggregator of that project, which packs the module with its jar."""
    child = java or engines
    art = f"{mid}-module" if child else mid
    mods = f"\n  <modules>\n    <module>{'java' if java else 'engines'}/{mid}</module>\n  </modules>" if child else ""
    # a module with no java/ part packs the module folder itself and the packer gets no jar option: the pom says so (the framework's default execution passes --jar)
    content = """
  <properties><drishti.dmod.source>${project.basedir}</drishti.dmod.source></properties>
  <build><plugins><plugin>
    <groupId>org.codehaus.mojo</groupId><artifactId>exec-maven-plugin</artifactId>
    <executions><execution><id>drishti-assemble</id><configuration><arguments>
      <argument>-jar</argument><argument>${drishti.server.jar}</argument><argument>module</argument><argument>pack</argument>
      <argument>${drishti.dmod.source}</argument><argument>--out</argument><argument>${project.build.directory}/dmod</argument>
    </arguments></configuration></execution></executions>
  </plugin></plugins></build>""" if not child else ""
    return XML_HEADER + f"""{PROJECT}
  <modelVersion>4.0.0</modelVersion>
  <parent><groupId>com.ash.drishtiplatform.modules</groupId><artifactId>drishti-modules-parent</artifactId><version>1</version><relativePath>../../pom.xml</relativePath></parent>
  <artifactId>{art}</artifactId><version>{ver}</version><packaging>pom</packaging>{mods}{content}
</project>
"""


def java_pom(mid: str, ver: str) -> str:
    return XML_HEADER + f"""{PROJECT}
  <modelVersion>4.0.0</modelVersion>
  <parent><groupId>com.ash.drishtiplatform.modules</groupId><artifactId>drishti-modules-parent</artifactId><version>1</version><relativePath>../../../../pom.xml</relativePath></parent>
  <artifactId>{mid}</artifactId><version>{ver}</version><packaging>jar</packaging>
  <build><plugins><plugin><groupId>org.codehaus.mojo</groupId><artifactId>exec-maven-plugin</artifactId></plugin></plugins></build>
</project>
"""


def write_poms(mid: str, ver: str, base: Path | None = None) -> None:
    """Writes the module's poms; the root pom too, when the module is one of this repository's modules/ (not for an example elsewhere)."""
    base = base or MODULES / mid
    if pom_free(base):
        (base / "pom.xml").unlink(missing_ok=True)
        if base.parent == MODULES:
            (REPO / "pom.xml").write_text(root_pom(sdk_pin(), pom_ids()), encoding="utf-8")
        return
    java = (base / "java").is_dir()
    engines = (base / "engines" / mid / "pom.xml").is_file()          # its own pom (the engine JAR's build, hand-kept), never rewritten here
    (base / "pom.xml").write_text(module_pom(mid, ver, java, engines), encoding="utf-8")
    if java:
        (base / "java" / mid / "pom.xml").write_text(java_pom(mid, ver), encoding="utf-8")
    if base.parent == MODULES:
        (REPO / "pom.xml").write_text(root_pom(sdk_pin(), pom_ids()), encoding="utf-8")
