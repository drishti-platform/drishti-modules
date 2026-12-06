# Project Drishti · Any data. Any domain. One grammar.
#
# Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
# All rights reserved.
#
# PROPRIETARY AND CONFIDENTIAL.
#
# See the LICENSE file in the root of this repository for the full terms.
"""The Java part of a module that adds Rachana functions (build-time only; the output is committed).

A module's calc functions live in ONE place: its Java ``FunctionProvider`` (``java/<id>/src/main/java/.../<Cls>Functions.java``). Nothing
else declares them. This tool

* ``scaffold <id>...``  writes the boilerplate around the provider the way ``retail-sales`` has it: the aggregator ``pom.xml``, the project
  ``java/<id>/pom.xml``, ``<Cls>Module``, ``ModuleConfig``, ``Figures`` (null-safe arithmetic and date helpers) and the test helpers; it
  never touches ``<Cls>Functions.java`` or its tests, which are written by hand; and it adds the ``java:`` section to ``module.yaml``;
* ``docs [--check] [<id>...]``  regenerates the function table of each module's README and GUIDE from the provider (between the
  ``calc-functions`` markers); ``--check`` only compares and exits 1 on a difference.

The provider carries, besides its ``Provided`` entries, two constants that the docs are generated from and the tests run:
``EXAMPLES`` (function -> an expression over the module's columns) and ``WORKED`` (``name(arguments) = result`` lines, evaluated by the
module's test).

    python tools/calcjava.py scaffold aml fraud
    python tools/calcjava.py docs --check
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
MODULES = REPO / "modules"
BEGIN = "<!-- calc-functions:begin (generated from the module's Java FunctionProvider by tools/calcjava.py; do not edit by hand) -->"
END = "<!-- calc-functions:end -->"
JAVA_HEADER = """/*
 * Project Drishti · Any data. Any domain. One grammar.
 *
 * Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
 * All rights reserved.
 *
 * PROPRIETARY AND CONFIDENTIAL.
 *
 * See the LICENSE file in the root of this repository for the full terms.
 */
"""
XML_HEADER = """<!--
  Project Drishti · Any data. Any domain. One grammar.
  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.
  PROPRIETARY AND CONFIDENTIAL.
  See the LICENSE file in the root of this repository for the full terms.
-->
"""


def pkg(mid: str) -> str:
    return mid.replace("-", "_")   # the standard: the id as it is, a hyphen written as an underscore (it does not change again at the id rename)


def cls(mid: str) -> str:
    return "".join(p.capitalize() for p in re.split(r"[-_]", mid))


def java_root(mid: str, test: bool = False) -> Path:
    return MODULES / mid / "java" / mid / "src" / ("test" if test else "main") / "java" / "com" / "ash" / "drishti" / "modules" / pkg(mid)


# ---------------------------------------------------------------- boilerplate templates

FIGURES = '''package com.ash.drishti.modules.@PKG@;

import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.time.ZonedDateTime;
import java.time.temporal.ChronoUnit;
import java.util.Date;

/**
 * Null-safe arithmetic and date helpers of the module's functions. Every helper returns null, never throws, when an argument is missing
 * or is not what it should be (not a number, not a date) or when a result is undefined (a zero denominator, not a finite number).
 * Timestamps without an offset are read as UTC.
 */
final class Figures {

    private Figures() {
    }

    /** A number from an argument, or null when it is missing, not a number or not finite. */
    static Double num(Object o) {
        if (o instanceof Number n) {
            return fin(n.doubleValue());
        }
        if (o == null) {
            return null;
        }
        try {
            return fin(Double.parseDouble(String.valueOf(o).trim()));
        } catch (NumberFormatException e) {
            return null;
        }
    }

    /** The value when it is a finite number, else null. */
    static Double fin(double d) {
        return Double.isNaN(d) || Double.isInfinite(d) ? null : d;
    }

    /** {@code a / b}; null when either is missing or b is zero. */
    static Double ratio(Double a, Double b) {
        return a == null || b == null || b == 0.0 ? null : fin(a / b);
    }

    /** {@code a - b}; null when either is missing. */
    static Double minus(Double a, Double b) {
        return a == null || b == null ? null : fin(a - b);
    }

    /** {@code a * b}; null when either is missing. */
    static Double times(Double a, Double b) {
        return a == null || b == null ? null : fin(a * b);
    }

    /** {@code a * k}; null when a is missing. */
    static Double scale(Double a, double k) {
        return a == null ? null : fin(a * k);
    }

    /** The value, or 0 when it is negative; null when missing. */
    static Double floorZero(Double a) {
        return a == null ? null : Math.max(0.0, a);
    }

    /** The argument as text, or null when it is missing. */
    static String text(Object o) {
        return o == null ? null : String.valueOf(o);
    }

    /** A calendar date from a date, a timestamp or an ISO text (date or date and time); null when it is none of these. */
    static LocalDate date(Object o) {
        if (o instanceof LocalDate d) {
            return d;
        }
        if (o instanceof LocalDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof OffsetDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof ZonedDateTime t) {
            return t.toLocalDate();
        }
        if (o instanceof Instant i) {
            return i.atOffset(ZoneOffset.UTC).toLocalDate();
        }
        if (o instanceof Date d) {
            return d.toInstant().atOffset(ZoneOffset.UTC).toLocalDate();
        }
        if (o == null) {
            return null;
        }
        String s = String.valueOf(o).trim();
        if (s.length() < 10) {
            return null;
        }
        try {
            return LocalDate.parse(s.substring(0, 10));
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** Whole days from one date to another ({@code to - from}); null when either is missing or not a date. */
    static Long days(Object from, Object to) {
        LocalDate a = date(from);
        LocalDate b = date(to);
        return a == null || b == null ? null : ChronoUnit.DAYS.between(a, b);
    }

    /** A moment from a timestamp or an ISO text (with or without an offset, or a bare date); null when it is none of these. */
    static Instant instant(Object o) {
        if (o instanceof Instant i) {
            return i;
        }
        if (o instanceof OffsetDateTime t) {
            return t.toInstant();
        }
        if (o instanceof ZonedDateTime t) {
            return t.toInstant();
        }
        if (o instanceof LocalDateTime t) {
            return t.toInstant(ZoneOffset.UTC);
        }
        if (o instanceof LocalDate d) {
            return d.atStartOfDay().toInstant(ZoneOffset.UTC);
        }
        if (o instanceof Date d) {
            return d.toInstant();
        }
        if (o == null) {
            return null;
        }
        String s = String.valueOf(o).trim().replace(' ', 'T');
        try {
            return OffsetDateTime.parse(s).toInstant();
        } catch (RuntimeException e) {
            // no offset: read as UTC below
        }
        try {
            return LocalDateTime.parse(s).toInstant(ZoneOffset.UTC);
        } catch (RuntimeException e) {
            // a bare date: below
        }
        try {
            return LocalDate.parse(s).atStartOfDay().toInstant(ZoneOffset.UTC);
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** Minutes from one moment to another ({@code to - from}); null when either is missing or not a timestamp. */
    static Double minutes(Object from, Object to) {
        Instant a = instant(from);
        Instant b = instant(to);
        return a == null || b == null ? null : Duration.between(a, b).toMillis() / 60000.0;
    }
}
'''

MODULE_CLASS = '''package com.ash.drishti.modules.@PKG@;

import com.ash.drishti.kernel.api.module.DrishtiModule;
import com.ash.drishti.kernel.api.module.ModuleContext;

/** The @ID@ module's entry class: the module is content plus its Rachana functions, so there is nothing to start. */
public class @CLS@Module implements DrishtiModule {

    /** The module's id: the folder, the class loader's name and the events prefix. */
    public static final String ID = "@ID@";

    @Override
    public String id() {
        return ID;
    }

    @Override
    public void start(ModuleContext context) {
        // nothing to start: the module is content; its data is bound by the site (data/needs.yaml); its functions are the FunctionProvider bean
    }
}
'''

MODULE_CONFIG = '''package com.ash.drishti.modules.@PKG@;

import com.ash.drishti.kernel.api.function.FunctionProvider;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Spring wiring of the module's server part: its Rachana functions. */
@Configuration
public class ModuleConfig {

    /** The Rachana functions the module adds. */
    @Bean
    public FunctionProvider @FN@Functions() {
        return new @CLS@Functions();
    }
}
'''

MODULE_TEST = '''package com.ash.drishti.modules.@PKG@;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

@Tag("kernel")
class @CLS@ModuleTest {

    @Test
    void idIsTheModulesId() {
        assertThat(new @CLS@Module().id()).isEqualTo("@ID@");
    }
}
'''

# Evaluates "name(arguments) = result" lines against a provider; arguments and results: numbers, 'text', null, true, false, [lists].
WORKED_CHECK = '''package com.ash.drishti.modules.@PKG@;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.within;

import com.ash.drishti.kernel.api.function.FunctionProvider;
import com.ash.drishti.kernel.api.function.FunctionProvider.Provided;
import java.util.ArrayList;
import java.util.List;

/** Test helper: calls a provider's function by name and evaluates the worked examples of the module's docs. */
final class WorkedCheck {

    private WorkedCheck() {
    }

    /** The function of that name; fails when the provider has none. */
    static Provided function(FunctionProvider p, String name) {
        return p.functions().stream().filter(f -> f.name().equals(name)).findFirst()
            .orElseThrow(() -> new AssertionError("no function " + name));
    }

    /** Calls the function with the arguments. */
    static Object call(FunctionProvider p, String name, Object... args) {
        List<Object> list = new ArrayList<>();
        for (Object a : args) {
            list.add(a);
        }
        return function(p, name).body().apply(list);
    }

    /** Equal for texts and booleans, within 1e-9 for numbers, element by element for lists; null equals null only. */
    static void same(Object expected, Object actual, String what) {
        if (expected == null) {
            assertThat(actual).as(what).isNull();
        } else if (expected instanceof Number n) {
            assertThat(actual).as(what).isInstanceOf(Number.class);
            assertThat(((Number) actual).doubleValue()).as(what).isCloseTo(n.doubleValue(), within(1e-9));
        } else if (expected instanceof List<?> l) {
            assertThat(actual).as(what).isInstanceOf(List.class);
            List<?> got = (List<?>) actual;
            assertThat(got).as(what + " size").hasSize(l.size());
            for (int i = 0; i < l.size(); i++) {
                same(l.get(i), got.get(i), what + "[" + i + "]");
            }
        } else {
            assertThat(actual).as(what).isEqualTo(expected);
        }
    }

    /** Evaluates one worked example line. */
    static void check(FunctionProvider p, String line) {
        int eq = line.lastIndexOf(") = ");
        String call = line.substring(0, eq + 1);
        Object expected = value(line.substring(eq + 4).trim());
        String name = call.substring(0, call.indexOf('('));
        List<Object> args = list("[" + call.substring(call.indexOf('(') + 1, call.length() - 1) + "]");
        same(expected, function(p, name).body().apply(args), line);
    }

    private static Object value(String s) {
        s = s.trim();
        if (s.equals("null")) {
            return null;
        }
        if (s.equals("true") || s.equals("false")) {
            return Boolean.valueOf(s);
        }
        if (s.startsWith("'")) {
            return s.substring(1, s.length() - 1);
        }
        if (s.startsWith("[")) {
            return list(s);
        }
        return Double.valueOf(s);
    }

    private static List<Object> list(String s) {
        String inner = s.substring(1, s.length() - 1);
        List<Object> out = new ArrayList<>();
        int depth = 0;
        boolean quoted = false;
        StringBuilder cur = new StringBuilder();
        for (char c : inner.toCharArray()) {
            if (c == '\\'') {
                quoted = !quoted;
            }
            if (!quoted && c == '[') {
                depth++;
            }
            if (!quoted && c == ']') {
                depth--;
            }
            if (!quoted && depth == 0 && c == ',') {
                out.add(value(cur.toString()));
                cur.setLength(0);
            } else {
                cur.append(c);
            }
        }
        if (!cur.toString().isBlank()) {
            out.add(value(cur.toString()));
        }
        return out;
    }
}
'''

DOCS_TEST = '''package com.ash.drishti.modules.@PKG@;

import static org.assertj.core.api.Assertions.assertThat;

import com.ash.drishti.kernel.api.function.FunctionProvider.Provided;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Tag;
import org.junit.jupiter.api.Test;

/** What the module's docs say is what the provider has: each function is documented once (EXAMPLES, WORKED) and every worked example holds. */
@Tag("kernel")
class @CLS@FunctionsDocsTest {

    private final @CLS@Functions provider = new @CLS@Functions();

    @Test
    void everyFunctionHasAnExampleAndAWorkedValueAndNothingElseIsDocumented() {
        List<Provided> all = provider.functions();
        Set<String> names = new HashSet<>();
        for (Provided f : all) {
            assertThat(names.add(f.name())).as("duplicate " + f.name()).isTrue();
            assertThat(f.name()).isEqualTo(f.name().toLowerCase(java.util.Locale.ROOT));
            assertThat(f.description()).as(f.name() + " description").isNotBlank();
            assertThat(f.minArgs()).isLessThanOrEqualTo(f.maxArgs());
            assertThat(@CLS@Functions.EXAMPLES).as("example of " + f.name()).containsKey(f.name());
            assertThat(@CLS@Functions.WORKED.stream().filter(w -> w.startsWith(f.name() + "("))).as("worked value of " + f.name()).isNotEmpty();
        }
        assertThat(@CLS@Functions.EXAMPLES.keySet()).isEqualTo(names);
    }

    @Test
    void everyWorkedExampleHolds() {
        for (String line : @CLS@Functions.WORKED) {
            WorkedCheck.check(provider, line);
        }
    }

    @Test
    void sourceNamesTheModule() {
        assertThat(provider.source()).contains("@ID@");
    }
}
'''

AGG_POM = XML_HEADER + '''<!-- The @ID@ module: its .dmod content at the top (module.yaml, packs/, bi/, lenses/, homes/, console/, docs/, data/) and its Rachana functions as one Maven
     project under java/. This pom only aggregates it: `mvn verify -Ddrishti.home=<install>` here builds java/@ID@, packs the .dmod and runs the
     conformance checks. Group com.ash.drishti.modules is the modules repository's own (the framework never names it). -->
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.ash.drishti.modules</groupId>
  <artifactId>@ID@-module</artifactId>
  <version>@VER@</version>
  <packaging>pom</packaging>
  <name>@ID@-module</name>
  <modules>
    <module>java/@ID@</module>
  </modules>
</project>
'''

JAVA_POM = XML_HEADER + '''<!-- The @ID@ module's Maven project (java/@ID@): the module's .dmod content is two folders up (module.yaml, packs/, bi/, lenses/, ...); this
     project holds the module's Rachana functions (a FunctionProvider). `mvn verify` (with -Ddrishti.home=<install>) packs target/dmod/@ID@-@VER@.dmod and runs the
     conformance checks. The parent is the framework's published SDK, pinned (sdk.pin). -->
<project xmlns="http://maven.apache.org/POM/4.0.0" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <parent>
    <groupId>com.ash.drishti</groupId>
    <artifactId>drishti-module-parent</artifactId>
    <version>@PIN@</version>
    <relativePath/>
  </parent>
  <groupId>com.ash.drishti.modules</groupId>
  <artifactId>@ID@</artifactId>
  <version>@VER@</version>
  <name>@ID@</name>
  <build>
    <plugins>
      <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>exec-maven-plugin</artifactId>
      </plugin>
    </plugins>
  </build>
</project>
'''

JAVA_SECTION = """java:
  jars:
  - @ID@.jar
  lib: []
  entry: com.ash.drishti.modules.@PKG@.@CLS@Module
  spring:
  - com.ash.drishti.modules.@PKG@.ModuleConfig
"""


def fill(t: str, mid: str, ver: str = "0.1.0", pin: str = "") -> str:
    fn = cls(mid)[0].lower() + cls(mid)[1:]
    return (t.replace("@PKG@", pkg(mid)).replace("@CLS@", cls(mid)).replace("@ID@", mid).replace("@FN@", fn)
            .replace("@VER@", ver).replace("@PIN@", pin))


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def version_of(mid: str) -> str:
    m = re.search(r'^version:\s*"?([^"\n]+)"?', (MODULES / mid / "module.yaml").read_text(encoding="utf-8"), re.M)
    return m.group(1).strip()


def java_section(mid: str) -> str:
    return fill(JAVA_SECTION, mid)


def add_java_section(mid: str) -> bool:
    """Adds the ``java:`` section to module.yaml (after ``data:``) when it has none; True when it changed the file."""
    my = MODULES / mid / "module.yaml"
    t = my.read_text(encoding="utf-8")
    if re.search(r"^java:", t, re.M):
        t2 = re.sub(r"^java:\n(?:[ -][^\n]*\n)+", lambda _: java_section(mid), t, count=1, flags=re.M)
        if t2 == t:
            return False
        my.write_text(t2, encoding="utf-8")
        return True
    t2, n = re.subn(r"(^data:\n  needs: [^\n]+\n)", lambda m: m.group(1) + java_section(mid), t, count=1, flags=re.M)
    if n != 1:
        raise SystemExit(f"{mid}: module.yaml has no 'data:' block to put 'java:' after")
    my.write_text(t2, encoding="utf-8")
    return True


def scaffold(mid: str) -> None:
    """The boilerplate around the provider (always rewritten) and the java: section; never <Cls>Functions.java or its tests."""
    ver = version_of(mid)
    pin = (REPO / "sdk.pin").read_text(encoding="utf-8").strip()
    base = MODULES / mid
    _write(base / "pom.xml", fill(AGG_POM, mid, ver))
    _write(base / "java" / mid / "pom.xml", fill(JAVA_POM, mid, ver, pin))
    main, test = java_root(mid), java_root(mid, test=True)
    _write(main / f"{cls(mid)}Module.java", JAVA_HEADER + fill(MODULE_CLASS, mid))
    _write(main / "ModuleConfig.java", JAVA_HEADER + fill(MODULE_CONFIG, mid))
    _write(main / "Figures.java", JAVA_HEADER + fill(FIGURES, mid))
    _write(test / f"{cls(mid)}ModuleTest.java", JAVA_HEADER + fill(MODULE_TEST, mid))
    _write(test / "WorkedCheck.java", JAVA_HEADER + fill(WORKED_CHECK, mid))
    _write(test / f"{cls(mid)}FunctionsDocsTest.java", JAVA_HEADER + fill(DOCS_TEST, mid))
    add_java_section(mid)


# ---------------------------------------------------------------- reading the provider, writing the docs

PROVIDED = re.compile(r'new Provided\("(\w+)",\s*(\d+),\s*(\d+),\s*"([^"]*)",\s*"([^"]*)"')


def provider_file(mid: str) -> Path | None:
    found = sorted((MODULES / mid / "java").glob("**/src/main/java/**/*Functions.java")) if (MODULES / mid / "java").is_dir() else []
    return found[0] if found else None


def _strings(block: str) -> list[str]:
    return re.findall(r'"((?:[^"\\]|\\.)*)"', block)


def load(mid: str) -> list[dict]:
    """The functions of a module's provider: name, arguments, description, example, worked values; [] when it has none."""
    f = provider_file(mid)
    if f is None:
        return []
    src = f.read_text(encoding="utf-8")
    fns = [{"name": m.group(1), "min": int(m.group(2)), "max": int(m.group(3)), "args": m.group(4), "about": m.group(5)} for m in PROVIDED.finditer(src)]
    ex = re.search(r"EXAMPLES\s*=\s*Map\.of\((.*?)\);", src, re.S)
    pairs = _strings(ex.group(1)) if ex else []
    examples = dict(zip(pairs[0::2], pairs[1::2]))
    wk = re.search(r"WORKED\s*=\s*List\.of\((.*?)\);", src, re.S)
    worked = _strings(wk.group(1)) if wk else []
    for fn in fns:
        fn["example"] = examples.get(fn["name"], "")
        fn["worked"] = [w.replace('\\"', '"') for w in worked if w.startswith(fn["name"] + "(")]
    return fns


def calc_tuples(mid: str) -> list[tuple[str, str, str, str]]:
    """(name, signature, about, example) per function, the shape the content generators use for their docs."""
    return [(f["name"], f"{f['name']}({f['args']})", f["about"], f["example"]) for f in load(mid)]


def table(mid: str) -> str:
    fns = load(mid)
    rows = ["| Function | Arguments | What it does | Example | Worked value |", "|---|---|---|---|---|"]
    for f in fns:
        rows.append(f"| `{f['name']}` | `{f['args']}` | {f['about']} | `{f['example']}` | " + "; ".join(f"`{w}`" for w in f["worked"][:1]) + " |")
    return "\n".join(rows)


def block(mid: str) -> str:
    return BEGIN + "\n\n" + table(mid) + "\n\n" + END


LEGACY_TABLE = re.compile(r"(?:^\| Function \|[^\n]*\n\|[-| ]+\|\n(?:\|[^\n]*\n?)+)", re.M)
MARKED = re.compile(re.escape(BEGIN.split(" (")[0]) + r".*?" + re.escape(END), re.S)


def patch(text: str, mid: str) -> str | None:
    """The text with its function table replaced by the generated block; None when the text has no table or markers."""
    if MARKED.search(text):
        return MARKED.sub(lambda _: block(mid), text, count=1)
    m = LEGACY_TABLE.search(text)
    if m:
        tail = "\n" if m.group(0).endswith("\n") else ""
        return text[:m.start()] + block(mid) + tail + text[m.end():]
    return None


def docs(ids: list[str], check: bool) -> int:
    bad = 0
    for mid in ids:
        f = provider_file(mid)
        if f is None or "EXAMPLES" not in f.read_text(encoding="utf-8"):
            continue   # no provider, or one written before the docs were generated from it (retail-sales, it-operations)
        for rel in ("README.md", "docs/GUIDE.md"):
            p = MODULES / mid / rel
            t = p.read_text(encoding="utf-8")
            new = patch(t, mid)
            if new is None:
                if rel.endswith("GUIDE.md"):
                    print(f"{mid}: {rel} has no function table or markers")
                    bad += 1
            elif new != t:
                if check:
                    print(f"{mid}: {rel} is out of step with the provider (run: python tools/calcjava.py docs {mid})")
                    bad += 1
                else:
                    p.write_text(new, encoding="utf-8")
    return bad


def main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("scaffold", "docs"):
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    check = "--check" in rest
    ids = [a for a in rest if not a.startswith("--")] or sorted(p.name for p in MODULES.iterdir() if p.is_dir())
    if cmd == "scaffold":
        for mid in ids:
            scaffold(mid)
        return 0
    return 1 if docs(ids, check) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
